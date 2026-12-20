"""E17 candidate revision 2 (G-4 step 1: zero-offset LOAD.2D / STORE.2D addressing, a defined subset), on main 38c25e5.
Owner-authorized preparation (G4-O1). Run once from the repository root with `python3 -I`. Fails closed on any input
hash or replaced-text count. Imports nothing from aix_isa and runs no test.

ES17-1  spec: new §6.7 (subset; element address; accessed bytes; not stated; conformance claims).
ES17-2  spec: §5.1 and §5.2 notes point to §6.7 for the subset only (LOAD.3D excluded).
ES17-3  spec: §8.6.4 sentence: E17 states the accessed bytes of the subset; nothing else changes.
ES17-4  spec: revision line v0.1.0-E17; §16 numbering and E17 row.
EM17-1  metadata: revision; XP-6 (CP-3 representation limit); G-4 note narrowed; LOAD.2D / STORE.2D described
        constraint zero-offset-addressing (established, E17); the row0 = col0 = 0 case of dram.bytes and of the tile
        operand's extent fails closed (open XP-6, G-4); XP-6 declared in both records' open lists.
ET17-1  tests: revision pins; SCR-5 re-pinned exactly (LOAD.3D unchanged; LOAD.2D/STORE.2D keep G-4 at fact level and
        gain exactly the fail-closed case); "New errata start at E18."; two new tests (spec text; metadata).
A data-only replica of every changed or new semantics assertion runs before anything is written (R2b-5 practice).

Revision 2 (answers the non-author review of revision 1, 441b425, gate no; nothing had been executed): ER17-1
(blocking) qualifier and operand pairs limited to those needing no conversion or with the f8.t dequantization stated;
ER17-4 STORE.2D requires stride[0] >= cols_valid*e for every rows_valid; ER17-5 XP-6 wording; ER17-6 per-instruction
exclusion lists; ER17-7 SCR-5 key-set pin. Revision 1 stays in git history (441b425).
"""
import hashlib
import json

BASE = {
    "spec/aix-isa-v0.1.md": "43f139fdb079c9c7fc4e2f3ebd03e17192f58dbc88c6b0bac80335f5945ce445",
    "python/aix_isa/data/isa_semantics.json": "4df9c01fba1e3fa62ec769d5a19ffd0a939f0c8bb77f8b24dba59a1b39255f7c",
    "tests/test_s1c_semantics.py": "7491b0b285fa3121b858f3681917b2cbe3fd590948e98022306a61bfa8accb8b",
    "tests/test_s1c_spec_consistency.py": "5f66845a640f6a4d3efb67950da106d0ad2c4780e876fe599cc1c57c6854721d",
    "generated/draft/aix_isa_metadata.json": "b54553b761a424115e06d3b9c8ecdfc41e4c871bcd8a6e859c1505adc6a7698f",
}


def raw(p):
    b = open(p, "rb").read()
    assert hashlib.sha256(b).hexdigest() == BASE[p], p
    return b


def git_blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def rep(text, old, new, what):
    assert text.count(old) == 1, (what, text.count(old))
    return text.replace(old, new)


# ------------------------------------------------------------------ specification
sp = "spec/aix-isa-v0.1.md"
s = raw(sp).decode("utf-8")

