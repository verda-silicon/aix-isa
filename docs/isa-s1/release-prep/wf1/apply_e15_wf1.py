"""E15 (W-F1) candidate application, revision 2 (answers review WRV-1 to WRV-6): an informative correction of E5's accuracy statement, on main 153e077 (v0.1.0-E14).

Run once from the repository root. It fails closed: every replaced text must occur exactly once, and every input must have its
expected SHA-256. It writes the specification, isa_semantics.json (specification_revision only) and the two test files.
It imports nothing from aix_isa. It does not regenerate the draft export (VR-1 of the separate validation does).

It changes no normative text: the E5 row of §16 stays byte-identical (asserted), and the fixed48 definition, E1, E6 and §9's
tolerance are untouched. The new §9 bullet is marked informative.
"""
import hashlib
import json

BASE = {
    "spec/aix-isa-v0.1.md": "bccfc180758e70341f7dfb870f0e036afed97564cd112a7c710538d87d3db8c9",
    "python/aix_isa/data/isa_semantics.json": "8502cdc56299949eddc06b1c0e0752e7c8f74cf67438e12011f4a4b3a6f7baf1",
    "tests/test_s1c_semantics.py": "839b748c6cc344faba77ca0066dddc1b9f40059f1f57cfe7aaf9f76b090732c6",
    "tests/test_s1c_spec_consistency.py": "249e94420574564124218233aa1088c961e11075dcd220200e1de5e941ada555",
}
DATE = "2026-12-20"  # the UTC date of the application commit; reset (and re-reviewed) if applied later
E5_ROW_SHA = "607b7aa58e373f35f938a4911e634d04dddf93ea9b3d469357a41b95f9aca01e"  # the "| E5 |" line, no newline
E14_SPAN_SHA = "f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987"  # §10.1-§10.5, H-4 controlled


def read(p):
    b = open(p, "rb").read()
    assert hashlib.sha256(b).hexdigest() == BASE[p], p
    return b.decode("utf-8")


def rep(text, old, new, what):
    assert text.count(old) == 1, (what, text.count(old))
    return text.replace(old, new)


def e5_row(s):
    rows = [l for l in s.split("\n") if l.startswith("| E5 |")]
    assert len(rows) == 1
    return hashlib.sha256(rows[0].encode("utf-8")).hexdigest()


def e14_span(s):
    a = s.index("### 10.1 Scope (erratum E14)")
    return hashlib.sha256(s[a:s.index("\n---", a)].encode("utf-8")).hexdigest()


# ------------------------------------------------------------------ specification
p = "spec/aix-isa-v0.1.md"
s = read(p)
assert e5_row(s) == E5_ROW_SHA and e14_span(s) == E14_SPAN_SHA

E14_TAIL = ("E14 changes no instruction, opcode, field, token edge, fault code, status-word field or binary encoding.\n")
s = rep(s, E14_TAIL, E14_TAIL + "\n" +
        f"Specification revision: **v0.1.0-E15** ({DATE}): erratum E15 (informative correction of the accuracy statement "
        "of E5; §9 new informative bullet) applied on top of v0.1.0-E14. Revision v0.1.0-E14 is the specification at "
        "commit `153e077` and keeps its meaning. E15 changes no normative text, no numerical result, no instruction, "
        "opcode, field, token edge, fault code or binary encoding.\n", "revision line")

MMA = ("whose result rounds once to binary32; both must meet the conformance tolerance below, and the simulator exposes "
       "both.\n")
