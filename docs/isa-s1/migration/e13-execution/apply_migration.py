"""MIG-1: the E9-to-E13 metadata edits of the migration plan revision 2 (section 3, with section 0 governing).

Run once from the repository root on the INT-1 state:  python3 docs/isa-s1/migration/e13-execution/apply_migration.py
Every edit asserts the corrected-baseline value it replaces (fail closed: any mismatch raises before anything is
written). Writes python/aix_isa/data/isa_semantics.json only (indent 1, UTF-8, trailing newline, as the baseline) and
logs one line per edit to docs/isa-s1/migration/e13-execution/applied-edits.tsv. Imports nothing from aix_isa.
"""
import copy
import hashlib
import json
import os

SRC = "python/aix_isa/data/isa_semantics.json"
LOG = "docs/isa-s1/migration/e13-execution/applied-edits.tsv"
BASE_SHA = "3339a6aa89d4ad6b8eb93b4bc4ce0a14a15211a14089aa08771ce2aa0d09f276"

raw = open(SRC, "rb").read()
assert hashlib.sha256(raw).hexdigest() == BASE_SHA, "not the accepted corrected baseline"
sem = json.loads(raw)
I = sem["instructions"]
log = []


def op_(rec, name):
    return next(o for o in rec["operands"] if o["name"] == name)


def put(mg, path, obj, key, expect, new):
    """obj[key]: expect -> new. expect=ABSENT means the member must not exist."""
    if expect is ABSENT:
        assert key not in obj, (mg, path, "already present")
    else:
        assert obj.get(key) == expect, (mg, path, obj.get(key))
    obj[key] = copy.deepcopy(new)
    log.append((mg, path, "set" if expect is not ABSENT else "add"))


ABSENT = object()

# ------------------------------------------------------------------ envelope (MG-V-1; D-2)
put("MG-V-1", "specification_revision", sem, "specification_revision", "v0.1.0-E9", "v0.1.0-E13")
old_desc = sem["description"]
tag = "(ISA-S1 S1-c, corrective revision against v0.1.0-E9)"
assert old_desc.count(tag) == 1
put("D-2", "description", sem, "description", old_desc,
    old_desc.replace(tag, "(ISA-S1 S1-c, corrective revision against v0.1.0-E9, migrated to v0.1.0-E13)"))

# ------------------------------------------------------------------ E10
SFU_NUM = {
    "VEXP2": (["§5.3", "§9"], ["§5.3", "§9", "§9.1", "E10"],
              "SFU accuracy, the VEXP2 cutoff for large negative inputs and the special values are given by §5.3, "
              "§9 and §9.1 (E10) and are not represented as data. In the fused form (vec present) the rounding of "
              "the subtraction is not specified (E10)."),
    "VRCP": (["§5.3", "§9"], ["§5.3", "§9", "§9.1", "E10"],
             "SFU accuracy and the special values are given by §5.3, §9 and §9.1 (E10) and are not represented as "
             "data."),
    "VLOG2": (["§5.3", "§9"], ["§5.3", "§9", "E10"],
              "SFU accuracy is given by §5.3 and §9 (E10) and is not represented as data."),
    "VSIGMOID": (["§5.3", "§9"], ["§5.3", "§9", "E10"],
                 "SFU accuracy is given by §5.3 and §9 (E10) and is not represented as data."),
    "VEXP2.SUM": (["§5.3", "§9", "E1"], ["§5.3", "§9", "§9.1", "E1", "E10"],
                  "SFU accuracy is given by §5.3, §9 and §9.1, and the summation order of the row sum by E1; neither "
                  "is represented as data. The values the fused row sum adds and the rounding of the fused "
                  "subtraction are not specified (E10 defers them)."),
}
for op, (old_b, new_b, note) in SFU_NUM.items():          # MG-E10-1, MG-E10-2 (R2-3)
    n = I[op]["numerics"]
    mg = "MG-E10-2" if op == "VEXP2.SUM" else "MG-E10-1"
    put(mg, f"{op}.numerics.basis", n, "basis", old_b, new_b)
    put(mg, f"{op}.numerics.note", n, "note", n["note"], note)

for op in ("VEXP2", "VRCP", "VLOG2", "VSIGMOID", "VEXP2.SUM"):  # MG-E10-5
    put("MG-E10-5", f"{op}.basis", I[op], "basis", ["§5.3"], ["§5.3", "§9", "E10"])

put("MG-E10-3", "VMAX.element_semantics", I["VMAX"], "element_semantics", ABSENT, {
    "status": "established", "basis": ["§5.3", "E10"],
    "statement": "For each element, max(src, vec[r]) or max(src, imm). For non-NaN operands the larger operand, "
                 "ordered as for VROWMAX; +0 and −0 give +0, two −0 give −0 (Z1). If either operand is a NaN the "
                 "result is a NaN (§9 NaN results; N1). The sign, payload and quietness of a NaN result are not "
                 "specified."})