S67 = """### 6.7 `LOAD.2D` and `STORE.2D` with zero offsets (erratum E17)

This section states the element addresses and the accessed DRAM bytes of a defined subset of `LOAD.2D` and `STORE.2D`. It is a defined subset, not a partition: an instance outside the subset is not made legal, not made illegal and not given addressing by this section, and for it `row0` and `col0` keep the status that §5.1 and §5.2 give them (open item G-4).

1. **Subset.** An instance of `LOAD.2D` or `STORE.2D` is in the subset when all of the following hold for the values it executes with, loop-variant fields and a loop-variant `base` included (§5.7, §12):
   - `row0 = 0` and `col0 = 0`;
   - its qualifier and tile operand form one of the following pairs, for which the DRAM format is the element type of the tile (no conversion) or §4 and §9 state the dequantization (`f8.t`): for `LOAD.2D`, `bf16` into INP or WGT, `f32` into VEC or STATE, `i32` into VEC, and `f8.t` into INP or WGT; for `STORE.2D`, `f32` from ACC or from a 2-D VEC tile of FP32 elements, and `i32` from a 2-D VEC tile of INT32 elements. A VEC operand is a 2-D VEC tile (§2.2). The element size e is the size of one element in the DRAM layout of §4: 2 bytes for `bf16`, 4 for `f32` and `i32`, 1 for `f8.t`;
   - `region.stride[1] = e`;
   - 1 ≤ `rows_valid` ≤ `region.shape[0]` and 1 ≤ `cols_valid` ≤ `region.shape[1]`;
   - `rows_valid` and `cols_valid` do not exceed the number of rows and of columns of the tile shape of the tile operand (§2.2);
   - for `STORE.2D`: `wide = 0` and `region.stride[0] ≥ cols_valid · e`.

   This section adds no requirement and removes none: an instance in the subset is legal only where the other provisions make it so (operand domains §5.1 and §5.2, qualifiers §4 and §10, token obligations §8).
2. **Element address.** For i < `rows_valid` and j < `cols_valid`, element (i, j) of the tile operand corresponds to the DRAM element of e bytes at

   `address(i, j) = base + i · stride[0] + j · e`

   where `base` is `region.base` as the front end presents it (§8.6.4) and `stride[0]` is `region.stride[0]`. `row0` and `col0` add no offset, and the tile is accessed from its element (0, 0). `LOAD.2D` writes element (i, j) of `dst` from that DRAM element, unconverted or, for `f8.t`, dequantized as §4 and §9 state; `STORE.2D` writes element (i, j) of `src` to that DRAM element unconverted. Beyond this, the section states no conversion or rounding and no valid-region or other tile-state effect: those remain as §2.1, §4, §6.2 and §9 state.
3. **Accessed bytes (§8.6.4).** The accessed bytes of an instance in the subset are exactly the union, over i < `rows_valid` and j < `cols_valid`, of the bytes `[address(i, j), address(i, j) + e)`. The qualifiers of the subset have no scale bytes and no format padding in DRAM (the `f8.t` scale is in the descriptor, §4), so no other byte is accessed. A `LOAD.2D` reads these bytes; its rows may overlap (`region.stride[0] < cols_valid · e`, zero included, §3), and the set is still this union. A `STORE.2D` writes these bytes; in the subset its rows do not overlap.
4. **Not stated by this section.** It states nothing for: a nonzero `row0` or `col0`; `region.stride[1] ≠ e`; a qualifier and tile-operand pair not listed in item 1, whose conversion this section does not address (among them `LOAD.2D` `f32` into INP or WGT, any `STORE.2D` `bf16`, and a `STORE.2D` whose source element type differs from its qualifier: `i32` from FP32 elements, `f32` from INT32 elements); the qualifiers `f8.b32`, `f4.b32` and `f4.r16`, with any `col0` (a block-scaled form with a nonzero `col0` stays unspecified); `rows_valid > region.shape[0]` or `cols_valid > region.shape[1]` (an access beyond `region.shape` stays unspecified, §8.6.4); `rows_valid = 0` or `cols_valid = 0`; `STORE.2D` with `wide = 1` or with `region.stride[0] < cols_valid · e` (zero included); a VEC row tile; any requirement on the alignment of `base` or `region.stride[0]` (none is stated or removed here); `LOAD.3D`; `LOAD.IDX` and `STORE.IDX`. For these forms it adds no fault, grants no permission and supplies no footprint: in particular, no superset of their accessed bytes follows from `region.shape` or from this section.
5. **Claims.** A consumer may rely on items 2 and 3 only for an instance it has shown to be in the subset. For an instance outside it, a consumer must not claim ISA-defined addressing, a sound footprint or ISA conformance without a separate authorization.

"""
s = rep(s, "- Row tiles in these roles, and other source valid regions, are not specified in v0.1 (TS-2, TS-4).\n\n---\n",
        "- Row tiles in these roles, and other source valid regions, are not specified in v0.1 (TS-2, TS-4).\n\n" + S67
        + "---\n", "§6.7")
