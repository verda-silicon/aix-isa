"""ISA-S1 S1-c: the draft semantic metadata, its schema, the export envelope and the version policy."""
import copy
import json
import os
import re

import pytest

from aix_isa import semantics as M
from aix_isa import source as S
from aix_isa.encoding import FIELD_SPECS, OPCODES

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
    assert doc["specification_revision"] == "v0.1.0-E17"                           # E17 (G-4 step 1)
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
    # S1-c corrective (SCR-10, SCR-1, SCR-30): closed vocabularies, a status on every case, a valid encoding member
    ("open_effect_vocabulary", lambda d: d["semantics"]["instructions"]["MMA"]["operands"][0]["effect"].__setitem__(
        "default", "writes")),
    ("open_extent_vocabulary", lambda d: d["semantics"]["instructions"]["VNEG"]["operands"][0]["extent"].__setitem__(
        "default", "everything")),
    ("open_p_ready_vocabulary", lambda d: d["semantics"]["instructions"]["VCVT"]["operands"][0]["state"]["p_ready"][
        "cases"][0].__setitem__("default", "maybe")),
    ("open_dram_vocabulary", lambda d: d["semantics"]["instructions"]["LOAD.2D"]["dram"]["scales"].__setitem__(
        "default", "inline")),
    ("case_without_status", lambda d: d["semantics"]["instructions"]["MMA"]["operands"][0]["effect"]["cases"][0].pop(
        "status")),
    ("bad_encoding_member", lambda d: d["encoding"].__setitem__("format", "x")),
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
    ("0.2.0", False, True), ("0.2.7", False, True),          # patch: editorial, accepted
    ("0.3.0", False, False), ("0.3.0", True, False),         # 0.x minors are breaking: never accepted
    ("0.1.0", False, False),                                 # nor an older 0.x minor (schema 0.1.0 -> 0.2.0, SCR-10)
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
    ("case_without_status", lambda s: s["instructions"]["MMA"]["operands"][0]["effect"]["cases"][0].pop("status")),
    ("constraint_fault_not_in_record", lambda s: s["instructions"]["VCVT"]["constraints"][1].__setitem__(
        "fault", "BAD_SHAPE")),
    ("requirement_fault_not_in_record", lambda s: s["instructions"]["STORE.IDX"]["operands"][1]["requires"][0].__setitem__(
        "fault", "BAD_SHAPE")),
])
def test_cross_check_rejects_inconsistent_sources(name, mutate):
    with pytest.raises(M.MetadataError):
        M.cross_check(_broken(mutate))


def _statuses(rec):
    for _, n in M._walk(rec):
        if isinstance(n, dict) and "status" in n:
            yield n


def _operand(op, name):
    return next(o for o in SEM["instructions"][op]["operands"] if o["name"] == name)


