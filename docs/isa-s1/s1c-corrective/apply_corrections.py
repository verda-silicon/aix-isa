"""S1-c corrective revision against E9: the exact data edits to python/aix_isa/data/isa_semantics.json.

Run once by the author, from the repository root, to produce the committed source. It is a data transformation
only. It imports nothing from aix_isa and validates nothing; the package's own checks run only in the
authorized validation. Every edit asserts the value it replaces, so a reader can trace each change to its
correction (SCR-n) and review finding (RVF-n). Serialization keeps the source's format (indent 1, UTF-8, one
trailing newline).
"""
import json
import sys

PATH = "python/aix_isa/data/isa_semantics.json"
with open(PATH, encoding="utf-8") as fh:
    src = json.load(fh)
I = src["instructions"]
LOG = []


def log(scr, path, what):
    LOG.append(f"{scr}\t{path}\t{what}")


def op_(name, opname):
    for o in I[opname]["operands"]:
        if o["name"] == name:
            return o
    raise KeyError((opname, name))


def declare(opname, item):
    if item not in I[opname]["open"]:
        I[opname]["open"].append(item)


def domain_sps(o):
    d = o["domain"]
    if d["status"] != "established":
        return None
    s = set(d.get("scratchpads", []))
    for c in d.get("cases", []):
        s |= set(c.get("scratchpads", []))
    return s


# ------------------------------------------------------------------ open items
OI = src["open_items"]
SELF = "Defined by this metadata (S1-c); no E9 record defines it."
for k in ("TS-3", "TS-4", "OD-1", "OD-2", "OD-3", "OD-4"):
    assert "note" not in OI[k], k
    OI[k]["note"] = SELF
    log("SCR-26", f"open_items.{k}.note", "self-definition stated")
OI["TS-4"]["note"] = (SELF + " A requirement recorded as kind-2d with status unresolved and this item means that the "
                      "tile-kind requirement is open; it implies neither kind. An operand whose domain is itself open "
                      "carries its domain item instead.")
assert OI["TS-2"]["note"].startswith("§2.1 makes elements outside the valid region undefined; the attribute an instruction "
                                     "leaves is stated only for LOAD.2D/3D (§6.2)")
OI["TS-2"]["note"] = (SELF + " §2.1 makes elements outside the valid region undefined. The attribute an instruction "
                      "leaves is stated for MMA with row0 (§5.4 addendum; recorded as a described constraint, XP-1), "
                      "VCVT in place (§6.3) and VNEG (E9). For LOAD.2D and LOAD.3D it depends on the open meaning of "
                      "row0 / col0 (G-4).")
log("SCR-26", "open_items.TS-2.note", "inconsistency with LOAD.3D removed; self-definition stated")
assert OI["M-7"]["kind"] == "question"
OI["M-7"]["kind"] = "contradiction"
OI["M-7"]["note"] = "Listed among the prose / encoding mismatches of the E9 decision record (docs/review/E9-decision-record.md)."
log("SCR-27", "open_items.M-7.kind", "question -> contradiction")
NEW = {
    "OQ-1": {"kind": "contradiction", "title": "SETBASE immediate: imm64 (§5.7) against s32 imm (§12) and 32-bit registers (§5, §7)",
             "clauses": ["§5", "§5.7", "§7", "§12"], "note": "Raised by the S1-c review (RVF-7)."},
    "OQ-2": {"kind": "unresolved", "title": "VCVT with the in-place qualifier and dst different from src",
             "clauses": ["§5.3", "§6.3"],
             "note": "§5.3 describes the form with dst = src and q = bf16.inplace; it does not state that the other combination is illegal. Raised by the S1-c review (RVF-23)."},
    "OQ-3": {"kind": "unresolved", "title": "LOOP: register form with step = 0; static form with n = 0",
             "clauses": ["§5.7", "§7"],
             "note": "§5.7 gives the register form as the ceiling of R[r] / step; §7 states zero iterations for a count register of 0 only. Raised by the S1-c review (RVF-35)."},
    "OQ-4": {"kind": "unresolved", "title": "Read extent of source operands: which elements an instruction reads",
             "clauses": ["§2.1", "§6.2", "§8.4"],
             "note": "§2.1 states that elements outside the valid region are undefined after the instruction; it does not state which elements an instruction reads. Raised by the S1-c review (RVF-34)."},
    "OQ-5": {"kind": "unresolved", "title": "MMA.MASKED with row0",
             "clauses": ["§5.4"],
             "note": "§5.4 gives MMA.MASKED a row0 operand and the semantics 'As MMA'; the row0 addendum names MMA only. Raised by the S1-c review (RVF-6)."},
    "XP-1": {"kind": "unresolved", "title": "Not expressible: MMA row0 ∈ {0, T_M, …} (a multiple of a device parameter)",
             "clauses": ["§5.4"],
             "note": "The bounded predicates compare a field with a constant, and multiple-of takes an integer. The addendum is recorded as a described constraint; the row0 cases fail closed. For S1-D11."},
}
for k, v in NEW.items():
    assert k not in OI
    OI[k] = v
    log("SCR-0", f"open_items.{k}", "new")