s = rep(s, "`LOAD.2D` and `LOAD.3D` also carry encoded `row0` and `col0` fields (§12). Their addressing meaning is not "
           "specified in v0.1 (open item G-4; §8.6.4); E9 records only that they exist.",
        "`LOAD.2D` and `LOAD.3D` also carry encoded `row0` and `col0` fields (§12). Their addressing meaning is not "
        "specified in v0.1 (open item G-4; §8.6.4); E9 records only that they exist. Erratum E17 states the addressing "
        "of a defined zero-offset subset of `LOAD.2D` (§6.7); it states nothing for `LOAD.3D`.", "§5.1 note")
s = rep(s, "`STORE.2D` also carries encoded `row0` and `col0` fields (§12), whose addressing meaning is not specified in "
           "v0.1 (open item G-4; E9).",
        "`STORE.2D` also carries encoded `row0` and `col0` fields (§12), whose addressing meaning is not specified in "
        "v0.1 (open item G-4; E9), except for the defined zero-offset subset of §6.7 (erratum E17).", "§5.2 note")
OLD864 = ("For those forms this section governs whatever bytes the instruction accesses and does not define which bytes "
          "those are.")
s = rep(s, OLD864, OLD864 + " Erratum E17 defines the accessed bytes of a zero-offset subset of `LOAD.2D` and "
        "`STORE.2D` (§6.7); for every other form of these instructions, and for `LOAD.3D`, this paragraph is unchanged.",
        "§8.6.4")
REV16 = ("E16 changes no instruction, opcode, field, token edge, fault code or binary encoding.\n")
s = rep(s, REV16, REV16 + "\nSpecification revision: **v0.1.0-E17** (2026-12-20): erratum E17 (the addressing of a "
        "defined zero-offset subset of `LOAD.2D` and `STORE.2D`; G-4 step 1) applied on top of v0.1.0-E16 (new §6.7; "
        "references in §5.1, §5.2 and §8.6.4). Revision v0.1.0-E16 is the specification at commit `46b8cee` and keeps "
        "its meaning. E17 changes no instruction, opcode, field, token edge, fault code or binary encoding.\n", "revision")
s = rep(s, "E16 defines v0.1.0-E16. New errata start at E17.",
        "E16 defines v0.1.0-E16, E17 defines v0.1.0-E17. New errata start at E18.", "numbering")
ROW17 = ("| E17 | 2026-12-20 | clarification of a defined addressing subset (new §6.7; references in §5.1, §5.2 and "
         "§8.6.4). No instruction, opcode, field, edge, fault code or encoding change | G-4 step 1. For `LOAD.2D` and "
         "`STORE.2D` with `row0 = col0 = 0`, a qualifier and operand pair that needs no conversion or whose dequantization §4 states "
         "(`LOAD.2D`: `bf16` into INP/WGT, `f32` into VEC/STATE, `i32` into VEC, `f8.t` into INP/WGT; `STORE.2D`: `f32` "
         "from FP32 elements, `i32` from INT32 elements of a 2-D VEC tile), `region.stride[1]` equal to the element size e, extents with 1 ≤ `rows_valid` ≤ "
         "`shape[0]` and 1 ≤ `cols_valid` ≤ `shape[1]` within the tile shape, and, for `STORE.2D`, `wide = 0` and "
         "`stride[0] ≥ cols_valid·e`: element (i, j) of the tile is the DRAM element at `base + i·stride[0] + j·e`, and the "
         "accessed bytes (§8.6.4) are exactly those elements' bytes. This is a defined subset, not a partition: no other "
         "form is made legal or illegal, and none gains a fault or a footprint. An access beyond `region.shape` and a "
         "block-scaled form with a nonzero `col0` stay unspecified. Nonzero offsets (G-4 step 2), `stride[1]` ≠ e, "
         "`LOAD.3D`, other qualifier pairs and conversions, valid regions, `wide`, zero extents and alignment are not addressed. Decision package "
         "`docs/isa-s1/g4/G4-decision-package.md` (branch `isa-s1/implementation`); candidate record "
         "`docs/isa-s1/e17/E17-candidate.md`. |\n")
i16 = s.index("| E16 | 2026-12-20 |")
j16 = s.index("\n", i16) + 1
s = s[:j16] + ROW17 + s[j16:]
assert s.count("| E17 | ") == 1 and s.count("### 6.7 ") == 1
SPEC_OUT = s.encode("utf-8")

