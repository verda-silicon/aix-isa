"""E16 (E-S1D9, the S1-D9 tile-state package) candidate application, on main d9b7f86 (v0.1.0-E15). Revision 1.

Run once from the repository root, with `python3 -I`. It fails closed: every input must have its expected SHA-256, every
replaced text must occur exactly once, and the metadata must pass the script's own structural checks before anything is
written. It imports nothing from aix_isa and does not regenerate the draft export (VR-1 of the separate validation does).
It does print the SHA-256 that VR-1's export is predicted to have (see predict_export below).

Specification text: the accepted final wording (docs/isa-s1/application/S1D9-final-wording.md §1, read from that file
and pinned by hash) with "erratum E-S1D9" -> "erratum E16", plus ES-1 to ES-3 (citations of E14) and ES-4 (the VNEG row
of §5.3 cites §6.3 instead of open item TS-1). The E14 span §10.1-§10.5 and the E15 bullet of §9 are asserted
byte-identical.

Metadata (schema 0.2.0, unchanged): route SB-0 of docs/isa-s1/e15/clause-metadata-correspondence.md §8, as the project
owner approved it on 2026-12-20.
"""
import hashlib
import json
import re

BASE = {
    "spec/aix-isa-v0.1.md": "a6819d9140ea7f9ea33adbc9b255f12f5f225bd329cb86ef0339b7c067de27cb",
    "python/aix_isa/data/isa_semantics.json": "312d60a21848e533367a0df932d5d42a60e5c4b0b869cefb8caa3d1964917ac0",
    "tests/test_s1c_semantics.py": "e71d1500f2c466a4150d4ae05cbce81b8b4a93cbc551598e334a1df1da263441",
    "tests/test_s1c_spec_consistency.py": "b6fb7bcb2c3d5c14f93bf774163691c454d6e49f1cbf92b87f656a697e5955f1",
    "docs/isa-s1/application/S1D9-final-wording.md": None,          # pinned by blob below (git hash-object)
    "python/aix_isa/data/metadata.schema.json": "b8b841a5b8f964e2a3741a22e898a03e83139ec2458223046ae5bf9ae1163942",
    "generated/draft/aix_isa_metadata.json": "21f222c425cb316da47042296faba38f2dc1d1a17a7d1837f2f7934e638cb98e",
}
DATE = "2026-12-20"   # the UTC date of the application commit; reset (and re-reviewed) if applied later
E14_SPAN_SHA = "f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987"  # §10.1-§10.5, H-4 controlled
E5_ROW_SHA = "607b7aa58e373f35f938a4911e634d04dddf93ea9b3d469357a41b95f9aca01e"
E15_BULLET_START = "- *`fixed48` accuracy (informative; erratum E15).*"


def raw(p):
    b = open(p, "rb").read()
    if BASE[p] is not None:
        assert hashlib.sha256(b).hexdigest() == BASE[p], p
    return b


def git_blob(b):
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def rep(text, old, new, what):
    assert text.count(old) == 1, (what, text.count(old))
    return text.replace(old, new)


def e14_span(s):
    a = s.index("### 10.1 Scope (erratum E14)")
    return hashlib.sha256(s[a:s.index("\n---", a)].encode("utf-8")).hexdigest()


def e15_bullet(s):
    lines = [l for l in s.split("\n") if l.startswith(E15_BULLET_START)]
    assert len(lines) == 1
    return lines[0]