# ------------------------------------------------------------------ description (consumer rules)
src["description"] = (
    "Draft compiler-independent semantic metadata of AIX ISA v0.1 instructions (ISA-S1 S1-c, corrective revision against "
    "v0.1.0-E9). Every fact carries a status. Consumer rules: (1) only an established fact, with its clause basis, may be "
    "relied on; unresolved and contradictory facts cite an open item and assert nothing, whatever values they hold; "
    "(2) the absence of a fact, constraint, requirement or fault is never permission and never a statement that nothing "
    "applies, in any record, a complete record included; (3) a complete record holds no unresolved or contradictory fact "
    "among those recorded; it is not a claim that the instruction is fully specified. Modelling convention (not an ISA "
    "statement): data effects (effect, extent) and tile-state effects (valid_region, p_ready) are recorded as separate "
    "facts. Not accepted; the consumer-facing schema is not frozen.")
log("SCR-9/SCR-21", "description", "consumer rules; GR-6 content moved here as a modelling convention")

# ------------------------------------------------------------------ general rules
GR = src["general_rules"]
assert GR[0]["id"] == "GR-1"
GR[0]["statement"] = "Elements outside the valid region are undefined after the instruction."
log("SCR-21", "general_rules.GR-1.statement", "§2.1 wording")
assert GR[5]["id"] == "GR-6"
del GR[5]
log("SCR-21", "general_rules.GR-6", "removed (modelling principle, not stated by §2.1 / §6.3)")

# ------------------------------------------------------------------ SCR-1 (RVF-1): every case carries a status
CASES = [
    ("STORE.2D", "src", "domain", None), ("STORE.2D", "src", "slots", ["§6.5"]),
    ("MMA", "acc", "domain", None), ("MMA", "acc", "effect", ["§5.4"]), ("MMA", "acc", "slots", ["§6.5"]),
    ("MMA.T", "acc", "effect", ["§5.4"]), ("MMA.MASKED", "acc", "effect", ["§5.4"]),
    ("VSCALE_ACC", "acc", "slots", ["§6.5"]), ("VCVT", "dst", "domain", None), ("VCVT", "src", "effect", ["§5.3", "§6.3"]),
]
for opname, oname, member, basis in CASES:
    c = op_(oname, opname)[member]["cases"]
    assert len(c) == 1 and "status" not in c[0], (opname, oname, member)
    c[0]["status"] = "established"
    if basis is not None:
        assert "basis" not in c[0]
        c[0]["basis"] = basis
    else:
        assert c[0].get("basis")
    log("SCR-1", f"{opname}.{oname}.{member}.cases[0]", "status established" + (f", basis {basis}" if basis else ""))

# ------------------------------------------------------------------ SCR-2 (RVF-2): written extents beyond §5.3
for opname, oname in [("VSUB", "src"), ("VMUL", "src"), ("VADD", "src"), ("VMAX", "src"), ("VSCALE_ACC", "acc"),
                      ("VEXP2", "t"), ("VEXP2.SUM", "t"), ("VRCP", "t"), ("VLOG2", "t"), ("VSIGMOID", "t"), ("VCOPY", "dst")]:
    o = op_(oname, opname)
    assert o["extent"]["status"] == "established" and o["extent"]["default"] in ("operand-valid", "source-valid")
    o["extent"] = {"status": "unresolved", "open": ["TS-2"]}
    declare(opname, "TS-2")
    log("SCR-2", f"{opname}.{oname}.extent", "established -> unresolved TS-2")

# ------------------------------------------------------------------ SCR-3 (RVF-3): fault attributions without a clause
for opname in ("LOAD.IDX", "STORE.IDX"):
    r = op_("idx", opname)["requires"][0]
    assert r["attribute"] == "kind-row" and r["fault"] == "BAD_SHAPE"
    r["fault"] = None
    log("SCR-3", f"{opname}.idx.requires[0].fault", "BAD_SHAPE -> null")