put("MG-E10-4", "VROWMAX.element_semantics", I["VROWMAX"], "element_semantics",
    {"status": "established", "basis": ["E6"],
     "statement": "Uses the +0 > −0 tie rule: a tie between +0 and −0 gives +0."},
    {"status": "established", "basis": ["§5.3", "E6", "E10"],
     "statement": "Per-row max over the valid columns. For non-NaN elements the largest element, with −∞ below and "
                  "+∞ above every finite value; ties between +0 and −0 give +0 (E6); a row of −0 only gives −0. If "
                  "any element is a NaN the result is a NaN (§9 NaN results; N1). The sign, payload and quietness "
                  "of a NaN result are not specified."})

TS2 = {"status": "unresolved", "open": ["TS-2"]}
for op in ("VEXP2", "VRCP", "VLOG2", "VSIGMOID"):          # MG-E10-7 (R2-5)
    new = {"status": "established", "basis": ["§5.3", "E10"], "default": "operand-valid"}
    if op == "VEXP2":                                       # D-1: the fused form fails closed (R2-5 reason column)
        new["cases"] = [{"when": [{"field": "vec", "present": True}], "status": "unresolved", "open": ["TS-2"]}]
    put("MG-E10-7", f"{op}.t.extent", op_(I[op], "t"), "extent", TS2, new)

# ------------------------------------------------------------------ E11
N0 = ("Conditional (E11): where the same instruction with N ≥ 1 output columns is legal and its effects are "
      "established by other facts of this record, N = 0 (no columns in the valid region of b{t}) is legal zero work: "
      "no element of acc is written, and its data, valid region and P-ready are unchanged. Its ordering "
      "classification is that of the N ≥ 1 form (GR-10). This constraint establishes no form that is not otherwise "
      "established: in particular nothing for MMA.MASKED, row0 ≠ 0, wide = 1, M = 0 or partial-tile operands, "
      "beyond the case N = 0 of a form that is otherwise established. N is runtime-derived and is not a predicate "
      "(SC-10).")
T_TXT = {"MMA": "", "MMA.T": "; for MMA.T, no rows of b, and only when T_K = T_N", "MMA.MASKED": ""}
for op in ("MMA", "MMA.T", "MMA.MASKED"):
    rec = I[op]
    assert all(c["id"] != "n-zero-zero-work" for c in rec["constraints"])
    rec["constraints"].append({"id": "n-zero-zero-work", "kind": "described", "checkable": False,
                               "statement": N0.format(t=T_TXT[op]),
                               "fault": None, "status": "established", "basis": ["§5.4", "E11"]})
    log.append(("MG-E11-1", f"{op}.constraints[n-zero-zero-work]", "add"))
    acc = op_(rec, "acc")
    put("MG-E11-2", f"{op}.acc.state.valid_region.note", acc["state"]["valid_region"], "note", ABSENT,
        "When N = 0 (constraint n-zero-zero-work) the valid region is unchanged (E11). N is runtime-derived and is "
        "not a predicate (SC-10).")
    put("MG-E11-3", f"{op}.acc.extent.note", acc["extent"], "note", ABSENT,
        "When N = 0 (constraint n-zero-zero-work) no element is written (E11).")

gr = {g["id"]: g for g in sem["general_rules"]}
put("MG-E11-6", "GR-1.statement", gr["GR-1"], "statement",
    "Elements outside the valid region are undefined after the instruction.",
    "Elements outside the valid region are undefined after the instruction. An MMA with no output columns writes "
    "no element and leaves them unchanged (§5.4, E11).")
put("MG-E11-6", "GR-1.basis", gr["GR-1"], "basis", ["§2.1"], ["§2.1", "E11"])

# ------------------------------------------------------------------ E12 (VFILL)
V = I["VFILL"]
AT7 = {"status": "unresolved", "open": ["AT-7"]}
ZERO = [{"when": [{"field": "rows_valid", "eq": 0}], "status": "unresolved", "open": ["AT-7"]},
        {"when": [{"field": "cols_valid", "eq": 0}], "status": "unresolved", "open": ["AT-7"]}]
put("MG-E12-1", "VFILL.completeness", V, "completeness", "encoded-undocumented", "partial")
put("MG-E12-2", "VFILL.basis", V, "basis", ["§12", "E9"], ["§5.3", "§12", "E12"])
d = op_(V, "dst")
put("MG-E12-3", "VFILL.dst.domain", d, "domain", AT7, {
    "status": "established", "basis": ["E12"], "scratchpads": ["ACC", "VEC"],
    "note": "ACC: one slot. VEC: a 2-D tile only; a row tile is outside the domain (E12). The slot kind is a "
            "per-slot device property (GR-2) and is not expressed as a predicate."})
put("MG-E12-3", "VFILL.dst.requires", d, "requires", [], [
    {"attribute": "kind-2d", "when": [{"operand": "dst", "in": ["VEC"]}], "fault": None, "status": "established",
     "basis": ["E12"]}])
put("MG-E12-4", "VFILL.dst.effect", d, "effect", AT7, {"status": "established", "basis": ["E12"], "default": "write"})
put("MG-E12-5", "VFILL.dst.extent", d, "extent", AT7,
    {"status": "established", "basis": ["E12"], "default": "valid-fields", "cases": ZERO})