def e5_row(s):
    rows = [l for l in s.split("\n") if l.startswith("| E5 |")]
    assert len(rows) == 1
    return hashlib.sha256(rows[0].encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ the accepted wording, read from its file
WP = "docs/isa-s1/application/S1D9-final-wording.md"
wb = raw(WP)
WORDING_BLOB = "5b1c0296468643efb5242db62b2e91c08ba1aa66"  # the file at a5ba351c (the accepted pin) and at d9b7f86
assert git_blob(wb) == WORDING_BLOB, ("wording blob", git_blob(wb))
W = wb.decode("utf-8")


def block(sec):
    """The blockquoted text of one §1.x subsection, with soft-wrapped lines joined by one space (formatting only)."""
    a = W.index(sec)
    b = min(x for x in (W.find("\n### ", a + 1), W.find("\n## ", a + 1)) if x != -1)
    out, prev_empty = [], True
    for l in [l for l in W[a:b].split("\n") if l.startswith(">")]:
        c = l[2:] if l.startswith("> ") else l[1:]
        if c.strip() == "":
            out.append("")
            prev_empty = True
            continue
        if prev_empty or re.match(r"^\s*(- |\d+\. )", c):
            out.append(c.rstrip())
        else:
            out[-1] = out[-1] + " " + c.strip()
        prev_empty = False
    return "\n".join(out) + "\n"


def label(t):
    assert t.count("(erratum E-S1D9)") == 1, t[:60]
    t = t.replace("(erratum E-S1D9)", "(erratum E16)")
    assert "E-S1D9" not in t and "E-K3" not in t
    return t


DEF = label(block("### 1.1 Definitions"))
ROW = label(block("### 1.2 Per-row results"))
PRT = label(block("### 1.3 `P-ready` transitions"))
CLO = label(block("### 1.4 Full-tile valid-region closure"))
MMT = label(block("### 1.5 `MMA.T`"))

# ES-1, ES-2 (citations of E14 inside the package's own text; no semantic change)
PRT = rep(PRT, "After the fault, the `P-ready` attribute of every tile is not specified, as the contents are not (§8.6.5).",
          "After the fault and until reset, the `P-ready` attribute of every tile is not specified, as the contents are not "
          "(§8.6.5); after reset, §10.3 (c) applies.", "ES-1")
PRT = rep(PRT, "Whether `P-ready` persists across programs is not specified (§8.6.6 scope), except as a reset erratum may state.",
          "Whether `P-ready` persists across programs is not specified (§8.6.6 scope), except that after reset no tile is "
          "`P-ready` (§10.3 (c), E14).", "ES-2")
# §6.6 is a subsection: the wording's bold title becomes the heading (formatting only)
ROW = rep(ROW, "**6.6 Per-row results (erratum E16).**\n", "### 6.6 Per-row results (erratum E16)\n\n", "6.6 heading")

# the accepted §16 row (wording §4), with the number, the date and ES-3
w4 = W[W.index("## 4. Proposed §16 row"):]
ROW16 = [l[2:] for l in w4.split("\n") if l.startswith("> | E-S1D9")]
assert len(ROW16) == 1
ROW16 = ROW16[0]
ROW16 = rep(ROW16, "| E-S1D9 (number at application) | (date) |", f"| E16 | {DATE} |", "row number")
ROW16 = rep(ROW16, "It is unchanged by reads, and not specified after a fault.",
            "It is unchanged by reads, and not specified after a fault until reset (§10.3 (c)).", "ES-3")
ROW16 = rep(ROW16, "| Defines full tiles", "| Formerly E-S1D9 (the S1-D9 tile-state package). Defines full tiles", "former label")
ROW16 = rep(ROW16, "T_K ≠ T_N remain open. |",
            "T_K ≠ T_N remain open. The `VNEG` row of §5.3 cites §6.3 for its `P-ready` effect instead of open item TS-1 "
            "(editorial). Decision record: `docs/isa-s1/application/S1D9-final-wording.md`; candidate record "
            "`docs/isa-s1/e16/E16-candidate.md`. |", "row tail")

# ------------------------------------------------------------------ specification
p = "spec/aix-isa-v0.1.md"
s = raw(p).decode("utf-8")
assert e14_span(s) == E14_SPAN_SHA and e5_row(s) == E5_ROW_SHA
bullet15 = e15_bullet(s)

E15_TAIL = ("E15 changes no normative text, no numerical result, no instruction, opcode, field, token edge, fault code or "
            "binary encoding.\n")
s = rep(s, E15_TAIL, E15_TAIL + "\n" +
        f"Specification revision: **v0.1.0-E16** ({DATE}): erratum E16 (tile state: full tiles and per-row vectors, "
        "`P-ready` transitions, valid regions for full tiles and per-row vectors, per-row results, the `MMA.T` index "
        "meaning; formerly E-S1D9) applied on top of v0.1.0-E15 (§2.1, §5.4, §6.3; new §6.6; an editorial reference in "
        "§5.3). Revision v0.1.0-E15 is the specification at commit `d9b7f86` and keeps its meaning. E16 changes no "
        "instruction, opcode, field, token edge, fault code or binary encoding.\n", "revision line")

S21 = ("Elements outside the valid region are undefined after the instruction (except for an `MMA` with no output columns, "
       "§5.4, erratum E11).\n")
s = rep(s, S21, S21 + "\n" + DEF + "\n" + CLO, "§2.1")

VNEG_OLD = ("Its effect on the `P-ready` attribute of an ACC tile is that of any VEC write into ACC, which v0.1 does not yet "
            "specify (open item TS-1). |")
VNEG_NEW = "Its effect on the `P-ready` attribute of an ACC tile is that of any VEC write into ACC (§6.3, erratum E16). |"
s = rep(s, VNEG_OLD, VNEG_NEW, "ES-4")

S54 = ("Accumulation is FP32. Inputs are BF16 (A from ACC is read as the BF16 payload written by `VCVT ... inplace`).\n")
s = rep(s, S54, S54 + "\n" + MMT, "§5.4")

S63 = ("The port cost of this feature is a microarchitecture choice; an implementation that lacks the port must still accept "
       "the instruction and may implement it as an internal copy.\n")
s = rep(s, S63, S63 + "\n" + PRT, "§6.3")

S65 = ("`MMA ... wide=1` treats ACC slots `[i, i+1, i+2, i+3]` as one `[T_M, 4·T_N]` tile. `VSCALE_ACC` and `STORE.2D` "
       "accept `wide`. No other instruction does.\n")
s = rep(s, S65, S65 + "\n" + ROW, "§6.6")

s = rep(s, "E15 defines v0.1.0-E15. New errata start at E16.",
        "E15 defines v0.1.0-E15, E16 defines v0.1.0-E16. New errata start at E17.", "numbering")
r15 = [l for l in s.split("\n") if l.startswith("| E15 | ")]
assert len(r15) == 1
s = rep(s, r15[0] + "\n", r15[0] + "\n" + ROW16 + "\n", "§16 row")

assert e14_span(s) == E14_SPAN_SHA and e5_row(s) == E5_ROW_SHA and e15_bullet(s) == bullet15
assert s.count("E-S1D9") == 2      # the former label, once in the revision line and once in the §16 row
assert [l for l in s.split("\n") if "TS-1" in l and not l.startswith("| E9 |") and not l.startswith("| E16 |")] == []
SPEC_OUT = s.encode("utf-8")

# ------------------------------------------------------------------ metadata (SB-0)
mp = "python/aix_isa/data/isa_semantics.json"
mraw = raw(mp)
d = json.loads(mraw.decode("utf-8"))
assert json.dumps(d, indent=1, ensure_ascii=False) + "\n" == mraw.decode("utf-8")      # the file's own serialization
I = d["instructions"]
d["specification_revision"] = "v0.1.0-E16"
ACC = [{"operand_in": ["ACC"]}]
OLD_PR = {"status": "unresolved", "open": ["TS-1"], "applies_when": ACC}


def opnd(op, name):
    (o,) = [o for o in I[op]["operands"] if o["name"] == name]
    return o


def referenced(rec):
    out = set()

    def walk(n):
        if isinstance(n, dict):
            if isinstance(n.get("open"), list):
                out.update(n["open"])
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)
    walk(rec)
    return out


