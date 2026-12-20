"""S1-c corrective revision: the exact edits to python/aix_isa/data/metadata.schema.json (schema 0.1.0 -> 0.2.0).

A data transformation only; it imports nothing from aix_isa. Serialization: indent 1, ASCII escapes, one trailing
newline. The 0.1.0 file had a literal UTF-8 section sign; the 0.2.0 file escapes it (semantically identical; CRV-15).
Each edit names its correction (SCR-n).
"""
import json

PATH = "python/aix_isa/data/metadata.schema.json"
with open(PATH, encoding="utf-8") as fh:
    s = json.load(fh)
D = s["$defs"]

assert s["x-schema-version"] == "0.1.0"
s["x-schema-version"] = "0.2.0"                                                          # SCR-10: breaking (0.x minor)
s["description"] += (" Schema 0.2.0 (S1-c corrective revision): every case carries a status; the effect, extent, "
                     "valid-region, P-ready and DRAM vocabularies are closed; derived.access_summary is labelled.")

# SCR-1: a case always states its status; first-match evaluation is stated
assert D["case"]["required"] == ["when"]
D["case"]["required"] = ["when", "status"]
D["case"]["description"] = ("A conditional alternative of a fact. Cases are evaluated in order and the first whose "
                            "'when' holds applies; the fact's own default applies when none holds. Every case states "
                            "its status; a case is never assumed established.")

# SCR-18, SCR-19, SCR-20: atom domains and evaluation point
D["atom"]["description"] = (
    "A bounded predicate atom. 'field' names an encoded field of the instruction (§12), or 'region.dtype', the dtype "
    "code of the instruction's region descriptor (§12 descriptor table); the latter is a descriptor-table value, not an "
    "instruction field. A field atom is evaluated on the value the instruction executes with: for a loop-variant field "
    "(§5.7, §12 extension words) that is the effective value at dispatch, which a static reader may be unable to "
    "determine; such a reader treats every alternative as possible. 'operand ... in' and 'operand_in' test the "
    "scratchpad code of a tile reference, which no loop increment changes. 'device' names a device-configuration "
    "property that a cited clause defines: 'acc_mode' is the accumulation format of §9 and E5. No atom refers to a "
    "valid region or to a quantity derived from one.")

# SCR-10: closed vocabularies
D["effect_value"] = {"description": "Data effect of an operand on tile elements: read, write, or both.",
                     "enum": ["read", "write", "read-write"]}
D["extent_value"] = {"description": (
    "Elements accessed. operand-valid: the operand's valid region; valid-fields: the region given by the "
    "instruction's rows_valid / cols_valid fields; source-valid: the valid region of the source operand; "
    "rows-at-row0: rows starting at row0 of a taller destination; index-rows: the rows selected by the index "
    "operand (§6.1); index-entries: the entries of the index operand that the instruction reads (§6.1)."),
    "enum": ["operand-valid", "valid-fields", "source-valid", "rows-at-row0", "index-rows", "index-entries"]}
D["p_ready_value"] = {"description": "Effect on the P-ready attribute (§6.3): set, clear, or not-applicable (the operand "
                                     "has no P-ready attribute in that case).",
                      "enum": ["set", "clear", "not-applicable"]}
D["region_rule"] = {"type": "object", "required": ["rule"], "additionalProperties": False, "properties": {
    "rule": {"enum": ["replace", "preserve", "union-rows"]}, "from": {"enum": ["fields"]}, "at": {"enum": ["row0"]}}}
D["dram_bytes_value"] = {"description": "DRAM bytes accessed: valid-fields (the block the rows_valid / cols_valid "
                                        "fields bound) or index-rows (the rows the indices select).",
                         "enum": ["valid-fields", "index-rows"]}
D["dram_scales_value"] = {"description": "Where scale bytes come from: per-qualifier (as §4 and Appendix A define for the "
                                         "qualifier) or in-row (inside the gathered row, §6.1).",
                          "enum": ["per-qualifier", "in-row"]}