def test_vfill_facts_are_exactly_those_of_e12():                                # TC-2 (migration, MG-E12-1 to MG-E12-15)
    rec = SEM["instructions"]["VFILL"]
    assert rec["completeness"] == "partial" and rec["basis"] == ["§5.3", "§12", "E12"]
    assert rec["faults"] == [] and rec["open"] == ["AT-7"]
    (dst,) = rec["operands"]
    assert dst["domain"]["status"] == "established" and dst["domain"]["basis"] == ["E12"]
    assert dst["domain"]["scratchpads"] == ["ACC", "VEC"] and "cases" not in dst["domain"]   # no INP, WGT or STATE
    assert dst["requires"] == [{"attribute": "kind-2d", "when": [{"operand": "dst", "in": ["VEC"]}], "fault": None,
                                "status": "established", "basis": ["E12"]}]
    assert dst["effect"] == {"status": "established", "basis": ["E12"], "default": "write"}
    assert dst["slots"] == {"status": "established", "basis": ["E12"], "default": 1}
    zero = [{"when": [{"field": "rows_valid", "eq": 0}], "status": "unresolved", "open": ["AT-7"]},
            {"when": [{"field": "cols_valid", "eq": 0}], "status": "unresolved", "open": ["AT-7"]}]
    assert dst["extent"] == {"status": "established", "basis": ["E12"], "default": "valid-fields", "cases": zero}
    assert dst["state"]["valid_region"] == {"status": "established", "basis": ["E12", "§2.1"],
                                            "default": {"rule": "replace", "from": "fields"}, "cases": zero}
    assert dst["state"]["p_ready"] == {"status": "established", "basis": ["E12"], "default": "clear",
                                       "applies_when": [{"operand_in": ["ACC"]}]}
    es = rec["element_semantics"]
    assert es["status"] == "established" and es["basis"] == ["E12"] and "no rounding" in es["statement"]
    assert rec["dram"] == {"class": "none", "status": "established", "basis": ["E12"]}
    cons = {c["id"]: c for c in rec["constraints"]}
    assert set(cons) == {"rows-le-tm", "cols-le-tn", "cols-le-tv", "outside-domain"}
    assert all(c["status"] == "established" and c["basis"] == ["E12"] and c["fault"] is None for c in cons.values())
    assert [(cons[k]["kind"], cons[k]["field"], cons[k]["param"], cons[k].get("when"))
            for k in ("rows-le-tm", "cols-le-tn", "cols-le-tv")] == [
        ("le-device", "rows_valid", "T_M", None),
        ("le-device", "cols_valid", "T_N", [{"operand": "dst", "in": ["ACC"]}]),
        ("le-device", "cols_valid", "T_V", [{"operand": "dst", "in": ["VEC"]}])]
    assert cons["outside-domain"]["kind"] == "described" and cons["outside-domain"]["checkable"] is False
    # every fact that is not established is exactly a zero-extent case, open AT-7
    assert [n for n in _statuses(rec) if n["status"] != "established"] == zero + zero
    at7 = SEM["open_items"]["AT-7"]
    assert at7["clauses"] == ["§5.3", "E12"] and "Until v0.1.0-E12" in at7["note"]      # narrowed in place (MQ-3)


def test_contradictions_are_explicit_and_exactly_the_recorded_ones():
    kinds = {k: v["kind"] for k, v in SEM["open_items"].items()}
    assert sorted(k for k, v in kinds.items() if v == "contradiction") == [
        "M-1", "M-2", "M-3", "M-4", "M-5", "M-6", "M-7", "OQ-1", "Q-1"]                   # M-7, OQ-1: SCR-27, SCR-7
    contradictory_ops = sorted(op for op, r in SEM["instructions"].items() if r["completeness"] == "contradictory")
    assert contradictory_ops == ["LOAD.IDX", "RECV.ANY", "SEND", "SETBASE", "STORE.IDX", "VMASK", "VTOPK"]


_E17_WHEN_LOAD = [{"field": "row0", "eq": 0}, {"field": "col0", "eq": 0}]
_E17_WHEN_STORE = _E17_WHEN_LOAD + [{"field": "wide", "eq": False}]


def test_incomplete_addressing_is_preserved():
    # SCR-5: E9 leaves the meaning of row0 / col0 unspecified whatever their value, zero included (G-4)
    ins = SEM["instructions"]
    b = ins["LOAD.3D"]["dram"]["bytes"]
    assert b["status"] == "unresolved" and b["open"] == ["G-4"] and "default" not in b and "cases" not in b
    assert _operand("LOAD.3D", "dst")["extent"] == {"status": "unresolved", "open": ["G-4"]}
    # E17 (ET17-1): G-4 still governs LOAD.2D / STORE.2D at fact level; the zero-offset case fails closed (XP-6, G-4)
    for op, name, when in (("LOAD.2D", "dst", _E17_WHEN_LOAD), ("STORE.2D", "src", _E17_WHEN_STORE)):
        for fact in (ins[op]["dram"]["bytes"], _operand(op, name)["extent"]):
            assert fact["status"] == "unresolved" and fact["open"] == ["G-4"] and "default" not in fact, op
            assert fact["cases"] == [{"when": when, "status": "unresolved", "open": ["XP-6", "G-4"]}], op
            assert set(fact) == {"status", "open", "cases", "note"} and "asserts no" in fact["note"], op
    for op in ("LOAD.2D", "LOAD.3D"):
        assert _operand(op, "dst")["state"]["valid_region"] == {"status": "unresolved", "open": ["G-4"]}