# ------------------------------------------------------------------ metadata
mp = "python/aix_isa/data/isa_semantics.json"
mtext = raw(mp).decode("utf-8")
d = json.loads(mtext)
assert json.dumps(d, indent=1, ensure_ascii=False) + "\n" == mtext
OI, I = d["open_items"], d["instructions"]
assert d["specification_revision"] == "v0.1.0-E16"
d["specification_revision"] = "v0.1.0-E17"
assert "XP-6" not in OI and "note" not in OI["G-4"]

CR = "docs/isa-s1/e17/consumer-applicability.md"
LIMIT = "Representation limit of schema 0.2.0, not an open question of the specification."
xp6 = {
    "kind": "unresolved",
    "title": "Not expressible: the zero-offset addressing subset of LOAD.2D and STORE.2D (E17; descriptor stride, "
             "shape and extent conditions)",
    "clauses": ["§6.7", "§8.6.4", "E17"],
    "note": "§6.7 (E17) states the element addresses and the accessed bytes of LOAD.2D and STORE.2D for a defined "
            "subset; it is recorded as the described constraint zero-offset-addressing of each. Its conditions "
            "region.stride[1] = e, rows_valid ≤ region.shape[0], cols_valid ≤ region.shape[1], the tile-shape bound "
            "and, for STORE.2D, rows that do not overlap relate descriptor values and extents, which no atom of this "
            "schema expresses: no atom reads descriptor strides or shapes or tile shapes, and none compares quantities. So the case row0 = 0 and col0 = 0 of "
            "dram.bytes and of the tile operand's extent fails closed; it also cites G-4, which still governs the "
            "zero-offset forms outside the subset. " + LIMIT + " A fact that cites this item fails closed: it asserts "
            "nothing (no bytes value and no extent) and is no permission to keep, drop or reorder any instruction or to "
            "assume any footprint. Consumer applicability: " + CR + ".",
}
items = list(OI.items())
k5 = [k for k, _ in items].index("XP-5")
items.insert(k5 + 1, ("XP-6", xp6))
d["open_items"] = OI = dict(items)
OI["G-4"]["note"] = ("Narrowed by E17 (§6.7): the addressing and accessed bytes of a defined zero-offset subset of "
                     "LOAD.2D and STORE.2D are established (described constraint zero-offset-addressing; XP-6). G-4 "
                     "stays open for every other form: nonzero row0 / col0, region.stride[1] different from the element "
                     "size, block-scaled qualifiers with a nonzero col0, accesses beyond region.shape, zero extents, "
                     "zero strides in a store, STORE.2D with wide = 1, and LOAD.3D with its third dimension.")

COMMON = ("element (i, j) of the tile operand, i < rows_valid and j < cols_valid, is the DRAM element at "
          "address(i, j) = base + i·stride[0] + j·e, and the accessed bytes (§8.6.4) are exactly the union of "
          "[address(i, j), address(i, j) + e); no scale or padding byte is accessed. This states no conversion beyond "
          "the pairs named, no valid region and no legality, and adds no fault. Outside the subset nothing is stated "
          "(G-4): nonzero row0 or col0, stride[1] ≠ e, other qualifier and operand pairs, block-scaled qualifiers, "
          "accesses beyond region.shape, zero extents, a VEC row tile, alignment")