def member_defs(name, value_ref, extra=None):
    case = {"type": "object", "required": ["when", "status"], "additionalProperties": False, "properties": {
        "when": {"$ref": "#/$defs/when"}, "status": {"$ref": "#/$defs/status"}, "basis": {"$ref": "#/$defs/basis"},
        "open": {"$ref": "#/$defs/openref"}}}
    fact = {"type": "object", "required": ["status"], "additionalProperties": False, "properties": {
        "status": {"$ref": "#/$defs/status"}, "basis": {"$ref": "#/$defs/basis"}, "open": {"$ref": "#/$defs/openref"},
        "cases": {"type": "array", "items": {"$ref": f"#/$defs/{name}_case"}}, "note": {"type": "string"}}}
    key = "effect" if name == "effect" else "default"
    case["properties"][key] = {"$ref": value_ref}
    fact["properties"]["default"] = {"$ref": value_ref}
    for k, v in (extra or {}).items():
        fact["properties"][k] = v
    D[f"{name}_case"], D[f"{name}_fact"] = case, fact


member_defs("effect", "#/$defs/effect_value")
member_defs("extent", "#/$defs/extent_value")
member_defs("valid_region", "#/$defs/region_rule")
member_defs("p_ready", "#/$defs/p_ready_value", {"applies_when": {"$ref": "#/$defs/when"}})
member_defs("dram_bytes", "#/$defs/dram_bytes_value")
member_defs("dram_scales", "#/$defs/dram_scales_value")

P = D["operand"]["properties"]
assert P["effect"] == {"$ref": "#/$defs/fact"} and P["extent"] == {"$ref": "#/$defs/fact"}
P["effect"] = {"$ref": "#/$defs/effect_fact"}
P["extent"] = {"$ref": "#/$defs/extent_fact"}
St = P["state"]["properties"]
St["valid_region"] = {"$ref": "#/$defs/valid_region_fact"}
St["p_ready"] = {"$ref": "#/$defs/p_ready_fact"}
Dp = D["dram"]["properties"]
assert Dp["bytes"] == {"$ref": "#/$defs/fact"} and Dp["scales"] == {"$ref": "#/$defs/fact"}
Dp["bytes"] = {"$ref": "#/$defs/dram_bytes_fact"}
Dp["scales"] = {"$ref": "#/$defs/dram_scales_fact"}

# SCR-35: completeness defined
D["instruction"]["properties"]["completeness"]["description"] = (
    "complete: no unresolved or contradictory fact among those recorded; not a claim that the instruction is fully "
    "specified. partial: at least one unresolved fact, none contradictory. contradictory: at least one contradictory "
    "fact. encoded-undocumented: encoded, with semantics the specification does not give. In every class, an absent "
    "fact, constraint, requirement or fault is not permission.")
# SCR-3: meaning of a null fault
for k in ("constraint", "requirement"):
    D[k]["properties"]["fault"]["description"] = ("The fault code the cited clause attributes to a violation; null when "
                                                  "no clause attributes one. Null does not assert that no fault is raised.")

# SCR-9: derived.access_summary labelled as what it is
D["access_summary"]["description"] = (
    "Derived, not a source fact. Per queue, the union over every established alternative (a fact's default and its "
    "established cases) of the scratchpads in established operand domains, split by the established data effect "
    "(read, write). It is a may-summary of data effects over domains, compared with the E9 permission tables of §1 "
    "and §2.2. It is not an ordering classification: the token obligations and checks of §8.2 and §8.4 apply to "
    "operand references (E4), and this summary does not represent them. It does not state what any single instruction "
    "instance accesses.")
s["properties"]["derived"]["description"] = "Views derived from the sources; see $defs.access_summary."

with open(PATH, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(s, indent=1, ensure_ascii=True) + "\n")
print("schema edited")
