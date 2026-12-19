"""ISA-S1 S1-c: the draft semantic metadata, its schema, the export envelope and the version policy."""
import copy
import json
import os

import pytest

from aix_isa import semantics as M
from aix_isa import source as S
from aix_isa.encoding import OPCODES

ROOT = os.path.join(os.path.dirname(__file__), "..")
EXPORT_PATH = os.path.join(ROOT, "generated", "draft", "aix_isa_metadata.json")
SEM = M.load_semantics_source()


def test_every_opcode_has_exactly_one_record():
    assert set(SEM["instructions"]) == set(OPCODES)


def test_export_is_deterministic_and_the_committed_draft_is_current():
    a, b = M.export_text(), M.export_text()
    assert a == b and a.endswith("\n") and "\n\n" not in a[-2:]
    with open(EXPORT_PATH, encoding="utf-8") as fh:
        assert fh.read() == a, "run `python -m aix_isa export-metadata`"


def test_envelope_identifies_every_version_and_the_exact_sources():
    doc = M.build_export()
    assert doc["format"] == "aix-isa-metadata" and doc["schema_status"] == "draft"
    assert doc["schema_version"] == M.SCHEMA_VERSION == M.load_schema()["x-schema-version"]
    assert doc["encoding_version"] == 1 and doc["isa_version"] == "0.1.0"
    assert doc["specification_revision"] == "v0.1.0-E9"
    for src in doc["sources"]:
        assert src["sha256"] == S.sha256(S.source_bytes(src["name"]))


def test_the_export_validates_against_the_schema():
    M.read_export(M.export_text())


def _doc():
    return json.loads(M.export_text())


@pytest.mark.parametrize("name,mutate", [
    ("wrong_format", lambda d: d.__setitem__("format", "x")),
    ("missing_member", lambda d: d.pop("sources")),
    ("unknown_member", lambda d: d.__setitem__("extra", 1)),
    ("bad_hash", lambda d: d["sources"][0].__setitem__("sha256", "abc")),
    ("bad_status", lambda d: d["semantics"]["instructions"]["MMA"]["operands"][0]["domain"].__setitem__("status", "maybe")),
    ("bad_scratchpad", lambda d: d["semantics"]["instructions"]["MMA"]["operands"][1]["domain"].__setitem__("scratchpads", ["L2"])),
    ("unbounded_predicate", lambda d: d["semantics"]["instructions"]["MMA"]["operands"][0]["effect"]["cases"][0].__setitem__(
        "when", [{"expr": "accumulate and not wide"}])),
    ("bad_clause_reference", lambda d: d["semantics"]["instructions"]["MMA"].__setitem__("basis", ["section 5"])),
    ("unknown_instruction_member", lambda d: d["semantics"]["instructions"]["MMA"].__setitem__("latency", 3)),
    ("derived_member", lambda d: d["derived"].__setitem__("schedule", {})),
])
def test_malformed_exports_are_rejected(name, mutate):
    d = _doc()
    mutate(d)
    with pytest.raises(M.MetadataError):
        M.read_export(json.dumps(d))


def test_malformed_json_is_rejected():
    for bad in ("", "{", "[]", '{"format": "aix-isa-metadata"}', '{"a": 1, "a": 1}'):
        with pytest.raises(M.MetadataError):
            M.read_export(bad)


@pytest.mark.parametrize("version,allow,ok", [
    ("0.1.0", False, True), ("0.1.7", False, True),          # patch: editorial, accepted
    ("0.2.0", False, False), ("0.2.0", True, False),         # 0.x minors are breaking: never accepted
    ("1.0.0", False, False), ("x.y", False, False),
])
def test_version_policy_for_the_draft_reader(version, allow, ok):
    if ok:
        M.check_version(version, allow_newer_minor=allow)
    else:
        with pytest.raises(M.MetadataError):
            M.check_version(version, allow_newer_minor=allow)


def test_version_policy_after_1_0():
    assert M.check_version("1.2.0", "1.2.3") == "exact"
    assert M.check_version("1.1.9", "1.2.0") == "older-minor"
    with pytest.raises(M.MetadataError):
        M.check_version("1.3.0", "1.2.0")
    assert M.check_version("1.3.0", "1.2.0", allow_newer_minor=True) == "newer-minor"
    with pytest.raises(M.MetadataError):
        M.check_version("2.0.0", "1.9.0", allow_newer_minor=True)