def test_tile_state_effects_are_separate_from_data_effects():
    vcvt = SEM["instructions"]["VCVT"]["operands"][0]
    assert vcvt["state"]["p_ready"]["cases"][0] == {"when": [{"field": "inplace", "eq": True}], "status": "unresolved",
                                                    "open": ["XP-5", "OQ-2"]}     # E16 R2-2: CP-3 (was set, §6.3)
    assert next(c for c in SEM["instructions"]["VCVT"]["constraints"] if c["id"] == "inplace-p-ready")["status"] == \
        "established"                                                              # rule 1 is carried as text
    mma = SEM["instructions"]["MMA"]["operands"]
    assert mma[0]["effect"]["cases"][0]["effect"] == "read-write"                 # conditional accumulator read
    assert mma[0]["slots"]["cases"][0]["slots"] == 4                               # wide extent
    assert mma[1]["requires"][0]["attribute"] == "p-ready"                         # a state requirement, not a read
    assert SEM["instructions"]["VNEG"]["operands"][0]["state"]["valid_region"]["default"] == {"rule": "preserve"}


def test_no_compiler_or_mlir_policy_terms_in_the_metadata():
    text = M.export_text().lower()
    for term in ("mlir", "dialect", "tiling", "bufferiz", "schedul", "pipelin", "allocat", "tilelang", "tvm"):
        assert term not in text, term


# ---------------------------------------------------------------- S1-c corrective revision against E9 (SCR-n)

def test_every_conditional_alternative_states_its_status():                     # SCR-1 (RVF-1)
    for path, n in M._walk(SEM):
        if isinstance(n, dict) and "when" in n:
            assert "status" in n, path


def test_access_summary_is_labelled_as_a_may_summary_of_data_effects():         # SCR-9 (RVF-9, SC-4)
    desc = M.load_schema()["$defs"]["access_summary"]["description"]
    assert "union" in desc and "data effects" in desc and "not an ordering classification" in desc
    assert "not an" in M.access_summary.__doc__ and "ordering" in M.access_summary.__doc__


def test_the_export_states_the_consumer_rules():                                # SCR-9 (SC-1, SC-7)
    desc = M.build_export()["semantics"]["description"]
    assert "only an established fact" in desc and "never permission" in desc and "a complete record included" in desc


def test_no_extent_is_established_beyond_its_clause():                          # SCR-2, SCR-5, SCR-34
    for op, name in (("VSUB", "src"), ("VMUL", "src"), ("VADD", "src"), ("VMAX", "src"), ("VSCALE_ACC", "acc"),
                     ("VEXP2.SUM", "t"), ("VCOPY", "dst")):
        assert _operand(op, name)["extent"] == {"status": "unresolved", "open": ["TS-2"]}, op
    sfu = {"status": "established", "basis": ["§5.3", "E10"], "default": "operand-valid"}  # TC-4 (migration, MG-E10-7)
    for op in ("VRCP", "VLOG2", "VSIGMOID"):
        assert _operand(op, "t")["extent"] == sfu, op
    assert _operand("VEXP2", "t")["extent"] == dict(sfu, cases=[                       # the fused form fails closed
        {"when": [{"field": "vec", "present": True}], "status": "unresolved", "open": ["TS-2"]}])
    established = {(op, o["name"]): o["extent"]["default"] for op, r in SEM["instructions"].items() for o in r["operands"]
                   if o["extent"]["status"] == "established"}
    assert established == {("LOAD.IDX", "dst"): "index-rows", ("LOAD.IDX", "idx"): "index-entries",
                           ("STORE.IDX", "idx"): "index-entries", ("VNEG", "src"): "operand-valid",
                           ("VROWMAX", "src"): "operand-valid", ("VFILL", "dst"): "valid-fields",
                           ("VEXP2", "t"): "operand-valid", ("VRCP", "t"): "operand-valid",
                           ("VLOG2", "t"): "operand-valid", ("VSIGMOID", "t"): "operand-valid"}