# records touched: the referenced open items are declared; record-level declarations (M-5 of SEND) are kept as they are
TOUCHED = ["LOAD.IDX", "STORE.2D", "STORE.IDX", "MMA", "MMA.T", "MMA.MASKED", "VROWMAX", "VROWSUM", "VSUB", "VMUL", "VADD",
           "VMAX", "VNEG", "VSCALE_ACC", "VGATE", "VCVT", "VCOPY", "VMASK", "VEXP2", "VEXP2.SUM", "VRCP", "VLOG2",
           "VSIGMOID", "VTOPK", "VSEL", "SEND"]
REF_BEFORE = {}
for op in TOUCHED:
    REF_BEFORE[op] = referenced({k: v for k, v in I[op].items() if k != "open"})
    assert REF_BEFORE[op] <= set(I[op]["open"]), op
assert {op: sorted(set(I[op]["open"]) - REF_BEFORE[op]) for op in TOUCHED if set(I[op]["open"]) - REF_BEFORE[op]} == {
    "SEND": ["M-5"]}

# (1) the 17 destination operands: established clear (rule 2; rule 6 for LOAD.IDX; the VFILL precedent, E12)
DEST = [("LOAD.IDX", "dst"), ("VSUB", "src"), ("VMUL", "src"), ("VADD", "src"), ("VMAX", "src"), ("VNEG", "src"),
        ("VSCALE_ACC", "acc"), ("VGATE", "acc"), ("VCOPY", "dst"), ("VMASK", "acc"), ("VEXP2", "t"), ("VEXP2.SUM", "t"),
        ("VRCP", "t"), ("VLOG2", "t"), ("VSIGMOID", "t"), ("VSEL", "dst")]
CLEAR = {"status": "established", "basis": ["§6.3", "E16"], "default": "clear", "applies_when": ACC}
for op, name in DEST:
    st = opnd(op, name)["state"]
    assert st["p_ready"] == OLD_PR, (op, name)
    st["p_ready"] = json.loads(json.dumps(CLEAR))
vcvt_dst = opnd("VCVT", "dst")["state"]["p_ready"]
assert vcvt_dst["cases"][1] == {"when": [{"operand": "dst", "in": ["ACC"]}], "status": "unresolved", "open": ["TS-1"]}
vcvt_dst["cases"][1] = {"when": [{"operand": "dst", "in": ["ACC"]}], "default": "clear", "status": "established",
                        "basis": ["§6.3", "E16"]}                                      # 17th: non-in-place VCVT into ACC
assert vcvt_dst["cases"][0] == {"when": [{"field": "inplace", "eq": True}], "default": "set", "status": "established",
                                "basis": ["§6.3"]}                                     # rule 1: unchanged fact

# (2) the 16 read operands: fail closed under XP-3 (rule 3 is GR-11)
NOTE_XP3 = ("Representation limit (XP-3), not an open question of the specification: §6.3 rule 3 (E16; GR-11) states that "
            "an instruction that names a tile only as a source does not change its P-ready, and where the instruction also "
            "names the same tile as a destination, rule 1 or rule 2 governs it. Schema 0.2.0 has no 'unchanged' value and "
            "no tile-identity atom. This fact asserts nothing: not set, clear, unchanged or not-applicable, and no "
            "permission.")