op_("idx", "STORE.IDX")["requires"][0]["basis"] = ["§2.2", "§5.1", "§5.2"]
log("SCR-3", "STORE.IDX.idx.requires[0].basis", "cites §5.1 (the index semantics §5.2 refers to)")
assert I["LOAD.IDX"]["faults"] == ["IDX_RANGE", "IDX_SHORT", "PAGE_FAULT", "BAD_QUALIFIER", "BAD_SHAPE"]
I["LOAD.IDX"]["faults"] = ["IDX_RANGE", "IDX_SHORT", "PAGE_FAULT", "BAD_QUALIFIER"]
log("SCR-3", "LOAD.IDX.faults", "BAD_SHAPE removed")
c = I["VCVT"]["constraints"][1]
assert c["id"] == "row0-taller-destination" and c["fault"] == "BAD_SHAPE"
c["fault"] = None
log("SCR-3", "VCVT.constraints.row0-taller-destination.fault", "BAD_SHAPE -> null")
for opname, rec in I.items():                                   # RVF-3b: name the fault table
    for c in rec["constraints"]:
        if c["kind"] in ("qualifier-destination", "qualifier-store", "edge-legal") and "§10" not in c["basis"]:
            c["basis"] = c["basis"] + ["§10"]
            log("SCR-3", f"{opname}.constraints.{c['id']}.basis", "+ §10")

# ------------------------------------------------------------------ SCR-4 (RVF-4): LOAD.IDX scales
s = I["LOAD.IDX"]["dram"]["scales"]
assert s["default"] == "in-row" and s["basis"] == ["§6.1", "Appendix A"]
s["default"] = "per-qualifier"
s["basis"] = ["§4", "§6.1", "Appendix A"]
log("SCR-4", "LOAD.IDX.dram.scales", "default in-row -> per-qualifier; basis §4, §6.1, Appendix A; M-6 cases kept")

# ------------------------------------------------------------------ SCR-5 (RVF-5): row0 = col0 = 0 is not a specified case
for opname, oname, member in [("LOAD.2D", "dst", "extent"), ("STORE.2D", "src", "extent")]:
    o = op_(oname, opname)
    assert o[member]["status"] == "established"
    o[member] = {"status": "unresolved", "open": ["G-4"]}
    log("SCR-5", f"{opname}.{oname}.{member}", "established (row0 = col0 = 0) -> unresolved G-4")
o = op_("dst", "LOAD.2D")
assert o["state"]["valid_region"]["status"] == "established"
o["state"]["valid_region"] = {"status": "unresolved", "open": ["G-4"]}
log("SCR-5", "LOAD.2D.dst.state.valid_region", "established (row0 = col0 = 0) -> unresolved G-4")
for opname in ("LOAD.2D", "STORE.2D"):
    b = I[opname]["dram"]["bytes"]
    assert b["status"] == "established"
    I[opname]["dram"]["bytes"] = {"status": "unresolved", "open": ["G-4"]}
    log("SCR-5", f"{opname}.dram.bytes", "established (row0 = col0 = 0) -> unresolved G-4")

# ------------------------------------------------------------------ SCR-6 (RVF-6): MMA row0 cases
for opname, item in (("MMA", "XP-1"), ("MMA.MASKED", "OQ-5")):
    acc = op_("acc", opname)
    for member, sub in (("extent", acc["extent"]), ("valid_region", acc["state"]["valid_region"])):
        cs = sub["cases"]
        assert len(cs) == 1 and cs[0]["when"] == [{"field": "row0", "ne": 0}] and cs[0]["status"] == "established"
        sub["cases"] = [{"when": [{"field": "row0", "ne": 0}], "status": "unresolved", "open": [item]}]
        log("SCR-6", f"{opname}.acc.{member}.cases[0]", f"established -> unresolved {item}")
    declare(opname, item)
I["MMA"]["constraints"].append({
    "id": "row0-addendum", "kind": "described", "checkable": False,
    "statement": "MMA acc, a, b, accumulate, row0: acc ∈ STATE or ACC with row0 ∈ {0, T_M, …}; writes a T_M-row product "
                 "into rows [row0, row0+T_M) of a taller destination; the tile's valid rows grow to cover the union.",
    "fault": None, "status": "established", "basis": ["§5.4"]})
log("SCR-6", "MMA.constraints.row0-addendum", "new described constraint (the addendum, verbatim)")