put("MG-E12-6", "VFILL.dst.slots", d, "slots", AT7, {"status": "established", "basis": ["E12"], "default": 1})
put("MG-E12-7", "VFILL.dst.state.valid_region", d["state"], "valid_region", AT7,
    {"status": "established", "basis": ["E12", "§2.1"], "default": {"rule": "replace", "from": "fields"},
     "cases": ZERO})
put("MG-E12-8", "VFILL.dst.state.p_ready", d["state"], "p_ready", AT7,
    {"status": "established", "basis": ["E12"], "default": "clear", "applies_when": [{"operand_in": ["ACC"]}]})
put("MG-E12-9", "VFILL.element_semantics", V, "element_semantics", ABSENT, {
    "status": "established", "basis": ["E12"],
    "statement": "Every written element receives the binary32 bit pattern of imm unchanged, as an FP32 element: no "
                 "conversion and no rounding; the sign of zero and every NaN payload are kept bit for bit."})
put("MG-E12-10/11", "VFILL.constraints", V, "constraints", [], [
    {"id": "rows-le-tm", "kind": "le-device", "field": "rows_valid", "param": "T_M", "fault": None,
     "status": "established", "basis": ["E12"]},
    {"id": "cols-le-tn", "kind": "le-device", "field": "cols_valid", "param": "T_N",
     "when": [{"operand": "dst", "in": ["ACC"]}], "fault": None, "status": "established", "basis": ["E12"]},
    {"id": "cols-le-tv", "kind": "le-device", "field": "cols_valid", "param": "T_V",
     "when": [{"operand": "dst", "in": ["VEC"]}], "fault": None, "status": "established", "basis": ["E12"]},
    {"id": "outside-domain", "kind": "described", "checkable": False,
     "statement": "A VFILL into a VEC row tile, or one whose result is meant as INT32 elements, is outside the "
                  "domain: neither legal nor illegal, and not specified (E12). A dst in INP, WGT or STATE, or an "
                  "extent beyond the tile shape, is illegal. Neither an illegal nor an out-of-domain VFILL is "
                  "conformant; no fault is assigned and hardware need not detect it.",
     "fault": None, "status": "established", "basis": ["E12"]}])
assert V["faults"] == [] and V["open"] == ["AT-7"]          # MG-E12-12, MG-E12-14: unchanged
log.append(("MG-E12-12", "VFILL.faults", "unchanged"))
log.append(("MG-E12-14", "VFILL.open", "unchanged"))
put("MG-E12-15", "VFILL.dram", V, "dram", {"class": "none", "status": "unresolved", "open": ["AT-7"]},
    {"class": "none", "status": "established", "basis": ["E12"]})
at7 = sem["open_items"]["AT-7"]
put("MG-E12-13", "open_items.AT-7.title", at7, "title",
    "VFILL: operand domain, immediate representation, written extent, valid-region and P-ready effects",
    "VFILL outside the E12 domain: VEC row tile, INT32 elements, zero extent")
put("MG-E12-13", "open_items.AT-7.clauses", at7, "clauses", ["§5.3", "§12", "E9"], ["§5.3", "E12"])
put("MG-E12-13", "open_items.AT-7.note", at7, "note", ABSENT,
    "Until v0.1.0-E12: 'VFILL: operand domain, immediate representation, written extent, valid-region and P-ready "
    "effects' (§5.3, §12, E9). Narrowed in place by E12 (MQ-3).")

# ------------------------------------------------------------------ E13
assert "GR-9" not in gr and "GR-10" not in gr
sem["general_rules"].append({"id": "GR-9", "status": "established", "basis": ["§8.2", "E13"],
    "statement": "Two writes of the same tile by different queues must be ordered by happens-before (§8.2 "
                 "obligation 5). After an unordered conflict the tile's elements, valid region and P-ready are "
                 "unspecified, and a later ordered write specifies only what it writes and sets. Not represented per "
                 "instruction (GR-8)."})
log.append(("MG-E13-1", "general_rules[GR-9]", "add"))
sem["general_rules"].append({"id": "GR-10", "status": "established", "basis": ["§8.2", "E13"],
    "statement": "For ordering (§8.2 obligations 1, 2 and 5, and §8.4) an instruction writes a tile that §5 gives it "
                 "as a destination operand and reads a tile that §5 gives it as a source operand, by reference, "
                 "whether or not any element is accessed: a LOAD.* whose execution sets the valid region of dst "
                 "writes dst; an MMA with no output columns writes acc; an in-place operand is read and written. "
                 "This classification is distinct from data effects and tile-state effects, and makes no form "
                 "legal."})
log.append(("MG-E13-2", "general_rules[GR-10]", "add"))

out = json.dumps(sem, indent=1, ensure_ascii=False) + "\n"
with open(SRC, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(LOG, "w", encoding="utf-8") as fh:
    fh.write("item\tpath\taction\n")
    for row in log:
        fh.write("\t".join(row) + "\n")
print(len(log), "edits;", hashlib.sha256(out.encode("utf-8")).hexdigest())