def test_no_fault_is_attributed_without_a_clause():                             # SCR-3 (RVF-3)
    ins = SEM["instructions"]
    for op in ("LOAD.IDX", "STORE.IDX"):
        assert _operand(op, "idx")["requires"][0]["fault"] is None
    assert "BAD_SHAPE" not in ins["LOAD.IDX"]["faults"]
    assert next(c for c in ins["VCVT"]["constraints"] if c["id"] == "row0-taller-destination")["fault"] is None
    bad_shape = {(op, c["id"]) for op, r in ins.items() for c in r["constraints"] if c["fault"] == "BAD_SHAPE"} | \
                {(op, o["name"]) for op, r in ins.items() for o in r["operands"] for q in o["requires"] if q["fault"] == "BAD_SHAPE"}
    assert bad_shape == {(op, k) for op in ("MMA", "MMA.T", "MMA.MASKED") for k in ("k-nonzero", "k-max-fixed48")}


def test_load_idx_scales_follow_the_qualifier():                                # SCR-4 (RVF-4)
    s = SEM["instructions"]["LOAD.IDX"]["dram"]["scales"]
    assert s["status"] == "established" and s["default"] == "per-qualifier" and "§4" in s["basis"]
    assert [(c["when"], c["status"], c["open"]) for c in s["cases"]] == [
        ([{"field": "region.dtype", "eq": "f8.b32"}], "contradictory", ["M-6"]),
        ([{"field": "region.dtype", "eq": "f4.b32"}], "contradictory", ["M-6"])]


def test_every_vec_capable_operand_has_a_kind_requirement():                    # SCR-8 (RVF-8)
    for op, r in SEM["instructions"].items():
        for o in r["operands"]:
            d = o["domain"]
            sps = set(d.get("scratchpads", [])) | {s for c in d.get("cases", []) if c["status"] == "established"
                                                   for s in c.get("scratchpads", [])}
            if d["status"] == "established" and "VEC" in sps:
                assert any(q["attribute"] in ("kind-row", "kind-2d") for q in o["requires"]), (op, o["name"])


def test_mma_row0_is_not_established_by_a_predicate():                          # SCR-6 (RVF-6)
    for op, item in (("MMA", "XP-1"), ("MMA.MASKED", "OQ-5")):
        acc = _operand(op, "acc")
        for sub in (acc["extent"], acc["state"]["valid_region"]):
            assert sub["cases"] == [{"when": [{"field": "row0", "ne": 0}], "status": "unresolved", "open": [item]}]
    add = next(c for c in SEM["instructions"]["MMA"]["constraints"] if c["id"] == "row0-addendum")
    assert add["kind"] == "described" and add["checkable"] is False and add["fault"] is None and add["basis"] == ["§5.4"]


def test_records_with_unspecified_cases_are_not_complete():                     # SCR-7, SCR-35 (RVF-7, RVF-35)
    ins = SEM["instructions"]
    assert ins["LOOP"]["completeness"] == "partial" and ins["LOOP"]["open"] == ["OQ-3"]
    assert ins["SETBASE"]["completeness"] == "contradictory" and ins["SETBASE"]["open"] == ["OQ-1"]
    assert sorted(op for op, r in ins.items() if r["completeness"] == "complete") == [
        "ENDLOOP", "FINISH", "POP", "PUSH", "SETMASK", "SETSCALE"]


# ---------------------------------------------------------------- E9-to-E13 metadata migration (plan revision 2, section 4)

_ATOM_KEYS = {"field", "eq", "ne", "present", "operand", "in", "operand_in", "device"}