# ------------------------------------------------------------------ SCR-7 (RVF-7): SETBASE
r = I["SETBASE"]
assert r["completeness"] == "complete" and r["constraints"] == []
r["constraints"].append({"id": "immediate-width", "kind": "described", "checkable": False,
                         "statement": "Immediate: imm64 (§5.7) against s32 imm (§12) with 32-bit registers (§5, §7)",
                         "fault": None, "status": "contradictory", "open": ["OQ-1"]})
r["completeness"] = "contradictory"
r["open"] = ["OQ-1"]
r["basis"] = ["§5.7", "§7", "§12"]
log("SCR-7", "SETBASE", "complete -> contradictory (OQ-1)")

# ------------------------------------------------------------------ SCR-15 (RVF-15) before SCR-27: P-ready of ACC-capable reads
for opname, rec in I.items():
    for o in rec["operands"]:
        sps = domain_sps(o)
        if sps and "ACC" in sps and o["state"]["p_ready"] == {"status": "not-applicable"}:
            o["state"]["p_ready"] = {"status": "unresolved", "open": ["TS-1"], "applies_when": [{"operand_in": ["ACC"]}]}
            declare(opname, "TS-1")
            log("SCR-15", f"{opname}.{o['name']}.state.p_ready", "not-applicable -> unresolved TS-1 (ACC)")
# SCR-16 (RVF-16)
for opname, oname, item in (("VEXP2.SUM", "dst", "OD-3"), ("RECV.ANY", "dst", "OD-4")):
    o = op_(oname, opname)
    assert o["state"]["p_ready"] == {"status": "not-applicable"} and o["domain"]["status"] == "unresolved"
    o["state"]["p_ready"] = {"status": "unresolved", "open": [item]}
    log("SCR-16", f"{opname}.{oname}.state.p_ready", f"not-applicable -> unresolved {item}")

# ------------------------------------------------------------------ SCR-8 (RVF-8): tile-kind requirement open
for opname, rec in I.items():
    for o in rec["operands"]:
        sps = domain_sps(o)
        if not sps or "VEC" not in sps:
            continue
        if any(q["attribute"] in ("kind-row", "kind-2d") for q in o["requires"]):
            continue
        req = {"attribute": "kind-2d", "fault": None, "status": "unresolved", "open": ["TS-4"]}
        if sps != {"VEC"}:
            req = {"attribute": "kind-2d", "when": [{"operand": o["name"], "in": ["VEC"]}], "fault": None,
                   "status": "unresolved", "open": ["TS-4"]}
        o["requires"].append(req)
        declare(opname, "TS-4")
        log("SCR-8", f"{opname}.{o['name']}.requires", "+ kind requirement unresolved TS-4")

# ------------------------------------------------------------------ SCR-34 (RVF-34): read extents
for opname, rec in I.items():
    for o in rec["operands"]:
        if (opname, o["name"]) == ("VROWMAX", "src"):
            continue                                            # "over valid cols" (§5.3)
        e = o["extent"]
        if o["effect"].get("default") == "read" and e["status"] == "established" and e.get("default") == "operand-valid":
            o["extent"] = {"status": "unresolved", "open": ["OQ-4"]}
            declare(opname, "OQ-4")
            log("SCR-34", f"{opname}.{o['name']}.extent", "established operand-valid -> unresolved OQ-4")

# ------------------------------------------------------------------ SCR-17 (RVF-17): VMASK acc
o = op_("acc", "VMASK")
assert o["effect"]["default"] == "read-write"
o["effect"]["default"] = "write"
log("SCR-17", "VMASK.acc.effect.default", "read-write -> write (§5.3: write −inf per mask)")

# ------------------------------------------------------------------ SCR-22 (RVF-22), SCR-35 (RVF-35): LOOP
c = I["LOOP"]["constraints"][0]
assert c["id"] == "loop-depth"
c["statement"] = "Nesting depth at least 2"
log("SCR-22", "LOOP.constraints.loop-depth.statement", "§5.7 wording only")
I["LOOP"]["constraints"] += [
    {"id": "step-zero", "kind": "described", "checkable": False, "when": [{"field": "step", "eq": 0}],
     "statement": "Register form with step = 0", "fault": None, "status": "unresolved", "open": ["OQ-3"]},
    {"id": "static-count-zero", "kind": "described", "checkable": False, "when": [{"field": "n", "eq": 0}],
     "statement": "Static form with n = 0", "fault": None, "status": "unresolved", "open": ["OQ-3"]}]
I["LOOP"]["completeness"] = "partial"
I["LOOP"]["open"] = ["OQ-3"]
log("SCR-35", "LOOP", "complete -> partial (OQ-3)")

