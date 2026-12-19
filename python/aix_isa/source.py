"""Declarative ISA sources (ISA-S1): loading and structural validation, standard library only.

    load_encoding_source(path=None) -> dict    data/isa_encoding.json, validated (S1-b)
    source_bytes(name) -> bytes                the exact file content (for content hashes)

`model.py` and `encoding.py` build their public tables from the encoding source at import. A malformed source
raises SourceError at import: the package never runs with tables it cannot vouch for.
"""
from __future__ import annotations

import hashlib
import json
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
ENCODING_SOURCE = "isa_encoding.json"
ENCODING_SOURCE_FORMAT = "aix-isa-encoding-source"
ENCODING_SOURCE_VERSIONS = {1}


class SourceError(ValueError):
    pass


def source_path(name: str) -> str:
    return os.path.join(DATA_DIR, name)


def source_bytes(name: str, path: str | None = None) -> bytes:
    with open(path or source_path(name), "rb") as fh:
        return fh.read()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise SourceError(f"duplicate key {k!r}")
        out[k] = v
    return out


def parse_json(data: bytes, what: str):
    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=_no_duplicates)
    except SourceError as e:
        raise SourceError(f"{what}: {e}") from None
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise SourceError(f"{what}: not valid UTF-8 JSON: {e}") from None


def _req(cond: bool, msg: str) -> None:
    if not cond:
        raise SourceError(msg)


def _keys(d, required: set, optional: set, where: str) -> None:
    _req(isinstance(d, dict), f"{where}: expected an object")
    missing, extra = required - set(d), set(d) - required - optional
    _req(not missing, f"{where}: missing {sorted(missing)}")
    _req(not extra, f"{where}: unknown {sorted(extra)}")


def _int(v, where: str, lo: int = 0, hi: int | None = None) -> None:
    _req(isinstance(v, int) and not isinstance(v, bool) and v >= lo and (hi is None or v <= hi), f"{where}: bad integer {v!r}")


def _names(v, where: str) -> None:
    _req(isinstance(v, list) and all(isinstance(x, str) for x in v), f"{where}: expected a list of strings")
    _req(len(set(v)) == len(v), f"{where}: duplicate entries")


FIELD_KINDS = {"tref", "desc", "u8", "u16", "s16", "reg", "f32", "u32", "s32", "flag", "queue"}
POSITIONS = {"A", "B", "C", "D", "B_lo", "B_hi", "imm", "imm_hi", "imm_lo", "flag", "qual"}


def validate_encoding_source(src) -> None:
    _keys(src, {"format", "source_version", "description", "encoding_version", "isa_version", "clauses", "stream", "queues",
                "scratchpads", "dtypes", "opcodes", "flags", "qualifier_tables", "incr_fields", "incr_kinds", "edges",
                "field_specs"}, set(), "encoding source")
    _req(src["format"] == ENCODING_SOURCE_FORMAT, f"encoding source: format {src['format']!r}")
    _req(src["source_version"] in ENCODING_SOURCE_VERSIONS, f"encoding source: unsupported source_version {src['source_version']!r}")
    _int(src["encoding_version"], "encoding_version", 1, 255)
    st = src["stream"]
    _keys(st, {"magic_hex", "header_bytes", "descriptor_bytes", "word_bytes", "max_descriptors", "absent_u64", "byte_order",
               "header_layout", "descriptor_layout", "word_layout", "sub_positions", "tref_layout", "extension", "flag_next_shift"},
          set(), "stream")
    _req(isinstance(st["magic_hex"], str) and len(bytes.fromhex(st["magic_hex"])) == 4, "stream.magic_hex")
    for k in ("header_bytes", "descriptor_bytes", "word_bytes", "max_descriptors", "flag_next_shift"):
        _int(st[k], f"stream.{k}", 1)
    _req(st["byte_order"] == "little", "stream.byte_order")
    for name in ("queues", "scratchpads", "dtypes", "incr_fields", "incr_kinds"):
        _names(src[name], name)
    queues, sps = set(src["queues"]), set(src["scratchpads"])
    _req(isinstance(src["opcodes"], list) and src["opcodes"], "opcodes: expected a non-empty list")
    ops = []
    for i, o in enumerate(src["opcodes"]):
        _keys(o, {"op", "queue"}, set(), f"opcodes[{i}]")
        _req(isinstance(o["op"], str), f"opcodes[{i}].op")
        _req(o["queue"] is None or o["queue"] in queues, f"opcodes[{i}].queue {o['queue']!r}")
        ops.append(o["op"])
    _req(len(set(ops)) == len(ops), "opcodes: duplicate mnemonic")
    _req(len(ops) < st["extension"]["opcode"], "opcodes: collide with the extension opcode")
    _req(isinstance(src["flags"], dict) and len(set(src["flags"].values())) == len(src["flags"]), "flags")
    for k, b in src["flags"].items():
        _int(b, f"flags.{k}", 0, st["flag_next_shift"] - 1)
    _req(isinstance(src["qualifier_tables"], dict), "qualifier_tables")
    for k, v in src["qualifier_tables"].items():
        _names(v, f"qualifier_tables.{k}")
    for i, e in enumerate(src["edges"]):
        _req(isinstance(e, list) and len(e) == 2 and e[0] in queues and e[1] in queues and e[0] != e[1], f"edges[{i}]")
    _req(len({tuple(e) for e in src["edges"]}) == len(src["edges"]), "edges: duplicate edge")
    fsp = src["field_specs"]
    # key order is the original hand-written FIELD_SPECS order (preserved exactly); membership must equal the opcodes
    _req(isinstance(fsp, dict) and set(fsp) == set(ops), "field_specs: must list every opcode exactly once")
    for op, fields in fsp.items():
        _req(isinstance(fields, list), f"field_specs.{op}")
        names = []
        for j, f in enumerate(fields):
            _keys(f, {"name", "kind", "pos"}, {"opt"}, f"field_specs.{op}[{j}]")
            kind = f["kind"]
            _req(kind in FIELD_KINDS or (kind.startswith("qual:") and kind[5:] in src["qualifier_tables"]),
                 f"field_specs.{op}[{j}].kind {kind!r}")
            _req(f["pos"] in POSITIONS, f"field_specs.{op}[{j}].pos {f['pos']!r}")
            if "opt" in f:
                _req(f["opt"] in src["flags"] or f["opt"] in ("loop_n", "loop_r"), f"field_specs.{op}[{j}].opt {f['opt']!r}")
            names.append(f["name"])
        _req(len(set(names)) == len(names), f"field_specs.{op}: duplicate field name")
    _req(sps and queues, "queues / scratchpads")


def load_encoding_source(path: str | None = None) -> dict:
    data = source_bytes(ENCODING_SOURCE, path)
    src = parse_json(data, ENCODING_SOURCE)
    validate_encoding_source(src)
    return src


__all__ = ["SourceError", "load_encoding_source", "validate_encoding_source", "source_bytes", "source_path", "sha256",
           "parse_json", "DATA_DIR", "ENCODING_SOURCE"]