def test_no_predicate_names_a_runtime_quantity():                               # TN-2 (SCP-3, SC-10)
    for op, rec in SEM["instructions"].items():
        fields = {f.name for f in FIELD_SPECS.get(op, [])} | {"region.dtype"}
        for path, n in M._walk(rec, op):
            if not isinstance(n, dict):
                continue
            for atom in n.get("when", []) + n.get("applies_when", []) + n.get("present_when", []):
                assert set(atom) <= _ATOM_KEYS, path
                if "field" in atom:
                    assert atom["field"] in fields and atom["field"] not in ("N", "M", "K"), path
                if "device" in atom:
                    assert atom["device"] not in ("N", "M", "K"), path
    for op in ("MMA", "MMA.T", "MMA.MASKED"):
        c = next(c for c in SEM["instructions"][op]["constraints"] if c["id"] == "n-zero-zero-work")
        assert (c["kind"], c["checkable"], c["fault"], c["status"], c["basis"]) == (
            "described", False, None, "established", ["§5.4", "E11"]), op
        assert "when" not in c and "Conditional (E11)" in c["statement"], op


_NUMERAL_ALLOWED = re.compile(r"§[0-9]+(?:\.[0-9]+)*|\b[A-Za-z][A-Za-z0-9.]*[0-9][A-Za-z0-9.]*\b|\b[A-Z]+-[0-9]+\b|IEEE 754"
                              r"|[+−±]0(?![0-9]|\.[0-9])")


def test_numerics_and_element_semantics_carry_no_numerical_figure():           # TN-3 (SCP-5, SC-9)
    seen = 0
    for op, rec in SEM["instructions"].items():
        for key, member in (("numerics", "note"), ("element_semantics", "statement")):
            if key in rec:
                text = rec[key][member]
                rest = _NUMERAL_ALLOWED.sub("", text)
                assert not re.search(r"[0-9⁰¹²³⁴⁵⁶⁷⁸⁹]", rest), (op, key, rest)
                assert not re.search(r"ulp|toleran|threshold", text, re.I), (op, key)
                seen += 1
    assert seen >= 19                                       # every numerics and element_semantics string is checked


def test_e11_and_e13_general_rules_are_present():                               # TN-4
    gr = {g["id"]: g for g in SEM["general_rules"]}
    assert gr["GR-1"]["basis"] == ["§2.1", "E11"] and "no output columns" in gr["GR-1"]["statement"]
    for rid in ("GR-9", "GR-10"):
        assert gr[rid]["status"] == "established" and gr[rid]["basis"] == ["§8.2", "E13"], rid
    assert "happens-before" in gr["GR-9"]["statement"]
    assert "distinct from data effects" in gr["GR-10"]["statement"] and "makes no form legal" in gr["GR-10"]["statement"]
    assert "GR-6" not in gr                                 # no rule identifies effect with the classification (MQ-5)


# ---------------------------------------------------------------- E16 (E-S1D9): P-ready, route SB-0 (CP-3 fail closed)

_E16_DEST = [("LOAD.IDX", "dst"), ("VSUB", "src"), ("VMUL", "src"), ("VADD", "src"), ("VMAX", "src"), ("VNEG", "src"),
             ("VSCALE_ACC", "acc"), ("VGATE", "acc"), ("VCOPY", "dst"), ("VMASK", "acc"), ("VEXP2", "t"),
             ("VEXP2.SUM", "t"), ("VRCP", "t"), ("VLOG2", "t"), ("VSIGMOID", "t"), ("VSEL", "dst")]
_E16_READ = [("STORE.2D", "src"), ("STORE.IDX", "src"), ("MMA", "a"), ("MMA.T", "a"), ("MMA.MASKED", "a"),
             ("MMA.MASKED", "mask"), ("VROWMAX", "src"), ("VROWSUM", "src"), ("VGATE", "vec"), ("VCOPY", "src"),
             ("VTOPK", "src"), ("VSEL", "a"), ("VSEL", "b"), ("VSEL", "mask"), ("SEND", "src"), ("VCVT", "src")]
