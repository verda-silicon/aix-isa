"""Draft compiler-independent semantic metadata (ISA-S1 S1-c) and its export envelope (S1-D5). Standard library only.

    load_semantics_source(path=None) -> dict        data/isa_semantics.json, schema-validated and cross-checked
    access_summary(sem) -> dict                     (queue -> reads / writes): union of ESTABLISHED domains by ESTABLISHED
                                                    data effect; a may-summary compared with §1 / §2.2, not an ordering
                                                    classification (see metadata.schema.json $defs.access_summary)
    build_export() -> dict                          the export envelope
    export_text() -> str                            deterministic serialization (sorted keys, ASCII, one trailing newline)
    read_export(text, ...) -> dict                  parse, version policy, schema validation of an export

DRAFT. The schema (data/metadata.schema.json) is not frozen. Nothing here is MLIR-specific, and nothing derives a
compiler policy. A fact whose status is not "established" asserts nothing.
"""
from __future__ import annotations

import json
import re

from . import source as S
from .encoding import FIELD_SPECS, OPCODES, VERSION
from .model import QUEUE_OF

SEMANTICS_SOURCE = "isa_semantics.json"
SCHEMA_FILE = "metadata.schema.json"
SCHEMA_VERSION = "0.2.0"
SCHEMA_STATUS = "draft"
EXPORT_FORMAT = "aix-isa-metadata"
ISA_VERSION = S.load_encoding_source()["isa_version"]     # one statement of the ISA version (RVF-29)


class MetadataError(ValueError):
    pass


# ---------------------------------------------------------------- JSON Schema subset (stdlib)

_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def _is_type(v, t: str) -> bool:
    if t == "integer":
        return isinstance(v, int) and not isinstance(v, bool)
    if t == "number":
        return isinstance(v, (int, float)) and not isinstance(v, bool)
    return isinstance(v, _TYPES[t])


SUPPORTED_KEYWORDS = {"$schema", "$id", "title", "description", "x-schema-version", "$defs", "type", "enum", "const", "required",
                      "properties", "additionalProperties", "items", "minItems", "minimum", "pattern", "anyOf", "$ref"}


def schema_validate(v, schema: dict, root: dict, path: str = "$", allow_unknown: bool = False) -> None:
    """Validate v against the JSON Schema subset used by metadata.schema.json. Raises MetadataError."""
    unknown = set(schema) - SUPPORTED_KEYWORDS
    if unknown:
        raise MetadataError(f"schema uses unsupported keywords {sorted(unknown)} at {path}")
    if "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/$defs/"):
            raise MetadataError(f"unsupported $ref {ref!r}")
        schema_validate(v, root["$defs"][ref[len("#/$defs/"):]], root, path, allow_unknown)
        return
    if "anyOf" in schema:
        errs = []
        for alt in schema["anyOf"]:
            try:
                schema_validate(v, alt, root, path, allow_unknown)
                break
            except MetadataError as e:
                errs.append(str(e))
        else:
            raise MetadataError(f"{path}: matches no alternative ({'; '.join(errs[:3])})")
    if "type" in schema:
        ts = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(_is_type(v, t) for t in ts):
            raise MetadataError(f"{path}: expected {ts}, got {type(v).__name__}")
    if "const" in schema and (v != schema["const"] or type(v) is not type(schema["const"])):
        raise MetadataError(f"{path}: expected {schema['const']!r}")
    if "enum" in schema and not any(v == e and type(v) is type(e) for e in schema["enum"]):
        raise MetadataError(f"{path}: {v!r} not in {schema['enum']}")
    if "pattern" in schema and isinstance(v, str) and not re.search(schema["pattern"], v):
        raise MetadataError(f"{path}: {v!r} does not match {schema['pattern']}")
    if "minimum" in schema and _is_type(v, "number") and v < schema["minimum"]:
        raise MetadataError(f"{path}: {v!r} < {schema['minimum']}")
    if isinstance(v, list):
        if "minItems" in schema and len(v) < schema["minItems"]:
            raise MetadataError(f"{path}: fewer than {schema['minItems']} items")
        if "items" in schema:
            for i, x in enumerate(v):
                schema_validate(x, schema["items"], root, f"{path}[{i}]", allow_unknown)
    if isinstance(v, dict):
        for k in schema.get("required", []):
            if k not in v:
                raise MetadataError(f"{path}: missing {k!r}")
        props = schema.get("properties", {})
        addl = schema.get("additionalProperties", True)
        for k, x in v.items():
            if k in props:
                schema_validate(x, props[k], root, f"{path}.{k}", allow_unknown)
            elif addl is False:
                if not allow_unknown:
                    raise MetadataError(f"{path}: unknown member {k!r}")
            elif isinstance(addl, dict):
                schema_validate(x, addl, root, f"{path}.{k}", allow_unknown)


def load_schema() -> dict:
    return S.parse_json(S.source_bytes(SCHEMA_FILE), SCHEMA_FILE)


# ---------------------------------------------------------------- cross-checks beyond the schema

def _walk(obj, path="$"):
    yield path, obj
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk(v, f"{path}[{i}]")