FIX = (
    "- *`fixed48` accuracy (informative; erratum E15).* This bullet states no requirement and changes no result: the "
    "`fixed48` result is defined by E5 alone. It concerns `acc_mode = \"fixed48\"`. It supersedes the accuracy sentence of E5 (\"Relative to E1's binary32 "
    "sums …\"), which is kept in §16 as the record. For one output element `(i, j)` of an `MMA` with 1 ≤ K ≤ 128 "
    "(E6) whose operands are all finite, let:\n"
    "  - S be the exact dot product Σ_k a[i, k] · b[k, j], a real number;\n"
    "  - S̃ be the pre-conversion `fixed48` sum `(acc0 · 2^9 + acc1) · 2^(ea_max + eb_max − 301)` of E5, before it is "
    "rounded;\n"
    "  - y = RNE₃₂(S̃) be the final rounded binary32 result, before the mask and the previous accumulator are applied;\n"
    "  - A* and B* be the largest magnitudes among the A operands and the B operands from which E5 takes `ea_max(i)` "
    "and `eb_max(j)` (for an `MMA` that reads only the K valid columns, A* = max_k |a[i, k]| and B* = max_k "
    "|b[k, j]|).\n"
    "\n"
    "  Then:\n"
    "  - **Exact sum.** S̃ = S when every non-zero A operand is at most 15 binades and every non-zero B operand at most "
    "18 binades below `ea_max(i)` and `eb_max(j)` respectively (`ea_max − ea ≤ 15`, `eb_max − eb ≤ 18`, exponents counted as in E5). y is then S "
    "rounded once to binary32. A zero operand contributes exactly 0, so S̃ = S = 0 when A* = 0 or B* = 0.\n"
    "  - **Truncation bound (pre-conversion sum).** In general |S̃ − S| ≤ (2^-15 + 2^-18) · A* · B*. This bounds S̃, "
    "not y. It is close to the worst case: an example with K = 128 reaches about 0.875 of it.\n"
    "  - **Final rounded result.** If |S̃| < 2^128 − 2^103, y is finite and |y − S̃| ≤ 2^-24 · |S̃| when |S̃| ≥ "
    "2^-126, and |y − S̃| ≤ 2^-150 when |S̃| < 2^-126 (subnormal range). Hence |y − S| ≤ (2^-15 + 2^-18) · A* · B* "
    "+ max(2^-24 · |S̃|, 2^-150). If |S̃| ≥ 2^128 − 2^103, y is ±∞ (E5) and no bound applies.\n"
    "  - **Excluded:** NaN or infinite operands, whose result E5's sticky rules decide; the sign of a zero y; the "
    "binary32 application of the mask and the previous accumulator (E1, E5), which rounds again; K outside 1 to 128.\n"
    "  - **E1's `f32` result.** No bound of the `fixed48` result relative to E1's binary32 sequential sums is stated. "
    "Each format has its own error against S, and E1's depends on the order of the products and on the data.\n"
    "  - **Historical measurements** (provenance only, not a bound). Both sources are in tcta at commit `701d777`:\n"
    "    - `rtl/README.md` §3 (the section E5 cites as \"aix-rtl's `README.md` §3\"; added in tcta `0d2735f`) reports "
    "errors measured against E1's sequential binary32 sums on 64 × 128 × 128 products: Gaussian data at most 0.5 ulp; "
    "an outlier row or column 0.5 ulp; A spanning 2^±20 mean 216 ulp; softmax · V mean 52 ulp; a cancelling row "
    "`[1e8, −1e8, 1, 1, 3e-5] · 1` gives 0 where binary32 gives 2.00003; specials, subnormal and overflow results "
    "identical. It attributes them to `tests/test_sim.py`, which does not compute these figures, so their workload is "
    "known only as that section states it.\n"
    "    - `tests/test_sim.py`, `test_fixed48_accumulation_accuracy_and_specials`, draws random data from the module's "
    "`default_rng(0)` generator, which earlier tests of the module also draw from. Against the float64 product of the "
    "BF16 operands it asserts: within 0.5 ulp on Gaussian data (64 × 128 by 128 × 128), and within 2^-23 · 128 · A* · "
    "B* + 2^-24 · |S| + 10^-30 on softmax-like A data. Against E1's sequential sums it asserts a maximum error no "
    "larger than E1's on the same Gaussian data, and identical results on a set of special and extreme values.\n"
    "    - These figures hold for those data only.\n"
    "  - **Implementation claim.** tcta's `rtl/README.md` §3 and aix-rtl state that the RTL `MMA` array (`rtl/mma_cell.sv`, "
    "`rtl/fp/fix_to_f32.sv`) computes `fixed48` bit-exactly. This specification does not establish that claim.\n")
s = rep(s, MMA, MMA + FIX, "§9 informative bullet")

s = rep(s, "E14 defines v0.1.0-E14. New errata start at E15.",
        "E14 defines v0.1.0-E14, E15 defines v0.1.0-E15. New errata start at E16.", "numbering note")