_E16_ACC = [("MMA", "acc"), ("MMA.T", "acc"), ("MMA.MASKED", "acc")]


def test_e16_p_ready_destinations_reads_and_accumulators():                     # E16 rules 1 to 3, A-K1; SB-0
    acc = [{"operand_in": ["ACC"]}]
    for op, name in _E16_DEST:
        assert _operand(op, name)["state"]["p_ready"] == {"status": "established", "basis": ["§6.3", "E16"],
                                                          "default": "clear", "applies_when": acc}, (op, name)
    vcvt = _operand("VCVT", "dst")["state"]["p_ready"]
    assert vcvt["cases"] == [{"when": [{"field": "inplace", "eq": True}], "status": "unresolved",
                              "open": ["XP-5", "OQ-2"]},                           # R2-2: no value (ERV16-1)
                             {"when": [{"operand": "dst", "in": ["ACC"]}], "default": "clear", "status": "established",
                              "basis": ["§6.3", "E16"]}]
    for group, item in ((_E16_READ, "XP-3"), (_E16_ACC, "XP-4")):
        for op, name in group:
            f = _operand(op, name)["state"]["p_ready"]
            assert f["status"] == "unresolved" and f["open"] == [item] and f["applies_when"] == acc, (op, name)
            assert "default" not in f and all("default" not in c for c in f.get("cases", [])), (op, name)
            assert f["note"].startswith(f"Representation limit ({item}), not an open question") and \
                "This fact asserts nothing: not set, clear, unchanged or not-applicable, and no permission." in f["note"]
    assert _operand("VCVT", "src")["state"]["p_ready"]["cases"] == [
        {"when": [{"field": "inplace", "eq": True}], "status": "unresolved", "open": ["OQ-2", "XP-3"]}]   # EBV-5
    every = [(op, o["name"]) for op, r in SEM["instructions"].items() for o in r["operands"]
             if set(o["state"]["p_ready"].get("open", [])) & {"XP-3", "XP-4"}]
    assert sorted(every) == sorted(_E16_READ + _E16_ACC)                            # exactly 16 + 3 = 19 facts
    for op in ("MMA", "MMA.T", "MMA.MASKED"):
        c = next(c for c in SEM["instructions"][op]["constraints"] if c["id"] == "acc-p-ready")
        assert (c["kind"], c["checkable"], c["fault"], c["status"], c["basis"]) == (
            "described", False, None, "established", ["§5.4", "§6.3", "E11", "E16"]), op
        assert "except where the paragraph 'MMA with no output columns'" in c["statement"] and "XP-4" in c["statement"]
        assert "XP-4" in SEM["instructions"][op]["open"] and "TS-1" not in SEM["instructions"][op]["open"]