def cross_check(sem: dict) -> None:
    """Consistency of the semantic source with the encoding tables and with its own vocabulary."""
    errs = []
    ins = sem["instructions"]
    if set(ins) != set(OPCODES):
        errs.append(f"instruction records differ from the opcodes: {sorted(set(ins) ^ set(OPCODES))}")
    open_ids = set(sem["open_items"])
    faults = set(sem["fault_classes"])
    for path, node in _walk(sem):
        if isinstance(node, dict) and "when" in node and "status" not in node:
            errs.append(f"{path}: a conditional alternative without a status")
        if isinstance(node, dict) and "status" in node:
            st = node["status"]
            if st == "established" and not node.get("basis"):
                errs.append(f"{path}: established without a clause basis")
            if st in ("unresolved", "contradictory") and not node.get("open"):
                errs.append(f"{path}: {st} without an open item")
        if isinstance(node, dict) and "open" in node and isinstance(node["open"], list):
            for o in node["open"]:
                if o not in open_ids:
                    errs.append(f"{path}: unknown open item {o!r}")
    for op, rec in ins.items():
        if op not in FIELD_SPECS:
            continue
        fields = {f.name for f in FIELD_SPECS[op]} | {"region.dtype"}
        names = {o["name"] for o in rec["operands"]}
        if len(names) != len(rec["operands"]):
            errs.append(f"{op}: duplicate operand names")
        for o in rec["operands"]:
            if o["field"] is not None and o["field"] not in fields:
                errs.append(f"{op}.{o['name']}: field {o['field']!r} is not an encoded field")
            if o["field"] is None and o["domain"]["status"] != "contradictory":
                errs.append(f"{op}.{o['name']}: an operand without an encoded field must be marked contradictory")
        for r in rec["registers"]:
            if r["field"] is not None and r["field"] not in fields:
                errs.append(f"{op}: register field {r['field']!r} is not an encoded field")
            if r["field"] is None and r["status"] != "contradictory":
                errs.append(f"{op}: a register effect without an encoded field must be marked contradictory")
        for path, node in _walk(rec, op):
            if isinstance(node, dict) and "field" in node and ("eq" in node or "ne" in node or "present" in node):
                if node["field"] not in fields:
                    errs.append(f"{path}: predicate on unknown field {node['field']!r}")
            if isinstance(node, dict) and "operand" in node and "in" in node and node["operand"] not in names:
                errs.append(f"{path}: predicate on unknown operand {node['operand']!r}")
        for c in rec["constraints"]:
            for n in c.get("operands", []) + ([c["operand"]] if "operand" in c else []):
                if n not in names:
                    errs.append(f"{op}.{c['id']}: unknown operand {n!r}")
            for n in c.get("fields", []) + ([c["field"]] if "field" in c else []):
                if n not in fields:
                    errs.append(f"{op}.{c['id']}: unknown field {n!r}")
            if c["fault"] is not None and c["fault"] not in faults:
                errs.append(f"{op}.{c['id']}: unknown fault {c['fault']!r}")
        for f in rec["faults"]:
            if f not in faults:
                errs.append(f"{op}: unknown fault {f!r}")
        attributed = [c["fault"] for c in rec["constraints"]] + [q["fault"] for o in rec["operands"] for q in o["requires"]]
        for f in attributed:
            if f is not None and f not in rec["faults"]:
                errs.append(f"{op}: fault {f!r} attributed by a constraint or requirement but not in the record's faults")
        referenced = {o for _, n in _walk(rec) if isinstance(n, dict) and isinstance(n.get("open"), list) for o in n["open"]}
        if not referenced <= set(rec["open"]):
            errs.append(f"{op}: open items {sorted(referenced - set(rec['open']))} used but not declared")
        statuses = {n["status"] for _, n in _walk(rec) if isinstance(n, dict) and "status" in n}
        comp = rec["completeness"]
        if comp == "complete" and statuses & {"unresolved", "contradictory"}:
            errs.append(f"{op}: complete, but holds unresolved or contradictory facts")
        if comp == "partial" and "contradictory" in statuses:
            errs.append(f"{op}: holds a contradictory fact, so it cannot be 'partial'")
        if comp in ("partial", "contradictory") and not statuses & {"unresolved", "contradictory"}:
            errs.append(f"{op}: {comp}, but every fact is established")
    if errs:
        raise MetadataError("semantic source inconsistent:\n  " + "\n  ".join(errs))


def load_semantics_source(path: str | None = None) -> dict:
    data = S.source_bytes(SEMANTICS_SOURCE, path)
    sem = S.parse_json(data, SEMANTICS_SOURCE)
    schema = load_schema()
    schema_validate(sem, schema["$defs"]["semantics"], schema, "$semantics")
    cross_check(sem)
    return sem


# ---------------------------------------------------------------- derived views

def _effects(fact: dict) -> set:
    out = set()
    if fact["status"] != "established":
        return out
    vals = [fact.get("default")] + [c.get("effect") for c in fact.get("cases", []) if c["status"] == "established"]
    for v in vals:
        if v in ("read", "read-write"):
            out.add("read")
        if v in ("write", "read-write"):
            out.add("write")
    return out