def _broken(fn):
    s = copy.deepcopy(SEM)
    fn(s)
    return s


@pytest.mark.parametrize("name,mutate", [
    ("established_without_basis", lambda s: s["instructions"]["MMA"]["operands"][1]["domain"].__setitem__("basis", [])),
    ("unresolved_without_open_item", lambda s: s["instructions"]["VGATE"]["operands"][0]["domain"].pop("open")),
    ("unknown_open_item", lambda s: s["instructions"]["VNEG"]["open"].append("ZZ-9")),
    ("operand_not_an_encoded_field", lambda s: s["instructions"]["MMA"]["operands"][1].__setitem__("field", "alpha")),
    ("predicate_on_unknown_field", lambda s: s["instructions"]["MMA"]["operands"][0]["effect"]["cases"][0].__setitem__(
        "when", [{"field": "beta", "eq": True}])),
    ("complete_with_unresolved_fact", lambda s: s["instructions"]["VGATE"].__setitem__("completeness", "complete")),
    ("partial_with_contradiction", lambda s: s["instructions"]["STORE.IDX"].__setitem__("completeness", "partial")),
    ("record_missing", lambda s: s["instructions"].pop("VSEL")),
    ("unknown_fault", lambda s: s["instructions"]["LOAD.2D"]["faults"].append("OOPS")),
])
def test_cross_check_rejects_inconsistent_sources(name, mutate):
    with pytest.raises(M.MetadataError):
        M.cross_check(_broken(mutate))


def _statuses(rec):
    for _, n in M._walk(rec):
        if isinstance(n, dict) and "status" in n:
            yield n


def test_nothing_about_vfill_is_established():
    rec = SEM["instructions"]["VFILL"]
    assert rec["completeness"] == "encoded-undocumented"
    assert {n["status"] for n in _statuses(rec["operands"])} <= {"unresolved", "not-applicable"}
    assert all(n["status"] != "established" for n in (rec["operands"][0][k] for k in ("domain", "effect", "extent")))


def test_contradictions_are_explicit_and_exactly_the_recorded_ones():
    kinds = {k: v["kind"] for k, v in SEM["open_items"].items()}
    assert sorted(k for k, v in kinds.items() if v == "contradiction") == ["M-1", "M-2", "M-3", "M-4", "M-5", "M-6", "Q-1"]
    contradictory_ops = sorted(op for op, r in SEM["instructions"].items() if r["completeness"] == "contradictory")
    assert contradictory_ops == ["LOAD.IDX", "RECV.ANY", "SEND", "STORE.IDX", "VMASK"]


def test_incomplete_addressing_is_preserved():
    ins = SEM["instructions"]
    assert ins["LOAD.3D"]["dram"]["bytes"]["status"] == "unresolved"
    for op in ("LOAD.2D", "STORE.2D"):
        cases = ins[op]["dram"]["bytes"]["cases"]
        assert {c["when"][0]["field"] for c in cases if c["status"] == "unresolved"} == {"row0", "col0"}


def test_tile_state_effects_are_separate_from_data_effects():
    vcvt = SEM["instructions"]["VCVT"]["operands"][0]
    assert vcvt["state"]["p_ready"]["cases"][0] == {"when": [{"field": "inplace", "eq": True}], "default": "set",
                                                    "status": "established", "basis": ["§6.3"]}
    mma = SEM["instructions"]["MMA"]["operands"]
    assert mma[0]["effect"]["cases"][0]["effect"] == "read-write"                 # conditional accumulator read
    assert mma[0]["slots"]["cases"][0]["slots"] == 4                               # wide extent
    assert mma[1]["requires"][0]["attribute"] == "p-ready"                         # a state requirement, not a read
    assert SEM["instructions"]["VNEG"]["operands"][0]["state"]["valid_region"]["default"] == {"rule": "preserve"}


def test_no_compiler_or_mlir_policy_terms_in_the_metadata():
    text = M.export_text().lower()
    for term in ("mlir", "dialect", "tiling", "bufferiz", "schedul", "pipelin", "allocat", "tilelang", "tvm"):
        assert term not in text, term