def test_e16_closes_ts1_and_od3_and_marks_representation_limits():               # E16; XP-3, XP-4; consumer rule (4)
    oi = SEM["open_items"]
    assert "TS-1" not in oi and "OD-3" not in oi
    assert "TS-1" not in M.export_text() and "OD-3" not in json.dumps(SEM["instructions"])
    for k in ("XP-3", "XP-4", "XP-5"):
        assert oi[k]["title"].startswith("Not expressible: ") and "E16" in oi[k]["clauses"]
        assert "Representation limit of schema 0.2.0, not an open question of the specification." in oi[k]["note"]
        assert "docs/isa-s1/e16/consumer-applicability.md" in oi[k]["note"]
    desc = M.build_export()["semantics"]["description"]
    assert "(4) an open item titled 'Not expressible' (XP-n) is a limit of this schema" in desc
    gr = {g["id"]: g for g in SEM["general_rules"]}
    assert all(gr[k]["status"] == "established" and "E16" in gr[k]["basis"] for k in ("GR-11", "GR-12", "GR-13"))
    assert "names a tile only as a source does not change its P-ready" in gr["GR-11"]["statement"]
    assert "rule 1 or rule 2 governs it; this makes no such form legal" in gr["GR-11"]["statement"]
    assert "after reset, §10.3 (c) applies" in gr["GR-12"]["statement"]
    assert "an MMA with N = 0 under E11 does not clear it" in gr["GR-13"]["statement"]
    e2s = _operand("VEXP2.SUM", "dst")
    assert e2s["domain"] == {"status": "established", "basis": ["§6.6", "E16"], "scratchpads": ["VEC"]}
    assert e2s["state"]["p_ready"] == {"status": "not-applicable"}
    for op in ("VROWMAX", "VROWSUM", "VEXP2.SUM"):
        assert _operand(op, "dst")["requires"] == [{"attribute": "kind-2d", "fault": None, "status": "established",
                                                    "basis": ["§6.6", "E16"]}], op
        assert _operand(op, "dst")["state"]["valid_region"]["status"] == "unresolved", op     # TS-2: no region rule
    every_con = [(op, c) for op, r in SEM["instructions"].items() for c in r["constraints"]]
    assert sorted((op, c["id"], c["status"]) for op, c in every_con if "basis" not in c) == [
        ("LOOP", "static-count-zero", "unresolved"), ("LOOP", "step-zero", "unresolved"),
        ("SETBASE", "immediate-width", "contradictory"), ("VCVT", "inplace-same-tile", "unresolved")]   # R2-1
    assert all(c.get("basis") for op, c in every_con if c["status"] == "established")
    cons = {(op, c["id"]): c for op, c in every_con if "E16" in c.get("basis", [])}
    assert all(c["kind"] == "described" and c["checkable"] is False and c["fault"] is None and c["status"] == "established"
               for c in cons.values())
    assert sorted(cons) == sorted(
        [(op, "full-tile-closure") for op in ("VSUB", "VMUL", "VADD", "VMAX", "VEXP2", "VEXP2.SUM", "VRCP", "VLOG2",
                                              "VSIGMOID", "VSCALE_ACC", "MMA", "MMA.T")] +
        [("VCVT", "inplace-full-tile-closure"), ("VCVT", "inplace-p-ready"), ("VCOPY", "copy-valid-region"),
         ("MMA.T", "transposed-index"),
         ("VEXP2.SUM", "dst-distinct")] +
        [(op, "per-row-result") for op in ("VROWMAX", "VROWSUM", "VEXP2.SUM")] +
        [(op, "vec-per-row") for op in ("VSUB", "VMUL", "VADD", "VMAX", "VSCALE_ACC", "VEXP2")] +
        [(op, "acc-p-ready") for op in ("MMA", "MMA.T", "MMA.MASKED")])


# ---------------------------------------------------------------- M1 (metadata-only, after E16): scope wording


def test_m1_ts3_and_n_zero_wording_keep_their_conditions():                     # M1-1 to M1-3; not an erratum
    oi = SEM["open_items"]
    assert oi["TS-3"]["kind"] == "unresolved" and oi["TS-3"]["clauses"] == ["§5.4", "§6.2"]
    assert "MMA.T with full operands only when T_K = T_N (§5.4)" in oi["TS-3"]["note"]
    assert "Nothing is narrowed for MMA.T with T_K ≠ T_N, for MMA.MASKED" in oi["TS-3"]["note"]
    text = json.dumps(SEM, ensure_ascii=False)
    assert "(n-zero-zero-work applies)" not in text and "When N = 0 (constraint n-zero-zero-work)" not in text
    cond = "the same instruction with N ≥ 1 is legal and its semantics are established"
    for op, basis in (("MMA", ["§2.1", "E16"]), ("MMA.T", ["§2.1", "§5.4", "E16"])):
        (c,) = [c for c in SEM["instructions"][op]["constraints"] if c["id"] == "full-tile-closure"]
        assert c["status"] == "established" and c["basis"] == basis and c["kind"] == "described", op
        assert "so this constraint does not apply to it" in c["statement"] and "E11 item 1: " in c["statement"], op
        assert cond in c["statement"] and "this constraint establishes no form for it" in c["statement"], op
        assert ("T_K = T_N, and " + cond in c["statement"]) == (op == "MMA.T"), op
    assert not [c for c in SEM["instructions"]["MMA.MASKED"]["constraints"] if c["id"] == "full-tile-closure"]
    for op in ("MMA", "MMA.T", "MMA.MASKED"):
        acc = _operand(op, "acc")
        for fact in (acc["extent"], acc["state"]["valid_region"]):
            assert fact["status"] == "unresolved" and fact["open"] == ["TS-3"], op
            assert fact["note"].startswith("Where constraint n-zero-zero-work applies (E11 item 1: N = 0, "), op
            assert cond in fact["note"] and "This note establishes no form: E11 establishes nothing for MMA.MASKED" \
                in fact["note"], op
            assert ("T_K = T_N, and " in fact["note"]) == (op == "MMA.T"), op