i = s.index("| E14 | 2026-12-20 |")
j = s.index("\n", i)
ROW = (f"| E15 | {DATE} | informative correction (§9, new informative bullet; E5's accuracy sentence superseded). No "
       "normative text, numerical result, instruction, opcode, field, token edge, fault code or encoding change | Under "
       "v0.1.0-E14 and earlier, E5 stated informatively that the `fixed48` result is, relative to E1's binary32 sums, "
       "\"bounded by `2^-23 · 128 · max|A row| · max|B col|` in general\". That statement is false. A legal `MMA` with "
       "K = 128 exceeds it by a factor of about 1.98, and cases with no truncation exceed it by a factor of 8 or more, "
       "because of E1's own rounding (example: A = 128 × 1.0, B = 64 × 255/128 then 64 × 255 · 2^-18). It is **superseded**. E5's row is kept unchanged as the record. The `fixed48` definition, E1, "
       "E6 and §9's conformance tolerance are unchanged. The new §9 bullet separates the exact dot product, the "
       "pre-conversion `fixed48` sum, the rounded binary32 result and E1's `f32` result. It gives the exact-sum "
       "condition and the truncation bound (2^-15 + 2^-18) · A* · B* on the pre-conversion sum, then the conversion "
       "rounding (normal and subnormal ranges) and the overflow exclusion. It states no bound relative to E1. It keeps "
       "the historical measurements with their data, baseline and provenance (E5's \"aix-rtl's `README.md` §3\" "
       "is tcta `701d777` `rtl/README.md` §3, whose figures are against E1's sums), and records RTL bit-exactness as an implementation claim. Raised by the RTL owner as W-F1 (`aix-rtl` "
       "`docs/rtl-e8/e5-window-bound-derivation.md`). Decision record: `docs/isa-s1/release-prep/wf1/E15-candidate.md`. |")
s = s[:j + 1] + ROW + "\n" + s[j + 1:]

assert e5_row(s) == E5_ROW_SHA and e14_span(s) == E14_SPAN_SHA  # E5 record and the H-4 span untouched
open(p, "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ metadata: the revision only
p = "python/aix_isa/data/isa_semantics.json"
sem = json.loads(read(p))
assert sem["specification_revision"] == "v0.1.0-E14"
sem["specification_revision"] = "v0.1.0-E15"
open(p, "w", encoding="utf-8").write(json.dumps(sem, indent=1, ensure_ascii=False) + "\n")

# ------------------------------------------------------------------ tests
p = "tests/test_s1c_semantics.py"
t = read(p)
t = rep(t, '    assert doc["specification_revision"] == "v0.1.0-E14"                           # E14 (E-RR): revision only',
        '    assert doc["specification_revision"] == "v0.1.0-E15"                           # E15 (W-F1): revision only', "TC-1")
open(p, "w", encoding="utf-8").write(t)

p = "tests/test_s1c_spec_consistency.py"
t = read(p).rstrip("\n") + '''


def test_e15_fixed48_accuracy_is_informative_and_e5_is_kept():                     # E15 (W-F1)
    import hashlib
    e5 = [l for l in SPEC.split("\\n") if l.startswith("| E5 |")]
    assert len(e5) == 1 and hashlib.sha256(e5[0].encode("utf-8")).hexdigest() == (
        "607b7aa58e373f35f938a4911e634d04dddf93ea9b3d469357a41b95f9aca01e")             # E5 record unchanged
    s9 = _section("## 9.")
    assert "- *`fixed48` accuracy (informative; erratum E15).* This bullet states no requirement and changes no result" in s9
    assert "It supersedes the accuracy sentence of E5" in s9
    for term in ("S be the exact dot product", "S̃ be the pre-conversion `fixed48` sum",
                 "y = RNE₃₂(S̃) be the final rounded binary32 result", "E1's `f32` result."):
        assert term in s9, term
    assert "In general |S̃ − S| ≤ (2^-15 + 2^-18) · A* · B*. This bounds S̃, not y." in s9
    assert "|y − S̃| ≤ 2^-150 when |S̃| < 2^-126 (subnormal range)" in s9
    assert "If |S̃| ≥ 2^128 − 2^103, y is ±∞ (E5) and no bound applies." in s9
    assert "No bound of the `fixed48` result relative to E1's binary32 sequential sums is stated." in s9
    assert "Both sources are in tcta at commit `701d777`" in s9                         # WRV-1
    assert "reports errors measured against E1's sequential binary32 sums" in s9
    assert "which does not compute these figures" in s9
    assert "Against the float64 product of the BF16 operands it asserts" in s9           # WRV-2
    assert "Against E1's sequential sums it asserts a maximum error no larger than E1's" in s9
    assert "These figures hold for those data only." in s9
    assert "This specification does not establish that claim." in s9
    assert "has no traceable content" not in SPEC
    assert "bounded by `2^-23 · 128" not in s9                                         # the superseded statement
    assert SPEC.count("bounded by `2^-23 · 128 · max|A row| · max|B col|` in general") == 2   # E5 record + E15 quote
    assert "| E15 | " in SPEC and "It is **superseded**." in SPEC
'''
open(p, "w", encoding="utf-8").write(t)
print("applied")