TAIL = ". The descriptor and extent conditions are not predicates of schema 0.2.0 (XP-6)."
STMT = {
    "LOAD.2D": ("E17 (§6.7), a defined subset: where row0 = 0 and col0 = 0, the qualifier and dst are bf16 into INP "
                "or WGT, f32 into VEC or STATE, i32 into VEC, or f8.t into INP or WGT (a 2-D tile if dst is in VEC), "
                "region.stride[1] equals the element size e (bf16 2, f32 4, i32 4, f8.t 1), 1 ≤ rows_valid ≤ "
                "region.shape[0], 1 ≤ cols_valid ≤ region.shape[1], and rows_valid and cols_valid are within the tile "
                "shape of dst: " + COMMON + ", LOAD.3D, LOAD.IDX" + TAIL),
    "STORE.2D": ("E17 (§6.7), a defined subset: where row0 = 0, col0 = 0 and wide = 0, the qualifier and src are f32 "
                 "from ACC or from a 2-D VEC tile of FP32 elements, or i32 from a 2-D VEC tile of INT32 elements, "
                 "region.stride[1] equals the element size e (f32 4, i32 4), 1 ≤ rows_valid ≤ region.shape[0], 1 ≤ "
                 "cols_valid ≤ region.shape[1], rows_valid and cols_valid are within the tile shape of src, and "
                 "region.stride[0] ≥ cols_valid·e: " + COMMON + ", wide = 1, region.stride[0] < cols_valid·e (zero "
                 "included), bf16, STORE.IDX" + TAIL),
}
WHEN = {
    "LOAD.2D": [{"field": "row0", "eq": 0}, {"field": "col0", "eq": 0}],
    "STORE.2D": [{"field": "row0", "eq": 0}, {"field": "col0", "eq": 0}, {"field": "wide", "eq": False}],
}
NOTE_B = ("The case is the zero-offset subset of §6.7 (E17), carried as the described constraint zero-offset-addressing; "
          "it fails closed (XP-6) because its descriptor and extent conditions are not predicates, and G-4 governs the "
          "zero-offset forms outside the subset. This fact asserts no bytes value for any form.")
NOTE_X = ("The case is the zero-offset subset of §6.7 (E17), carried as the described constraint zero-offset-addressing; "
          "it fails closed (XP-6), and G-4 governs the zero-offset forms outside the subset. This fact asserts no extent "
          "for any form.")
for op, tname in (("LOAD.2D", "dst"), ("STORE.2D", "src")):
    r = I[op]
    assert r["dram"]["bytes"] == {"status": "unresolved", "open": ["G-4"]}
    r["dram"]["bytes"] = {"status": "unresolved", "open": ["G-4"],
                          "cases": [{"when": WHEN[op], "status": "unresolved", "open": ["XP-6", "G-4"]}],
                          "note": NOTE_B}
    (o,) = [o for o in r["operands"] if o["name"] == tname]
    assert o["extent"] == {"status": "unresolved", "open": ["G-4"]}
    o["extent"] = {"status": "unresolved", "open": ["G-4"],
                   "cases": [{"when": WHEN[op], "status": "unresolved", "open": ["XP-6", "G-4"]}], "note": NOTE_X}
    assert not [c for c in r["constraints"] if c["id"] == "zero-offset-addressing"]
    r["constraints"].append({"id": "zero-offset-addressing", "kind": "described", "statement": STMT[op],
                             "checkable": False, "fault": None, "status": "established",
                             "basis": ["§6.7", "§8.6.4", "E17"]})
    assert "XP-6" not in r["open"]
    r["open"] = r["open"][:1] + ["XP-6"] + r["open"][1:]
assert I["LOAD.3D"]["dram"]["bytes"] == {"status": "unresolved", "open": ["G-4"],
                                        "note": "the use of the third dimension is not specified (§5.1, §8.6.4)"}


# cross_check replica (the checks that the new nodes could violate)
def walk(n, path=""):
    yield path, n
    if isinstance(n, dict):
        for k, v in n.items():
            yield from walk(v, f"{path}/{k}")
    elif isinstance(n, list):
        for i, v in enumerate(n):
            yield from walk(v, f"{path}[{i}]")


for p, n in walk(d):
    if isinstance(n, dict) and n.get("status") == "established":
        assert n.get("basis"), p
    if isinstance(n, dict) and n.get("status") in ("unresolved", "contradictory"):
        assert n.get("open"), p
    if isinstance(n, dict) and isinstance(n.get("open"), list) and p.count("/") > 1:
        assert all(x in OI for x in n["open"]), p
for op, r in I.items():
    ref = {x for _, n in walk(r) if isinstance(n, dict) and isinstance(n.get("open"), list) for x in n["open"]}
    assert ref <= set(r["open"]), (op, ref - set(r["open"]))
for x in OI["XP-6"]["clauses"]:
    assert x in ("E17",) or x.replace("§", "") in s or x in s

SEM_OUT = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