# ---------------------------------------------------------------- E17 (G-4 step 1): zero-offset subset, CP-3 fail closed


def test_e17_zero_offset_subset_is_described_and_fails_closed():                 # E17; XP-6
    oi = SEM["open_items"]
    assert oi["XP-6"]["kind"] == "unresolved" and oi["XP-6"]["title"].startswith("Not expressible: ")
    assert oi["XP-6"]["clauses"] == ["§6.7", "§8.6.4", "E17"]
    assert "Representation limit of schema 0.2.0, not an open question of the specification." in oi["XP-6"]["note"]
    assert "docs/isa-s1/e17/consumer-applicability.md" in oi["XP-6"]["note"]
    assert "G-4 stays open for every other form" in oi["G-4"]["note"] and "LOAD.3D" in oi["G-4"]["note"]
    for op in ("LOAD.2D", "STORE.2D"):
        r = SEM["instructions"][op]
        (c,) = [c for c in r["constraints"] if c["id"] == "zero-offset-addressing"]
        assert c["kind"] == "described" and c["checkable"] is False and c["fault"] is None, op
        assert c["status"] == "established" and c["basis"] == ["§6.7", "§8.6.4", "E17"], op
        for frag in ("address(i, j) = base + i·stride[0] + j·e", "region.stride[1] equals the element size e",
                     "1 ≤ rows_valid ≤ region.shape[0], 1 ≤ cols_valid ≤ region.shape[1]",
                     "accesses beyond region.shape", "adds no fault", "(XP-6)"):
            assert frag in c["statement"], (op, frag)
        assert ("f8.t" in c["statement"]) == (op == "LOAD.2D"), op
        assert ("wide = 0" in c["statement"]) == (op == "STORE.2D"), op
        assert "other qualifier and operand pairs" in c["statement"], op
        assert "XP-6" in r["open"] and "G-4" in r["open"] and r["completeness"] == "partial", op
    assert "XP-6" not in json.dumps(SEM["instructions"]["LOAD.3D"])
    assert not [c for c in SEM["instructions"]["LOAD.3D"]["constraints"] if c["id"] == "zero-offset-addressing"]
    assert _operand("LOAD.2D", "dst")["state"]["valid_region"] == {"status": "unresolved", "open": ["G-4"]}
    cited = sorted((op, p) for op, r in SEM["instructions"].items() for p, n in _e17_walk(r)
                   if isinstance(n, dict) and "XP-6" in n.get("open", []) and p)
    assert cited == [("LOAD.2D", "/dram/bytes/cases[0]"), ("LOAD.2D", "/operands[0]/extent/cases[0]"),
                     ("STORE.2D", "/dram/bytes/cases[0]"), ("STORE.2D", "/operands[0]/extent/cases[0]")]


def _e17_walk(n, path=""):
    yield path, n
    if isinstance(n, dict):
        for k, v in n.items():
            yield from _e17_walk(v, f"{path}/{k}")
    elif isinstance(n, list):
        for i, v in enumerate(n):
            yield from _e17_walk(v, f"{path}[{i}]")