READ = [("STORE.2D", "src"), ("STORE.IDX", "src"), ("MMA", "a"), ("MMA.T", "a"), ("MMA.MASKED", "a"), ("MMA.MASKED", "mask"),
        ("VROWMAX", "src"), ("VROWSUM", "src"), ("VGATE", "vec"), ("VCOPY", "src"), ("VTOPK", "src"), ("VSEL", "a"),
        ("VSEL", "b"), ("VSEL", "mask"), ("SEND", "src"), ("VCVT", "src")]
for op, name in READ:
    st = opnd(op, name)["state"]
    assert st["p_ready"] == OLD_PR, (op, name)
    st["p_ready"] = {"status": "unresolved", "open": ["XP-3"], "applies_when": ACC, "note": NOTE_XP3}
opnd("VCVT", "src")["state"]["p_ready"]["cases"] = [
    {"when": [{"field": "inplace", "eq": True}], "status": "unresolved", "open": ["OQ-2", "XP-3"]}]   # EBV-5

# (3) the 3 accumulators: fail closed under XP-4 (rule 2 with A-K1 is the described constraint acc-p-ready)
NOTE_XP4 = ("Representation limit (XP-4), not an open question of the specification: §6.3 rule 2 with exception A-K1 "
            "(E16) is recorded as the described constraint acc-p-ready: cleared at completion, except where E11 "
            "(n-zero-zero-work) applies, which leaves it unchanged. N is runtime-derived and is not a predicate (SC-10). "
            "This fact asserts nothing: not set, clear, unchanged or not-applicable, and no permission.")
for op in ("MMA", "MMA.T", "MMA.MASKED"):
    st = opnd(op, "acc")["state"]
    assert st["p_ready"] == OLD_PR, op
    st["p_ready"] = {"status": "unresolved", "open": ["XP-4"], "applies_when": ACC, "note": NOTE_XP4}


def described(cid, statement, basis, when=None):
    c = {"id": cid, "kind": "described", "checkable": False, "statement": statement, "fault": None, "status": "established",
         "basis": basis}
    if when is not None:
        c["when"] = when
    return c


def add(op, c):
    assert c["id"] not in [x["id"] for x in I[op]["constraints"]], (op, c["id"])
    I[op]["constraints"].append(c)


ACC_PR = ("P-ready of acc in ACC{slots}: cleared at the instruction's completion, accumulating or not (§6.3 rule 2, E16), "
          "except where the paragraph 'MMA with no output columns' (§5.4, E11; constraint n-zero-zero-work) applies, which "
          "leaves it unchanged. An instruction that faults sets and clears nothing (GR-12). N is runtime-derived and is not "
          "a predicate (SC-10); the operand fact cites XP-4.")
add("MMA", described("acc-p-ready", ACC_PR.format(slots=" (each of the four slots of a wide acc)"),
                     ["§5.4", "§6.3", "E11", "E16"]))
add("MMA.T", described("acc-p-ready", ACC_PR.format(slots=""), ["§5.4", "§6.3", "E11", "E16"]))
add("MMA.MASKED", described("acc-p-ready", ACC_PR.format(slots=""), ["§5.4", "§6.3", "E11", "E16"]))

# (4) valid regions for full tiles and per-row vectors (§2.1 items 1, 2, 4): described; the facts stay TS-2 / TS-3
WHERE = "Where the operands named are full or are per-row vectors (§2.1, E16)"
for op, operand in (("VSUB", "src"), ("VMUL", "src"), ("VADD", "src"), ("VMAX", "src"), ("VEXP2", "t"),
                    ("VEXP2.SUM", "t"), ("VRCP", "t"), ("VLOG2", "t"), ("VSIGMOID", "t")):
    add(op, described("full-tile-closure", f"{WHERE}, the instruction leaves the valid region of its in-place operand "
                      f"{operand} unchanged. Other valid regions are unspecified (TS-2).", ["§2.1", "E16"]))
add("VSCALE_ACC", described("full-tile-closure", f"With wide = 0: {WHERE[0].lower() + WHERE[1:]}, the instruction leaves "
                            "the valid region of acc unchanged. Other valid regions, and wide = 1, are unspecified (TS-2).",
                            ["§2.1", "E16"]))
add("VCVT", described("inplace-full-tile-closure", f"{WHERE}, the in-place conversion VCVT t, t, bf16.inplace leaves the "
                      "valid region of t unchanged. Other valid regions are unspecified (TS-2).", ["§2.1", "E16"]))
add("VCOPY", described("copy-valid-region", f"{WHERE}, VCOPY dst, src sets the valid region of dst to that of src. Other "
                       "valid regions are unspecified (TS-2).", ["§2.1", "E16"]))
add("MMA", described("full-tile-closure", "With row0 = 0 and wide = 0, with a and b full (and acc full if accumulate = 1), "
                     "the instruction leaves acc full ([T_M, T_N]) (§2.1, E16). An MMA with N = 0 has no full b "
                     "(n-zero-zero-work applies). Other valid regions are unspecified (TS-3, TS-2).", ["§2.1", "E16"]))
add("MMA.T", described("full-tile-closure", "When T_K = T_N, with a and b full (and acc full if accumulate = 1), the "
                       "instruction leaves acc full ([T_M, T_N]) (§2.1, §5.4, E16). An MMA.T with N = 0 has no full b "
                       "(n-zero-zero-work applies). Other valid regions are unspecified (TS-3, TS-2).",
                       ["§2.1", "§5.4", "E16"]))
