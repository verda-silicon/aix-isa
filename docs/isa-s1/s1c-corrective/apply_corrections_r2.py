"""S1-c corrective revision, candidate revision 2: data and schema edits answering the correction review (CRV-n).

Applied on top of candidate revision 1 (`deacba0`), whose edits are apply_corrections.py and
apply_schema_changes.py. A data transformation only; it imports nothing from aix_isa. Every edit asserts the value
it replaces. Serialization: isa_semantics.json indent 1, UTF-8; metadata.schema.json indent 1, ASCII escapes (as
revision 1 wrote it; the 0.1.0 file had a literal UTF-8 section sign, CRV-15).
"""
import json
import sys

SEM, SCH = "python/aix_isa/data/isa_semantics.json", "python/aix_isa/data/metadata.schema.json"
with open(SEM, encoding="utf-8") as fh:
    src = json.load(fh)
with open(SCH, encoding="utf-8") as fh:
    sch = json.load(fh)
I, OI, D = src["instructions"], src["open_items"], sch["$defs"]
LOG = []


def log(crv, path, what):
    LOG.append(f"{crv}\t{path}\t{what}")


def declare(opname, item):
    if item not in I[opname]["open"]:
        I[opname]["open"].append(item)


# CRV-2: valid_region of read-only operands fails closed; the status not-applicable is defined
assert "OQ-6" not in OI
OI["OQ-6"] = {"kind": "unresolved", "title": "Valid region of an operand that an instruction only reads",
              "clauses": ["§2.1"],
              "note": "§2.1 states that elements outside the valid region are undefined after the instruction; no clause "
                      "states that a read leaves the operand's valid region unchanged. Raised by the correction review (CRV-2)."}
log("CRV-2", "open_items.OQ-6", "new")
n = 0
for opname, rec in I.items():
    for o in rec["operands"]:
        if o["state"]["valid_region"] == {"status": "not-applicable"}:
            assert o["effect"]["status"] == "established" and o["effect"]["default"] == "read", (opname, o["name"])
            items = ["OQ-6"]
            if o["effect"].get("cases"):                    # VCVT src: written too, in place (TS-2 for the written tile)
                assert (opname, o["name"]) == ("VCVT", "src")
                items = ["OQ-6", "TS-2"]
            o["state"]["valid_region"] = {"status": "unresolved", "open": items}
            for it in items:
                declare(opname, it)
            n += 1
            log("CRV-2", f"{opname}.{o['name']}.state.valid_region", "not-applicable -> unresolved OQ-6")
assert n == 30, n
D["status"]["description"] = (
    "established: stated by the clauses in basis, and the only status a consumer may rely on. unresolved: the "
    "specification leaves it open (see the open item); asserts nothing. contradictory: clauses conflict (see the open "
    "item); asserts nothing. not-applicable: the attribute does not exist for the operand (for example P-ready of an "
    "operand that cannot be in ACC); asserts nothing else.")
log("CRV-2", "schema $defs.status.description", "statuses defined, not-applicable included")
assert src["description"].count("(1) only an established fact") == 1
src["description"] = src["description"].replace(
    "unresolved and contradictory facts cite an open item and assert nothing, whatever values they hold;",
    "unresolved and contradictory facts cite an open item and assert nothing, whatever values they hold; not-applicable "
    "means that the attribute does not exist for the operand and asserts nothing else;")
log("CRV-2", "description", "consumer rule (1) defines not-applicable")

# CRV-3: TS-2 note
assert "VCVT in place (§6.3)" in OI["TS-2"]["note"]
OI["TS-2"]["note"] = ("Defined by this metadata (S1-c); no E9 record defines it. §2.1 makes elements outside the valid "
                      "region undefined. The valid region an instruction leaves is stated for VNEG (E9). For MMA with "
                      "row0 the §5.4 addendum is recorded as a described constraint (XP-1); for LOAD.2D and LOAD.3D it "
                      "depends on the open meaning of row0 / col0 (G-4).")
log("CRV-3", "open_items.TS-2.note", "VCVT claim removed")

# CRV-4: TS-1 covers reads (title kept: TS-1 is defined by the E9 decision record)
OI["TS-1"]["note"] += (" The metadata also uses TS-1 for operands that an instruction only reads: no clause states that a "
                       "read leaves P-ready unchanged.")
log("CRV-4", "open_items.TS-1.note", "reads covered")

# CRV-5: numerics notes
for opname in ("STORE.2D", "STORE.IDX"):
    assert I[opname]["numerics"]["note"].startswith("Conversion on store, quantization included")
    I[opname]["numerics"]["note"] = ("The store qualifiers and the f4.r16 quantization on store are given by §4; nothing "
                                     "more is represented as data.")
    log("CRV-5", f"{opname}.numerics.note", "reworded to what §4 states")