# ------------------------------------------------------------------ SCR-23 (RVF-23): VCVT same tile
c = I["VCVT"]["constraints"][0]
assert c["id"] == "inplace-same-tile" and c["status"] == "established"
del c["basis"]
c["status"] = "unresolved"
c["open"] = ["OQ-2"]
declare("VCVT", "OQ-2")
log("SCR-23", "VCVT.constraints.inplace-same-tile", "established -> unresolved OQ-2")

# ------------------------------------------------------------------ SCR-24 (RVF-24), SCR-25 (RVF-25): DRAM none
assert I["VFILL"]["dram"] == {"class": "none", "status": "established", "basis": ["§1", "§5"]}
I["VFILL"]["dram"] = {"class": "none", "status": "unresolved", "open": ["AT-7"]}
log("SCR-24", "VFILL.dram", "established -> unresolved AT-7")
for opname, rec in I.items():
    if rec["dram"].get("basis") == ["§1", "§5"]:
        rec["dram"]["basis"] = ["§8.6.4"]
        log("SCR-25", f"{opname}.dram.basis", "§1, §5 -> §8.6.4")

# ------------------------------------------------------------------ SCR-27 (RVF-27): VTOPK src
o = op_("src", "VTOPK")
assert o["domain"]["status"] == "established"
o["domain"] = {"status": "contradictory", "open": ["M-7"]}
I["VTOPK"]["completeness"] = "contradictory"
log("SCR-27", "VTOPK.src.domain", "established ACC -> contradictory M-7; record contradictory")

# ------------------------------------------------------------------ SCR-20 (RVF-20): device atom basis
for opname in ("MMA", "MMA.T", "MMA.MASKED"):
    c = [x for x in I[opname]["constraints"] if x["id"] == "k-max-fixed48"][0]
    assert c["basis"] == ["E6"]
    c["basis"] = ["E5", "E6"]
    log("SCR-20", f"{opname}.constraints.k-max-fixed48.basis", "+ E5 (defines acc_mode)")

# ------------------------------------------------------------------ SCR-28 (RVF-28): numerics referenced by clause
NUM = {
    "SFU": ({"basis": ["§5.3", "§9"], "note": "SFU accuracy, and the VEXP2 rules for large negative inputs and −inf, are given by §5.3 and §9 and are not represented as data."}),
    "VEXP2.SUM": ({"basis": ["§5.3", "§9", "E1"], "note": "SFU accuracy is given by §5.3 and §9, and the summation order of the row sum by E1; neither is represented as data."}),
    "VROWSUM": ({"basis": ["E1"], "note": "The summation order is given by E1 and is not represented as data."}),
    "LOAD": ({"basis": ["§4", "§9"], "note": "Conversion on load (dequantization) is given by §4 and §9 and is not represented as data."}),
    "STORE": ({"basis": ["§4"], "note": "Conversion on store, quantization included, is given by §4 and is not represented as data."}),
    "VCVT": ({"basis": ["§5.3", "§6.3"], "note": "The BF16 conversion is given by §5.3 and §6.3 and is not represented as data."}),
}
for opname, key in [("VEXP2", "SFU"), ("VRCP", "SFU"), ("VLOG2", "SFU"), ("VSIGMOID", "SFU"), ("VEXP2.SUM", "VEXP2.SUM"),
                    ("VROWSUM", "VROWSUM"), ("LOAD.2D", "LOAD"), ("LOAD.3D", "LOAD"), ("LOAD.IDX", "LOAD"),
                    ("STORE.2D", "STORE"), ("STORE.IDX", "STORE"), ("VCVT", "VCVT")]:
    assert "numerics" not in I[opname]
    I[opname]["numerics"] = dict(NUM[key])
    log("SCR-28", f"{opname}.numerics", f"clause reference {NUM[key]['basis']}")
assert "element_semantics" not in I["VROWMAX"]
I["VROWMAX"]["element_semantics"] = {"status": "established", "basis": ["E6"],
                                     "statement": "Uses the +0 > −0 tie rule: a tie between +0 and −0 gives +0."}
I["VROWMAX"]["basis"] = ["§5.3", "E6"]
log("SCR-28", "VROWMAX.element_semantics", "E6 tie rule (an E9 omission)")

# ------------------------------------------------------------------ write
with open(PATH, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(src, indent=1, ensure_ascii=False) + "\n")
with open(sys.argv[1] if len(sys.argv) > 1 else "/dev/stdout", "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
