# W-F1 (RTL): counterexample to E5's informative accuracy bound. ISA review and release proposal

Status: **proposal**. The release would change informative text only. The normative `fixed48` arithmetic is
unchanged. Nothing was executed in the repository. The independent review used exact static arithmetic in a
scratch directory, outside every repository.

## 1. Source and the sentence at issue

- **Source.** `aix-rtl` (read-only) `origin/rtl-e8/closure` `d0a781d`, `docs/rtl-e8/e5-window-bound-derivation.md`:
  readings R-1 to R-5, results W-1 to W-8, and finding W-F1.
- **Sentence at issue.** The E5 row of §16 (main `153e077`, unchanged since E5) says:

  > Relative to E1's binary32 sums the result is within 0.5 ulp on same-magnitude data and bounded by
  > `2^-23 · 128 · max|A row| · max|B col|` in general (`tests/test_sim.py`); aix-rtl's `README.md` §3 lists the
  > measured errors. The RTL (aix-rtl's `rtl/mma_cell.sv`, `rtl/fp/fix_to_f32.sv`) is bit-exact to `fixed48`.

## 2. Normative arithmetic and informative accuracy statements in E5

| E5 sentence | Class |
|---|---|
| The accumulation format is implementation-defined within §9's tolerance | normative (a permission) |
| The simulator exposes `acc_mode` `"f32"` (E1's sequential binary32 sums) and `"fixed48"` | names the formats |
| The `fixed48` definition: window placement, A shift and truncation, B levels, exact level sums, `acc0 · 2^9 + acc1`, one RNE rounding to binary32 | **normative definition** |
| Sticky NaN/inf flags | **normative** |
| "Then, as E1, the mask and the previous accumulator are applied in binary32" | **normative** |
| "Relative to E1's binary32 sums … bounded by `2^-23 · 128 · …` in general (`tests/test_sim.py`)" | **informative accuracy statement**; it cites a measurement. **This sentence is wrong** |
| "The RTL … is bit-exact to `fixed48`" | informative claim about an implementation. It is not ISA arithmetic, and the ISA does not establish it |

The normative arithmetic determines y completely. §9's normative accuracy requirement is the whole-kernel tolerance
(≤ 2⁻⁷ × row max), not E5's bound. **Correcting the informative sentence changes no result, no tolerance, no metadata
and no encoding.** A fixed-string search of `01f24a3` found the bound's text only in the E5 row (positive
control: that hit).

## 3. Independent review of the construction (non-author of the RTL record and of this proposal)

**Readings.**
- R-1 to R-5 are the only reasonable readings of E5's words.
- The rejected alternative for R-4 is truncating the product rather than the A significand. It conflicts with the
  22-binade cutoff (22 = 15 + 7 is an A-only quantity).
- Reading "more than 22" as d ≥ 22 would make the counterexample worse, about 3.97×.
- The tcta reference simulator (`sim/tcta/machine.py`, `701d777`) agrees with every reading in code. One comment on
  `FIX_B_LEVELS` disagrees and is cosmetic.

**W-6, recomputed exactly.**
- Construction: K = 128; B column constant 2^(eb_max−127); a₀ = 2^(ea_max−127); a_k with m = 255 at
  ea_max − 22 for k = 1 to 127.
- All operands are legal normal BF16, and K meets E6. It is a plain `MMA` with no accumulation.
- Unit u = 2⁻²⁴ A* B*. E5's bound is 256 u.

| Quantity | Value |
|---|---|
| exact S | 2²⁴ + 1012.03125 u |
| `fixed48` y | 2²⁴ + 508 u (exactly representable) |
| E1 sequential sum | 2²⁴ + 1016 u |
| **y − E1** | **−508 u = 1.984 × E5's bound** |
| y − S | −504.03 u = 0.984 · 2⁻¹⁵ A* B* |

- The same figures hold at four exponent placements: (127, 127), (100, 140), (60, 190) and (90, 60).
- Against reverse, pairwise and 16-lane-tree binary32 orders the excess is 1.97× to 1.98×. **The failure does not
  depend on the summation order.**

**Second failure, NT-1.** This case has no truncation at all.
- A is 128 × 1.0. B is 64 × 255/128, then 64 × 255 · 2⁻¹⁸. The second group has d_B = 11: level 1, exact.
- `fixed48` is exact.
- E1's sequential sum drifts by a tie-to-even at each step and ends **8.03× E5's bound** from it.
- Reverse or tree orders are exact here. So the bound also fails because of the reference it chose: E1's own rounding.

**W-5 (bound against the exact sum).**
- Statement: |S̃ − S| < (2⁻¹⁵ + 2⁻¹⁸) · A* B* for K ≤ 128, plus at most 2⁻²⁴ |S̃| for the final rounding in
  the normal range.
- It was re-derived and is **correct**. It held on 1500 exact random cases.
- W-6 reaches 0.875 of it.
- The subnormal output range has only the absolute rounding term 2⁻¹⁵⁰ and was not stress-tested.

**The cited evidence.**
- `tests/test_sim.py` is in tcta, not aix-isa.
- Its test `test_fixed48_accumulation_accuracy_and_specials` compares with the **exact** product, not with E1.
- It uses Gaussian and softmax-like data only.
- On W-6 its own assertion fails, at 1.96×.

So E5's sentence misdescribes its evidence, both in the reference it compares with and in the scale of the bound.

**Verdict: W-F1 confirmed.** E5's informative bound is false as a general statement under every reasonable reading.
The "0.5 ulp on same-magnitude data" clause holds trivially if all exponents are equal, and is vague otherwise.

## 4. Proposed release (separate from E14; next erratum number at application, at least E15)

Choose one option for the informative sentence. All four are informative text only.

| Option | Text (sketch) |
|---|---|
| **O-1 + O-2 (recommended)** | "Against the exact sum Σ a·b, for K ≤ 128, `|y − Σ a·b| ≤ (2^-15 + 2^-18) · max\|A row\| · max\|B col\| + 2^-24 · \|y\|` in the normal range, and y is the correctly rounded exact sum when no operand is truncated (every A operand within 15 binades and every B operand within 18 binades of its maximum). The bound is nearly attained. This is informative and derived from the definition. tcta `tests/test_sim.py` (`<commit>`) measured smaller errors on Gaussian and softmax-like data only." No statement relative to E1's sums |
| O-3 | add to O-1: both formats are within their own error of the exact sum. No direct `fixed48`-versus-E1 bound in max\|A\| · max\|B\| is stated, because E1's error depends on the order and the data (NT-1) |
| O-4 (minimal) | delete the bound clause; keep the pointer to the measured errors |
| (all options) | reword "The RTL … is bit-exact to `fixed48`" as "aix-rtl states that its RTL … implements `fixed48`. The ISA does not establish this." The ISA makes no RTL conformance claim |

**The release would contain:**
- the replacement of the E5 informative sentence, as a new §16 row, with E5's row kept as the record;
- a revision line;
- `specification_revision` in the metadata, and nothing else in the metadata;
- one static test asserting the new sentence and the absence of the old bound;
- its own non-author review and a bounded validation of four executions: export delta, `make test`, `make check-gen`
  and view identity.

**Unchanged:**
- the `fixed48` definition;
- E1, E6 and §9's tolerance;
- the encoding;
- the RTL's qualification items, which are the RTL owner's: Q-5, and AD-3 as reviewed.

**Owner decision needed:** the option, and whether this rides with NF-1's optional informative note (NF-R2) in
one editorial erratum or stays separate.

## 5. Not covered

- **W-8**, the sign of an exact-zero `fixed48` result, is a separate open reading. It is not reviewed here and not
  decided.
- No tolerance for `online_softmax_v1` follows from this review.