add("MMA.T", described("transposed-index", "When T_K = T_N, MMA.T acc, a, b, accumulate computes acc[i, j] (+)= the sum "
                       "over k < K of a[i, k] · b[j, k] for i < M and j < N, where (M, K) is the valid region of a and "
                       "(N, K) the valid region of b, whose columns must equal K (§6.2). Numerics are as for MMA (§9, E1, "
                       "E5, E6). When T_K ≠ T_N, the shapes MMA.T accepts are not specified.", ["§5.4", "E16"]))

# (5) §6.6 per-row results and OD-3
for op, src in (("VROWMAX", "src"), ("VROWSUM", "src"), ("VEXP2.SUM", "t")):
    tail = (" This states where VEXP2.SUM writes, not what it writes (§5.3, §9; E10 defers the values)."
            if op == "VEXP2.SUM" else "")
    add(op, described("per-row-result", f"dst is a 2-D VEC tile. The result for row r is written into element (r, 0) of "
                      f"dst, for each row r of the valid region of {src}; when {src} is full, dst becomes a per-row vector "
                      f"of T_M rows (§6.6, E16). Other source valid regions are not specified (TS-2).{tail}",
                      ["§6.6", "E16"]))
add("VEXP2.SUM", described("dst-distinct", "dst is neither t nor vec (§6.6, E16).", ["§6.6", "E16"]))
for op in ("VSUB", "VMUL", "VADD", "VMAX", "VSCALE_ACC", "VEXP2"):
    pw = opnd(op, "vec").get("present_when")
    add(op, described("vec-per-row", "vec is a per-row vector with at least as many rows as the valid region of the "
                      "in-place operand (§6.6, E16). Row tiles in this role are not specified (TS-4).", ["§6.6", "E16"],
                      when=pw))
KIND2D_OLD = {"attribute": "kind-2d", "fault": None, "status": "unresolved", "open": ["TS-4"]}
KIND2D = {"attribute": "kind-2d", "fault": None, "status": "established", "basis": ["§6.6", "E16"]}
for op in ("VROWMAX", "VROWSUM"):
    o = opnd(op, "dst")
    assert o["requires"] == [KIND2D_OLD], op
    o["requires"] = [dict(KIND2D)]
e2s = opnd("VEXP2.SUM", "dst")
assert e2s["domain"] == {"status": "unresolved", "open": ["OD-3"]} and e2s["requires"] == []
assert e2s["state"]["p_ready"] == {"status": "unresolved", "open": ["OD-3"]}
e2s["domain"] = {"status": "established", "basis": ["§6.6", "E16"], "scratchpads": ["VEC"]}
e2s["requires"] = [dict(KIND2D)]
e2s["state"]["p_ready"] = {"status": "not-applicable"}

# (6) declared open items of the touched records: TS-1 is replaced in place by the XP items now cited
for op in TOUCHED:
    ref = referenced({k: v for k, v in I[op].items() if k != "open"})
    new = []
    for o in I[op]["open"]:
        if o == "TS-1":
            new += [x for x in ("XP-3", "XP-4") if x in ref]
        elif o in ref or o not in REF_BEFORE[op]:       # still cited, or a record-level declaration (kept)
            new.append(o)
    new += sorted(ref - set(new))
    assert set(new) == ref | (set(I[op]["open"]) - REF_BEFORE[op]) and len(new) == len(set(new)), op
    I[op]["open"] = new

# (7) open items: TS-1 and OD-3 closed (removed, as M-8 was at E10); XP-3, XP-4 added; TS-2, TS-3, TS-4 narrowed
OI = d["open_items"]
del OI["TS-1"]
del OI["OD-3"]
OI["TS-2"]["note"] += (" Narrowed by E16: §2.1 states valid regions where the operands named are full or are per-row "
                       "vectors (in-place VEC and SFU operations, VSCALE_ACC with wide = 0, in-place VCVT, VCOPY, MMA and "
                       "MMA.T with full operands), and §6.6 states where the row operations write. These are recorded as "
                       "described constraints, because no atom refers to a valid region (SC-10). Other valid regions "
                       "remain unspecified.")
OI["TS-3"]["note"] += (" Narrowed by E16 (§2.1 item 4): with row0 = 0, wide = 0 and full operands, acc is left full "
                       "(described constraint full-tile-closure).")
OI["TS-4"]["note"] += (" E16 (§6.6) establishes that the dst of VROWMAX, VROWSUM and VEXP2.SUM is a 2-D VEC tile; row "
                       "tiles in the vec roles stay unspecified (§6.6).")
LIMIT = ("Representation limit of schema 0.2.0, not an open question of the specification. A fact that cites this item "
         "fails closed: it asserts nothing (not set, clear, unchanged or not-applicable) and is no permission to keep, drop "
         "or reorder any instruction. Consumer applicability: docs/isa-s1/e16/consumer-applicability.md.")