for opname in ("VRCP", "VLOG2", "VSIGMOID"):
    I[opname]["numerics"]["note"] = "SFU accuracy is given by §5.3 and §9 and is not represented as data."
    log("CRV-5", f"{opname}.numerics.note", "VEXP2 mention removed")

# CRV-6: index-rows definition (schema)
ev = D["extent_value"]
assert "index-rows: the rows selected by the index operand (§6.1)" in ev["description"]
ev["description"] = ev["description"].replace(
    "index-rows: the rows selected by the index operand (§6.1)",
    "index-rows: rows 0 .. nrows-1 of the destination, columns [0, cols_valid), as §6.1 writes them (a skipped row is "
    "zero-filled; rows nrows .. T_M-1 are undefined)")
log("CRV-6", "schema $defs.extent_value.description", "index-rows defined for the destination")

# CRV-7: VCVT row0 case fails closed (taller STATE / ACC destination is not expressible)
assert "XP-2" not in OI
OI["XP-2"] = {"kind": "unresolved",
              "title": "Not expressible: VCVT row0 into a taller STATE / ACC tile (a destination shape relative to T_M)",
              "clauses": ["§5.3"],
              "note": "The atoms cannot compare a destination tile shape with T_M. The rule is recorded as the described "
                      "constraint row0-taller-destination; the row0 extent case fails closed. Raised by the correction "
                      "review (CRV-7). For S1-D11."}
c = I["VCVT"]["operands"][0]["extent"]["cases"]
assert c == [{"when": [{"field": "row0", "ne": 0}], "default": "rows-at-row0", "status": "established", "basis": ["§5.3"]}]
I["VCVT"]["operands"][0]["extent"]["cases"] = [{"when": [{"field": "row0", "ne": 0}], "status": "unresolved", "open": ["XP-2"]}]
declare("VCVT", "XP-2")
log("CRV-7", "VCVT.dst.extent.cases[0]", "established rows-at-row0 -> unresolved XP-2")

# CRV-8: LOOP OQ-3 predicates name the form
for cid, form in (("step-zero", True), ("static-count-zero", False)):
    c = next(x for x in I["LOOP"]["constraints"] if x["id"] == cid)
    assert len(c["when"]) == 1
    c["when"] = [{"field": "r", "present": form}] + c["when"]
    log("CRV-8", f"LOOP.constraints.{cid}.when", f"+ r present {form}")

# CRV-14: §3 added to the dram none basis
for opname, rec in I.items():
    if rec["dram"].get("basis") == ["§8.6.4"]:
        rec["dram"]["basis"] = ["§3", "§8.6.4"]
        log("CRV-14", f"{opname}.dram.basis", "+ §3")

# CRV-12: limits stated where consumers and readers see them
D["instruction"]["properties"]["element_semantics"] = {
    "$ref": "#/$defs/fact",
    "description": ("Only an exact, clause-backed element-selection or copy rule, stated as the clause states it. Never "
                    "an approximation, an accuracy figure or a numerical profile; those are referenced through numerics.")}
D["instruction"]["properties"]["numerics"]["description"] = "A clause reference with a note; no value, metric or tolerance."
src["description"] = src["description"].replace(
    "Modelling convention (not an ISA statement):",
    "element_semantics holds only exact, clause-backed selection or copy rules; numerics holds clause references and "
    "never values. Modelling convention (not an ISA statement):")
log("CRV-12", "schema element_semantics / numerics descriptions; description", "MQ-1 limit stated")
OI["TS-4"]["note"] += (" For a vec operand described in §5.3 as 'per-row', §2.2 says that a 2-D VEC tile holds per-row "
                       "vectors; it does not say that only a 2-D tile may, so the requirement is kept open (fail closed).")
log("CRV-12", "open_items.TS-4.note", "premise qualified")

# CRV-18: cite §5.7 for the static tile reference
a = D["atom"]["description"]
assert "which no loop increment changes" in a
D["atom"]["description"] = a.replace("which no loop increment changes",
                                     "which no loop increment changes (§5.7 lists the tile slot, not the scratchpad, as "
                                     "a loop-variant field)")
log("CRV-18", "schema $defs.atom.description", "§5.7 cited")

with open(SEM, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(src, indent=1, ensure_ascii=False) + "\n")
with open(SCH, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(sch, indent=1, ensure_ascii=True) + "\n")
with open(sys.argv[1] if len(sys.argv) > 1 else "/dev/stdout", "w", encoding="utf-8") as fh:
    fh.write("\n".join(LOG) + "\n")
