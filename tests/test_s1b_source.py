"""ISA-S1 S1-b: the declarative encoding source is validated, and its layouts describe the unchanged codec.

The layout test decodes the reference corpus a second time, using only the layouts written in
data/isa_encoding.json, and compares every field with aix_isa.decode. It is independent evidence that the
data describes what the code does.
"""
import copy
import json
import struct

import pytest

import s1b_corpus as C
from aix_isa import source
from aix_isa.encoding import FIELD_SPECS, decode
from aix_isa.source import SourceError, validate_encoding_source

SRC = source.load_encoding_source()


def _bits(v, hi, lo):
    return (v >> lo) & ((1 << (hi - lo + 1)) - 1)


def _layout_decode(blob: bytes, src: dict):
    st = src["stream"]
    hdr = {f["name"]: f for f in st["header_layout"]}
    u = {"u8": "<B", "u16": "<H", "u32": "<I"}
    n_desc = struct.unpack_from(u[hdr["n_desc"]["type"]], blob, hdr["n_desc"]["offset"])[0]
    n_words = struct.unpack_from(u[hdr["n_words"]["type"]], blob, hdr["n_words"]["offset"])[0]
    assert blob[:4] == bytes.fromhex(st["magic_hex"])
    off = st["header_bytes"] + n_desc * st["descriptor_bytes"]
    words = [int.from_bytes(blob[off + i * st["word_bytes"]: off + (i + 1) * st["word_bytes"]], "little") for i in range(n_words)]
    wl = {f["name"]: f for f in st["word_layout"]}
    sub = st["sub_positions"]
    out, i = [], 0
    while i < len(words):
        w = words[i]
        g = {k: _bits(w, f["hi"], f["lo"]) for k, f in wl.items()}
        n_ext = g["flags"] >> st["flag_next_shift"]
        op = src["opcodes"][g["opcode"]]["op"]
        fields = {}
        for f in src["field_specs"][op]:
            if f["pos"] in wl:
                fields[f["name"]] = (f["kind"], g[f["pos"]])
            elif f["pos"] in sub:
                s = sub[f["pos"]]
                fields[f["name"]] = (f["kind"], _bits(g[s["of"]], s["hi"], s["lo"]))
        incr = []
        ext = st["extension"]
        for xw in words[i + 1: i + 1 + n_ext]:
            assert _bits(xw, wl["opcode"]["hi"], wl["opcode"]["lo"]) == ext["opcode"]
            cnt = _bits(xw, wl["qualifier"]["hi"], wl["qualifier"]["lo"])
            for slot in ext["entry_slots"][:cnt]:
                e = _bits(xw, slot["hi"], slot["lo"])
                ent = {f["name"]: _bits(e, f["hi"], f["lo"]) for f in ext["entry_layout"]}
                incr.append(ent)
        out.append({"queue": src["queues"][g["queue"]], "op": op, "fields": fields, "incr": incr, "qual": g["qualifier"]})
        i += 1 + n_ext
    return out


@pytest.mark.parametrize("case", json.load(open(C.CORPUS))["cases"], ids=lambda c: c["name"])
def test_source_layouts_decode_the_corpus_like_the_codec(case):
    blob = bytes.fromhex(case["bytes"])
    ref = decode(blob)
    got = _layout_decode(blob, SRC)
    assert len(got) == len(ref)
    tl = SRC["stream"]["tref_layout"]
    for g, r in zip(got, ref):
        assert (g["op"], g["queue"]) == (r.op, r.queue.value)
        for name, (kind, bits) in g["fields"].items():
            if name not in r.args:
                continue                                      # absent optional field
            v = r.args[name]
            if kind == "tref":
                assert SRC["scratchpads"][_bits(bits, tl["scratchpad"]["hi"], tl["scratchpad"]["lo"])] == v.sp.value
                assert _bits(bits, tl["slot"]["hi"], tl["slot"]["lo"]) == v.slot
            elif kind in ("u8", "u16", "u32", "reg"):
                assert bits == v
            elif kind == "f32":
                assert bits == struct.unpack("<I", struct.pack("<f", v))[0]
        assert len(g["incr"]) == len(r.incr)


def test_descriptor_layout_matches_pack_region():
    lay = {f["name"]: f for f in SRC["stream"]["descriptor_layout"]}
    case = json.load(open(C.CORPUS))["cases"][0]
    blob = bytes.fromhex(case["bytes"])
    from aix_isa.encoding import unpack_region
    n_desc = struct.unpack_from("<H", blob, 6)[0]
    for k in range(n_desc):
        d = blob[32 + 48 * k: 32 + 48 * (k + 1)]
        r = unpack_region(d)
        assert struct.unpack_from("<Q", d, lay["base"]["offset"])[0] == r.base
        assert list(struct.unpack_from("<3I", d, lay["shape"]["offset"]))[:len(r.shape)] == list(r.shape)
        assert list(struct.unpack_from("<3I", d, lay["stride"]["offset"]))[:len(r.stride)] == list(r.stride)
        assert SRC["dtypes"][d[lay["dtype"]["offset"]]] == r.dtype and d[lay["ndim"]["offset"]] == len(r.shape)


def test_source_hash_is_of_the_exact_file():
    data = source.source_bytes(source.ENCODING_SOURCE)
    assert source.sha256(data) == source.sha256(open(source.source_path(source.ENCODING_SOURCE), "rb").read())


def _mutated(fn):
    s = copy.deepcopy(SRC)
    fn(s)
    return s


@pytest.mark.parametrize("name,mutate", [
    ("wrong_format", lambda s: s.__setitem__("format", "other")),
    ("unsupported_source_version", lambda s: s.__setitem__("source_version", 2)),
    ("unknown_top_level_key", lambda s: s.__setitem__("extra", 1)),
    ("missing_key", lambda s: s.pop("edges")),
    ("duplicate_opcode", lambda s: s["opcodes"].append(dict(s["opcodes"][0]))),
    ("unknown_queue", lambda s: s["opcodes"][2].__setitem__("queue", "XQ")),
    ("self_edge", lambda s: s["edges"].append(["LOAD", "LOAD"])),
    ("duplicate_edge", lambda s: s["edges"].append(list(s["edges"][0]))),
    ("bad_field_kind", lambda s: s["field_specs"]["MMA"][0].__setitem__("kind", "u12")),
    ("bad_field_pos", lambda s: s["field_specs"]["MMA"][0].__setitem__("pos", "E")),
    ("unknown_presence_flag", lambda s: s["field_specs"]["VSUB"][1].__setitem__("opt", "nope")),
    ("field_specs_missing_opcode", lambda s: s["field_specs"].pop("VNEG")),
    ("flag_bit_collision", lambda s: s["flags"].__setitem__("wide", 0)),
    ("magic_length", lambda s: s["stream"].__setitem__("magic_hex", "4149")),
])
def test_malformed_sources_are_rejected(name, mutate):
    with pytest.raises(SourceError):
        validate_encoding_source(_mutated(mutate))


def test_duplicate_json_keys_and_invalid_json_are_rejected():
    with pytest.raises(SourceError):
        source.parse_json(b'{"a": 1, "a": 2}', "x")
    with pytest.raises(SourceError):
        source.parse_json(b'{"a": ', "x")
    with pytest.raises(SourceError):
        source.parse_json(b"\xff\xfe", "x")


def test_the_shipped_source_validates_and_field_specs_follow_it():
    validate_encoding_source(SRC)
    assert {op: [f.name for f in fs] for op, fs in FIELD_SPECS.items()} == \
        {op: [f["name"] for f in fs] for op, fs in SRC["field_specs"].items()}