OI["XP-3"] = {"kind": "unresolved",
              "title": "Not expressible: the P-ready attribute of an ACC tile that an instruction names only as a source",
              "clauses": ["§6.3", "E16"],
              "note": "§6.3 rule 3 (E16) states that an instruction that names a tile only as a source does not change "
                      "its P-ready; it is recorded as the general rule GR-11. The p_ready vocabulary has no value for "
                      "'unchanged', and no atom states whether a source is the same tile as a destination of the same "
                      "instruction (SC-10). Cited by 16 operand facts and by the in-place case of VCVT src (with OQ-2). "
                      + LIMIT}
OI["XP-4"] = {"kind": "unresolved",
              "title": "Not expressible: the P-ready attribute of the acc of MMA, MMA.T and MMA.MASKED (cleared, except "
                       "under E11 with N = 0)",
              "clauses": ["§5.4", "§6.3", "E11", "E16"],
              "note": "§6.3 rule 2 with exception A-K1 (E16) is recorded as the described constraint acc-p-ready of each "
                      "of the three instructions; n-zero-zero-work (E11) is unchanged. N is runtime-derived and is not a "
                      "predicate (SC-10), and the p_ready vocabulary has no value for 'unchanged'. Cited by 3 operand "
                      "facts. " + LIMIT}

# (8) general rules for rule 3, rules 4 and 5, and rule 7 with the reliance paragraph
d["general_rules"] += [
    {"id": "GR-11", "status": "established", "basis": ["§6.3", "E16"],
     "statement": "P-ready is an attribute of one ACC slot; each of the four slots of a wide operand is named. An instruction "
                  "names a tile as a destination when §5 gives it that tile as an operand it writes (a dst, an acc, or an "
                  "in-place operand). An instruction that names a tile only as a source does not change its P-ready (§6.3 "
                  "rule 3). Where an instruction names one tile both as a source and as a destination, it does not name "
                  "it only as a source, and rule 1 or rule 2 governs it; this makes no such form legal. Not represented "
                  "per operand: schema 0.2.0 cannot state it (XP-3)."},
    {"id": "GR-12", "status": "established", "basis": ["§6.3", "§8.6.1", "§8.6.5", "§10.3", "E14", "E16"],
     "statement": "An instruction that does not complete because it faults sets and clears no P-ready by the rules of §6.3; "
                  "one that faults after writing some elements of an ACC tile has not completed, neither those elements "
                  "nor the tile's P-ready is specified, and nothing is rolled back. After the fault and until reset, the "
                  "P-ready attribute of every tile is not specified; after reset, §10.3 (c) applies (no tile is P-ready, "
                  "E14). Not represented per instruction (GR-8)."},
    {"id": "GR-13", "status": "established", "basis": ["§6.3", "§8.6.3", "E11", "E14", "E16"],
     "statement": "P-ready certifies that the low 16 bits of each element of the valid region hold the BF16 rounding written "
                  "by the most recent in-place VCVT of the tile. No other event sets it: no target behaviour, no default "
                  "and no attribute inherited from an earlier program. Whether it persists across programs is not "
                  "specified, except that after reset no tile is P-ready (§10.3 (c), E14). A tile is P-ready for an A "
                  "operand read exactly when an in-place VCVT of it has completed, that VCVT happens-before the read, and "
                  "no destination write of the tile that clears P-ready intervenes in happens-before order; an MMA with "
                  "N = 0 under E11 does not clear it."},
]

# (9) the consumer rule that marks representation limits in the export
RULE4 = (" (4) an open item titled 'Not expressible' (XP-n) is a limit of this schema, not an open question of the "
         "specification: the clause is established and is carried as a general rule or a described constraint, and a fact "
         "that cites the item fails closed like any unresolved fact (E16).")
ANCHOR = "it is not a claim that the instruction is fully specified."
d["description"] = rep(d["description"], ANCHOR, ANCHOR[:-1] + ";" + RULE4, "consumer rule 4")


# ------------------------------------------------------------------ the script's own structural checks (no aix_isa import)
SCHEMA = json.loads(raw("python/aix_isa/data/metadata.schema.json").decode("utf-8"))