def predict_export():
    ex = json.loads(raw("generated/draft/aix_isa_metadata.json").decode("utf-8"))
    ex["semantics"] = json.loads(SEM_OUT.decode("utf-8"))
    ex["specification_revision"] = d["specification_revision"]
    (src,) = [x for x in ex["sources"] if x["name"] == "isa_semantics.json"]
    src["sha256"] = hashlib.sha256(SEM_OUT).hexdigest()
    return (json.dumps(ex, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


EXPORT_PRED = predict_export()

# ------------------------------------------------------------------ tests
tp = "tests/test_s1c_semantics.py"
t = raw(tp).decode("utf-8")
t = rep(t, '    assert doc["specification_revision"] == "v0.1.0-E16"                           # E16 (E-S1D9)\n',
        '    assert doc["specification_revision"] == "v0.1.0-E17"                           # E17 (G-4 step 1)\n', "envelope")
OLD_SCR5 = '''    ins = SEM["instructions"]
    for op in ("LOAD.2D", "LOAD.3D", "STORE.2D"):
        b = ins[op]["dram"]["bytes"]
        assert b["status"] == "unresolved" and b["open"] == ["G-4"] and "default" not in b and "cases" not in b
    for op, name in (("LOAD.2D", "dst"), ("LOAD.3D", "dst"), ("STORE.2D", "src")):
        assert _operand(op, name)["extent"] == {"status": "unresolved", "open": ["G-4"]}
'''
NEW_SCR5 = '''    ins = SEM["instructions"]
    b = ins["LOAD.3D"]["dram"]["bytes"]
    assert b["status"] == "unresolved" and b["open"] == ["G-4"] and "default" not in b and "cases" not in b
    assert _operand("LOAD.3D", "dst")["extent"] == {"status": "unresolved", "open": ["G-4"]}
    # E17 (ET17-1): G-4 still governs LOAD.2D / STORE.2D at fact level; the zero-offset case fails closed (XP-6, G-4)
    for op, name, when in (("LOAD.2D", "dst", _E17_WHEN_LOAD), ("STORE.2D", "src", _E17_WHEN_STORE)):
        for fact in (ins[op]["dram"]["bytes"], _operand(op, name)["extent"]):
            assert fact["status"] == "unresolved" and fact["open"] == ["G-4"] and "default" not in fact, op
            assert fact["cases"] == [{"when": when, "status": "unresolved", "open": ["XP-6", "G-4"]}], op
            assert set(fact) == {"status", "open", "cases", "note"} and "asserts no" in fact["note"], op
'''
t = rep(t, OLD_SCR5, NEW_SCR5, "SCR-5")
t = rep(t, "\ndef test_incomplete_addressing_is_preserved():\n",
        '\n_E17_WHEN_LOAD = [{"field": "row0", "eq": 0}, {"field": "col0", "eq": 0}]\n'
        '_E17_WHEN_STORE = _E17_WHEN_LOAD + [{"field": "wide", "eq": False}]\n\n\n'
        "def test_incomplete_addressing_is_preserved():\n", "SCR-5 helpers")
NEW_SEM_TEST = '''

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
'''
assert t.endswith("\n") and "test_e17_" not in t
t += NEW_SEM_TEST
TEST_SEM_OUT = t.encode("utf-8")

cp = "tests/test_s1c_spec_consistency.py"
c = raw(cp).decode("utf-8")
c = rep(c, '    assert "| E16 | " in SPEC and "New errata start at E17." in SPEC and SPEC.count("E-S1D9") == 2   # former label\n',
        '    assert "| E16 | " in SPEC and "New errata start at E18." in SPEC and SPEC.count("E-S1D9") == 2   # E17: numbering\n',
        "numbering pin")
NEW_SPEC_TEST = '''

def test_e17_zero_offset_addressing_is_stated_and_bounded():                     # E17 (G-4 step 1; ES17-1 to ES17-4)
    s6 = _section("## 6.")
    assert "### 6.7 `LOAD.2D` and `STORE.2D` with zero offsets (erratum E17)" in s6
    assert "`address(i, j) = base + i · stride[0] + j · e`" in s6
    for frag in ("It is a defined subset, not a partition", "`region.stride[1] = e`;",
                 "1 ≤ `rows_valid` ≤ `region.shape[0]` and 1 ≤ `cols_valid` ≤ `region.shape[1]`;",
                 "for `STORE.2D`: `wide = 0` and `region.stride[0] ≥ cols_valid · e`.",
                 "for `STORE.2D`, `f32` from ACC or from a 2-D VEC tile of FP32 elements, and `i32` from a 2-D VEC tile",
                 "a qualifier and tile-operand pair not listed in item 1, whose conversion this section does not address",
                 "This section adds no requirement and removes none",
                 "**Accessed bytes (§8.6.4).** The accessed bytes of an instance in the subset are exactly the union",
                 "(a block-scaled form with a nonzero `col0` stays unspecified)",
                 "(an access beyond `region.shape` stays unspecified, §8.6.4)",
                 "it adds no fault, grants no permission and supplies no footprint", "`LOAD.3D`;",
                 "must not claim ISA-defined addressing, a sound footprint or ISA conformance"):
        assert frag in s6, frag
    s5 = _section("## 5.")
    assert "Erratum E17 states the addressing of a defined zero-offset subset of `LOAD.2D` (§6.7); it states nothing " \\
        "for `LOAD.3D`." in s5
    assert "except for the defined zero-offset subset of §6.7 (erratum E17)." in s5
    assert "Erratum E17 defines the accessed bytes of a zero-offset subset of `LOAD.2D` and `STORE.2D` (§6.7)" in \\
        _section("## 8.")
    assert "| E17 | 2026-12-20 |" in SPEC and "E17 defines v0.1.0-E17. New errata start at E18." in SPEC
    assert "Specification revision: **v0.1.0-E17** (2026-12-20)" in SPEC
'''
assert c.endswith("\n") and "test_e17_" not in c
c += NEW_SPEC_TEST
TEST_CON_OUT = c.encode("utf-8")

# ------------------------------------------------------------------ data-only replica before writing
import re

SEM = json.loads(SEM_OUT.decode("utf-8"))
SPEC = s


def _operand(op, name):
    return next(o for o in SEM["instructions"][op]["operands"] if o["name"] == name)


def _section(title_prefix):
    i = SPEC.index(title_prefix)
    j = SPEC.index("\n## ", i + 1)
    return SPEC[i:j]


ns = {"SEM": SEM, "SPEC": SPEC, "_operand": _operand, "_section": _section, "json": json,
      "_E17_WHEN_LOAD": [{"field": "row0", "eq": 0}, {"field": "col0", "eq": 0}]}
ns["_E17_WHEN_STORE"] = ns["_E17_WHEN_LOAD"] + [{"field": "wide", "eq": False}]
exec(compile(NEW_SEM_TEST, "replica-sem", "exec"), ns)
ns["test_e17_zero_offset_subset_is_described_and_fails_closed"]()
exec(compile(NEW_SPEC_TEST, "replica-spec", "exec"), ns)
ns["test_e17_zero_offset_addressing_is_stated_and_bounded"]()
exec(compile("def _scr5():\n" + NEW_SCR5, "replica-scr5", "exec"), ns)
ns["_scr5"]()
for op in ("LOAD.2D", "LOAD.3D"):                                           # unchanged tail of SCR-5
    assert _operand(op, "dst")["state"]["valid_region"] == {"status": "unresolved", "open": ["G-4"]}
revs = re.findall(r"^Specification revision: \*\*(v[0-9]+\.[0-9]+\.[0-9]+-E[0-9]+)\*\*", SPEC, re.M)
assert revs[-1] == SEM["specification_revision"] == "v0.1.0-E17"                # SCR-29
assert "| E16 | " in SPEC and "New errata start at E18." in SPEC and SPEC.count("E-S1D9") == 2
a = SPEC.index("### 10.1 Scope (erratum E14)")
assert hashlib.sha256(SPEC[a:SPEC.index("\n---", a)].encode("utf-8")).hexdigest() == (
    "f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987")      # E14 span unchanged
print("replica of the changed and new assertions: passed")

for p, b in ((sp, SPEC_OUT), (mp, SEM_OUT), (tp, TEST_SEM_OUT), (cp, TEST_CON_OUT)):
    open(p, "wb").write(b)
    print(f"{p:45s} blob {git_blob(b)} sha256 {hashlib.sha256(b).hexdigest()}")
print("predicted export sha256", hashlib.sha256(EXPORT_PRED).hexdigest())