def _domain(fact: dict) -> set:
    if fact["status"] != "established":
        return set()
    out = set(fact.get("scratchpads", []))
    for c in fact.get("cases", []):
        if c["status"] == "established":
            out |= set(c.get("scratchpads", []))
    return out


def access_summary(sem: dict) -> dict:
    """Per queue, the union over established alternatives of established domains, by established data effect (S1-D3).

    A may-summary of data effects over domains, compared with the permission tables of §1 and §2.2. It is not an
    ordering classification (§8.2, §8.4 and E4 apply to operand references) and not a per-instance access set.
    """
    out = {q.value: {"reads": set(), "writes": set()} for q in set(QUEUE_OF.values())}
    for op, rec in sem["instructions"].items():
        q = QUEUE_OF.get(op)
        if q is None:
            continue
        for o in rec["operands"]:
            sps, eff = _domain(o["domain"]), _effects(o["effect"])
            if "read" in eff:
                out[q.value]["reads"] |= sps
            if "write" in eff:
                out[q.value]["writes"] |= sps
    order = [s for s in S.load_encoding_source()["scratchpads"]]
    return {q: {k: [s for s in order if s in v[k]] for k in ("reads", "writes")} for q, v in sorted(out.items())}


# ---------------------------------------------------------------- export envelope

def build_export() -> dict:
    enc_bytes, sem_bytes = S.source_bytes(S.ENCODING_SOURCE), S.source_bytes(SEMANTICS_SOURCE)
    enc, sem = S.load_encoding_source(), load_semantics_source()
    return {
        "format": EXPORT_FORMAT,
        "schema_version": SCHEMA_VERSION,
        "schema_status": SCHEMA_STATUS,
        "encoding_version": VERSION,
        "isa_version": ISA_VERSION,
        "specification_revision": sem["specification_revision"],
        "sources": [{"name": S.ENCODING_SOURCE, "sha256": S.sha256(enc_bytes), "source_version": enc["source_version"]},
                    {"name": SEMANTICS_SOURCE, "sha256": S.sha256(sem_bytes), "source_version": sem["source_version"]}],
        "encoding": enc,
        "semantics": sem,
        "derived": {"access_summary": access_summary(sem)},
    }


def serialize(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n"


def export_text() -> str:
    return serialize(build_export())


def _semver(s: str) -> tuple:
    m = re.fullmatch(r"([0-9]+)\.([0-9]+)\.([0-9]+)", s or "")
    if not m:
        raise MetadataError(f"malformed schema_version {s!r}")
    return tuple(int(x) for x in m.groups())


def check_version(doc_version: str, supported: str = SCHEMA_VERSION, allow_newer_minor: bool = False) -> str:
    """The compatibility policy (docs/isa-s1/s1c-corrective/README.md §4). Returns 'exact', 'older-minor' or 'newer-minor'.

    0.x: any minor change is breaking and never accepted; a patch is editorial. From 1.0: an older minor is read; a newer
    minor is read only with allow_newer_minor, which tolerates unknown members but not unknown enum values.
    """
    d, s = _semver(doc_version), _semver(supported)
    if d[0] != s[0]:
        raise MetadataError(f"unsupported schema major {d[0]} (reader supports {s[0]})")
    if s[0] == 0 and d[1] != s[1]:
        raise MetadataError(f"draft schema 0.{d[1]} is not compatible with reader 0.{s[1]}: 0.x minors are breaking")
    if d[1] > s[1]:
        if not allow_newer_minor:
            raise MetadataError(f"schema {doc_version} is newer than the reader's {supported}")
        return "newer-minor"
    return "exact" if d[:2] == s[:2] else "older-minor"


def read_export(text: str, supported: str = SCHEMA_VERSION, allow_newer_minor: bool = False) -> dict:
    """Parse and validate an export. Rejects malformed JSON, wrong format, unsupported versions, schema violations,
    and an `encoding` member that is not a structurally valid encoding source (S.validate_encoding_source)."""
    try:
        doc = S.parse_json(text.encode("utf-8") if isinstance(text, str) else text, "metadata export")
    except S.SourceError as e:
        raise MetadataError(str(e)) from None
    if not isinstance(doc, dict) or doc.get("format") != EXPORT_FORMAT:
        raise MetadataError("not an aix-isa-metadata document")
    mode = check_version(doc.get("schema_version"), supported, allow_newer_minor)
    schema = load_schema()
    schema_validate(doc, schema, schema, "$", allow_unknown=(mode == "newer-minor"))
    try:
        S.validate_encoding_source(doc["encoding"])
    except (S.SourceError, KeyError, TypeError, AttributeError, ValueError) as e:
        raise MetadataError(f"$.encoding: not a valid encoding source ({e})") from None
    return doc


__all__ = ["MetadataError", "load_semantics_source", "access_summary", "build_export", "export_text", "serialize", "read_export",
           "check_version", "schema_validate", "load_schema", "cross_check", "SCHEMA_VERSION", "SCHEMA_STATUS"]