def validate(v, sch, path="$"):
    if "$ref" in sch:
        return validate(v, SCHEMA["$defs"][sch["$ref"].split("/")[-1]], path)
    if "anyOf" in sch:
        errs = []
        for alt in sch["anyOf"]:
            try:
                validate(v, alt, path)
                break
            except AssertionError as e:
                errs.append(str(e))
        else:
            raise AssertionError(f"{path}: no alternative ({errs[:2]})")
    if "type" in sch:
        ts = sch["type"] if isinstance(sch["type"], list) else [sch["type"]]
        ok = {"object": lambda x: isinstance(x, dict), "array": lambda x: isinstance(x, list),
              "string": lambda x: isinstance(x, str), "boolean": lambda x: isinstance(x, bool),
              "null": lambda x: x is None, "integer": lambda x: isinstance(x, int) and not isinstance(x, bool),
              "number": lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)}
        assert any(ok[t](v) for t in ts), f"{path}: type {ts}"
    if "const" in sch:
        assert v == sch["const"] and type(v) is type(sch["const"]), f"{path}: const"
    if "enum" in sch:
        assert any(v == e and type(v) is type(e) for e in sch["enum"]), f"{path}: {v!r} not in enum"
    if "pattern" in sch and isinstance(v, str):
        assert re.search(sch["pattern"], v), f"{path}: pattern {v!r}"
    if "minimum" in sch and isinstance(v, (int, float)) and not isinstance(v, bool):
        assert v >= sch["minimum"], path
    if isinstance(v, list):
        assert len(v) >= sch.get("minItems", 0), f"{path}: minItems"
        if "items" in sch:
            for i, x in enumerate(v):
                validate(x, sch["items"], f"{path}[{i}]")
    if isinstance(v, dict):
        for k in sch.get("required", []):
            assert k in v, f"{path}: missing {k}"
        props, addl = sch.get("properties", {}), sch.get("additionalProperties", True)
        for k, x in v.items():
            if k in props:
                validate(x, props[k], f"{path}.{k}")
            elif addl is False:
                raise AssertionError(f"{path}: unknown member {k}")
            elif isinstance(addl, dict):
                validate(x, addl, f"{path}.{k}")


validate(d, SCHEMA["$defs"]["semantics"], "$semantics")


def nodes(n, path="$"):
    yield path, n
    if isinstance(n, dict):
        for k, v in n.items():
            yield from nodes(v, f"{path}.{k}")
    elif isinstance(n, list):
        for i, v in enumerate(n):
            yield from nodes(v, f"{path}[{i}]")


for path, n in nodes(d):
    if isinstance(n, dict) and "when" in n:
        assert "status" in n, path
    if isinstance(n, dict) and "status" in n:
        if n["status"] == "established":
            assert n.get("basis"), path
        if n["status"] in ("unresolved", "contradictory"):
            assert n.get("open"), path
    if isinstance(n, dict) and isinstance(n.get("open"), list):
        assert all(o in OI for o in n["open"]), path
for op, rec in I.items():
    assert referenced({k: v for k, v in rec.items() if k != "open"}) <= set(rec["open"]), op
    sts = {n["status"] for _, n in nodes(rec) if isinstance(n, dict) and "status" in n}
    if rec["completeness"] == "partial":
        assert "contradictory" not in sts and sts & {"unresolved"}, op
    if rec["completeness"] == "contradictory":
        assert "contradictory" in sts, op
    names = {o["name"] for o in rec["operands"]}
    for c in rec["constraints"]:
        assert set(c.get("operands", [])) <= names, (op, c["id"])
        assert c["fault"] is None or c["fault"] in rec["faults"], (op, c["id"])
txt = json.dumps(d, ensure_ascii=False)
assert '"TS-1"' not in txt and '"OD-3"' not in txt
for term in ("mlir", "dialect", "tiling", "bufferiz", "schedul", "pipelin", "allocat", "tilelang", "tvm"):
    assert term not in txt.lower(), term
# counts of the SB-0 partition
pr = [(op, o["name"], o["state"]["p_ready"]) for op, r in I.items() for o in r["operands"]]
assert sum(1 for _, _, f in pr if f.get("open") == ["XP-3"]) == 16
assert sum(1 for _, _, f in pr if f.get("open") == ["XP-4"]) == 3
assert sum(1 for _, _, f in pr if f == CLEAR) == 16             # the 16 DEST operands; the 17th is the VCVT dst case
assert opnd("VFILL", "dst")["state"]["p_ready"]["basis"] == ["E12"]                  # VFILL dst keeps its own fact (E12)
for _, _, f in pr:                                                                   # no XP fact holds a value
    if set(f.get("open", [])) & {"XP-3", "XP-4"}:
        assert "default" not in f and all("default" not in c for c in f.get("cases", []))
SEM_OUT = (json.dumps(d, indent=1, ensure_ascii=False) + "\n").encode("utf-8")


# ------------------------------------------------------------------ predicted VR-1 export (data only; no aix_isa import)
def predict_export():
    """The committed export with semantics replaced by the new source, its source hash and revision updated, serialized
    as semantics.serialize does (indent=1, sorted keys, ASCII). derived.access_summary is asserted unchanged by
    construction: the only domain or effect fact that changes is VEXP2.SUM dst (VEC, write), and VEC is already among the
    VEC queue's established writes in the committed export."""
    ex = json.loads(raw("generated/draft/aix_isa_metadata.json").decode("utf-8"))
    assert "VEC" in ex["derived"]["access_summary"]["VEC"]["writes"]
    ex["semantics"] = json.loads(SEM_OUT.decode("utf-8"))
    ex["specification_revision"] = d["specification_revision"]
    (src,) = [x for x in ex["sources"] if x["name"] == "isa_semantics.json"]
    src["sha256"] = hashlib.sha256(SEM_OUT).hexdigest()
    return (json.dumps(ex, indent=1, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


EXPORT_PRED = predict_export()

# ------------------------------------------------------------------ tests
tp = "tests/test_s1c_semantics.py"
t = raw(tp).decode("utf-8")
t = rep(t, '    assert doc["specification_revision"] == "v0.1.0-E15"                           # E15 (W-F1): revision only\n',
        '    assert doc["specification_revision"] == "v0.1.0-E16"                           # E16 (E-S1D9)\n', "envelope")
t += '''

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
    assert vcvt["cases"] == [{"when": [{"field": "inplace", "eq": True}], "default": "set", "status": "established",
                              "basis": ["§6.3"]},
                             {"when": [{"operand": "dst", "in": ["ACC"]}], "default": "clear", "status": "established",
                              "basis": ["§6.3", "E16"]}]
    for group, item in ((_E16_READ, "XP-3"), (_E16_ACC, "XP-4")):
        for op, name in group:
            f = _operand(op, name)["state"]["p_ready"]
            assert f["status"] == "unresolved" and f["open"] == [item] and f["applies_when"] == acc, (op, name)
            assert "default" not in f and all("default" not in c for c in f.get("cases", [])), (op, name)
            assert f["note"].startswith(f"Representation limit ({item}), not an open question") and \\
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
    for k in ("XP-3", "XP-4"):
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
    cons = {(op, c["id"]): c for op, r in SEM["instructions"].items() for c in r["constraints"] if "E16" in c["basis"]}
    assert all(c["kind"] == "described" and c["checkable"] is False and c["fault"] is None and c["status"] == "established"
               for c in cons.values())
    assert sorted(cons) == sorted(
        [(op, "full-tile-closure") for op in ("VSUB", "VMUL", "VADD", "VMAX", "VEXP2", "VEXP2.SUM", "VRCP", "VLOG2",
                                              "VSIGMOID", "VSCALE_ACC", "MMA", "MMA.T")] +
        [("VCVT", "inplace-full-tile-closure"), ("VCOPY", "copy-valid-region"), ("MMA.T", "transposed-index"),
         ("VEXP2.SUM", "dst-distinct")] +
        [(op, "per-row-result") for op in ("VROWMAX", "VROWSUM", "VEXP2.SUM")] +
        [(op, "vec-per-row") for op in ("VSUB", "VMUL", "VADD", "VMAX", "VSCALE_ACC", "VEXP2")] +
        [(op, "acc-p-ready") for op in ("MMA", "MMA.T", "MMA.MASKED")])
'''
TEST_SEM_OUT = t.encode("utf-8")

cp = "tests/test_s1c_spec_consistency.py"
c = raw(cp).decode("utf-8")
c += '''

def test_e16_tile_state_is_stated_and_e14_e15_are_kept():                       # E16 (E-S1D9; ES-1 to ES-4)
    import hashlib
    a = SPEC.index("### 10.1 Scope (erratum E14)")
    assert hashlib.sha256(SPEC[a:SPEC.index("\\n---", a)].encode("utf-8")).hexdigest() == (
        "f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987")             # E14 span unchanged (H-4)
    assert "- *`fixed48` accuracy (informative; erratum E15).*" in _section("## 9.")      # E15 kept
    s2 = _section("## 2.")
    assert "*Full tile; per-row vector (erratum E16).*" in s2
    assert "*Valid regions for full tiles and per-row vectors (erratum E16).* These rules hold where the operands named " \\
        "are full or are per-row vectors. Other valid regions remain unspecified (TS-2)." in s2
    s5 = _section("## 5.")
    assert "*`MMA.T` (erratum E16).* When T_K = T_N, `MMA.T acc, a, b, accumulate` computes" in s5
    assert "that of any VEC write into ACC (§6.3, erratum E16). |" in s5 and "TS-1" not in s5      # ES-4
    s6 = _section("## 6.")
    assert "*P-ready transitions (erratum E16).*" in s6 and "### 6.6 Per-row results (erratum E16)" in s6
    assert "**Exception (A-K1).** An instruction to which the paragraph" in s6
    assert "After the fault and until reset, the `P-ready` attribute of every tile is not specified, as the contents " \\
        "are not (§8.6.5); after reset, §10.3 (c) applies." in s6                                     # ES-1
    assert "except that after reset no tile is `P-ready` (§10.3 (c), E14)." in s6                    # ES-2
    assert "**What a conformant program can rely on.**" in s6
    assert "and not specified after a fault until reset (§10.3 (c))." in SPEC                       # ES-3
    assert "| E16 | " in SPEC and "New errata start at E17." in SPEC and SPEC.count("E-S1D9") == 2   # former label
'''
TEST_CON_OUT = c.encode("utf-8")

# ------------------------------------------------------------------ write
for path, out in ((p, SPEC_OUT), (mp, SEM_OUT), (tp, TEST_SEM_OUT), (cp, TEST_CON_OUT)):
    open(path, "wb").write(out)
    print(f"{path}: blob {git_blob(out)} sha256 {hashlib.sha256(out).hexdigest()} bytes {len(out)}")
print(f"predicted VR-1 export: sha256 {hashlib.sha256(EXPORT_PRED).hexdigest()} bytes {len(EXPORT_PRED)}")
