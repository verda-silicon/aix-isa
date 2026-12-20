# Proposed erratum E10: SFU accuracy domain, `VEXP2` cutoff (M-8), fused forms, special values, maximum

> **Later (semantic errata closure):** superseded by the final wording `../closure/E10-final-wording.md` (R1, N1, Z1,
> NaN payload unspecified, no VEC-reductions bullet). This revision is kept as the record.

**Revision 2. This is a proposal for final wording review. It is not applied.** `spec/aix-isa-v0.1.md` is
unchanged, and nothing merges to main without review. Revision 1 is the text at `12555b5`. The changes are listed
in §0.

- **Numbering.** "E10" and "v0.1.0-E10" are provisional. They are assigned at acceptance, after E9, because §16
  says "New errata start at E10".
- **Base.** Specification revision v0.1.0-E9 (main `6783f6a`).
- **Direction.** The M-8 resolution direction was approved at the wording review of `12555b5`:
  - keep the `VEXP2` cutoff;
  - return exactly +0 in the cutoff domain;
  - exclude that domain from the 2-ulp guarantee;
  - add no `VRCP` cutoff;
  - do not extend the guarantee to arbitrary binary32 inputs.
- **Semantic-impact classification.** Each change is classified explicitly in §6. E10 is not editorial. It
  resolves contradiction M-8 and newly establishes the special-value and maximum semantics.
- **Unchanged.** No instruction, opcode, field, token edge, encoding or numerical default changes. No binary32
  accuracy bound is introduced.
- **Remaining choices.** Text in [square brackets] marks the remaining choices. Each is named in
  `option-mapping.md`.

## 0. Changes from revision 1

| # | Change | Why |
|---|---|---|
| R-1 | Metric A2 adopted. A1 is kept in the record only | It was preferred if its exact definition met the review requirements, and it does (§2.1) |
| R-2 | The reference is defined from the exact value of the function, [D-1: or from the correctly rounded binary64 result] | "The IEEE binary64 result" names no unique value for `exp2`, `log2` or `sigmoid`. IEEE 754 recommends correct rounding for them but does not require it (§2.1) |
| R-3 | Zero, subnormal, reference-overflow and exceptional cases made explicit | review requirement |
| R-4 | **Correction.** The §9.1 overflow rows (`VEXP2` x ≥ 128, `VRCP` \|1/x\| ≥ 2¹²⁸) are restricted to the BF16 input domain | revision 1 applied them to every finite binary32 input, which is a value statement outside the BF16 domain. For BF16 inputs the rows coincide exactly with reference overflow (§2.1) |
| R-5 | The cutoff covering every SFU input is recorded as the E9 text's own scope, not an extension | the E9 cutoff clause is not restricted to the BF16 domain |
| R-6 | Maximum: N1 and Z1 are written in, mapped from their definitions. The NaN payload is a separate decision, D-3 | preference for deterministic propagation and for +0. Do not assume a payload |
| R-7 | `VEXP2.SUM` reduces "the binary32 values the `VEXP2` step wrote into `t`, as stored" | review requirement |
| R-8 | §5 row-sum conditions updated against `aix-arch` `1c709d64` (`online_softmax_v1` r0, proposed). The finiteness finding is F-3 | review requirement. No positivity or finiteness claim from exp2(0), non-negativity and the cutoff alone |

## 1. Clauses replaced (kept verbatim in the historical record)

| Clause | v0.1.0-E9 text (preserved; it stays the meaning of revision v0.1.0-E9) |
|---|---|
| §9, SFU bullet | "SFU: `VEXP2`, `VRCP`, `VLOG2`, `VSIGMOID` within 2 ulp of the BF16 rounding of the IEEE double result over the BF16 input domain; `VEXP2` must return exactly 0 for inputs ≤ −127 and must not produce NaN for `−inf`." |
| §5.3, SFU row, semantics cell | "SFU ops; accuracy ≤ 2 ulp BF16 after convert. `VEXP2` optionally fuses `VSUB` (`VEXP2 t, vec` computes `exp2(t − vec[r])`) and `VROWSUM` (`VEXP2.SUM t, vec, dst`)." |
| §5.3, `VROWMAX`, `VMAX` rows | "Per-row max over valid cols." / "Row-broadcast elementwise; `VMAX` is the online-softmax `m_new = max(m_old, m_tile)`." |

**The M-8 contradiction, recorded unchanged.** Under the E9 text, take a `VEXP2` input x ∈ (−134, −127] that is a
BF16 value.
- The 2-ulp clause requires a result within 2 BF16 ulp of the BF16 rounding of 2ˣ. That value is a non-zero BF16
  subnormal. At x = −127 it is 2⁻¹²⁷, which is 64 spacings of 2⁻¹³³ from 0.
- The cutoff clause requires exactly 0.

No result satisfies both. E9 states no precedence, and none is inferred. M-8 stays in the contradiction register
after resolution (`nc-decision-record.md` §3).

## 2. Proposed §9 SFU text (replaces the SFU bullet)

> - **SFU (erratum E10).** This bullet applies to `VEXP2`, `VRCP`, `VLOG2` and `VSIGMOID`.
>   - *SFU input.* The SFU input of an element is the binary32 value the function is applied to. That is the
>     element of `t`, or, in the fused forms of `VEXP2`, the difference §5.3 defines.
>   - *BF16 input domain.* An SFU input is in the BF16 input domain when it is a finite binary32 value whose 16
>     low-order bits are zero: a finite BF16 value, ±0 and subnormals included.
>   - *Reference value.* For an SFU input x in the BF16 input domain, ref(x) is
>     [**R1:** the exact real value f(x) of the function]
>     [**R2:** the correctly rounded IEEE binary64 value of f(x)],
>     rounded to BF16 to nearest, ties to even, with the exponent range of binary32. This rounding defines the
>     reference only. It states nothing about how any instruction rounds. ref(x) is infinite when that rounding
>     overflows, that is, when |f(x)| ≥ 2¹²⁸ − 2¹¹⁹.
>   - *Unit.* For a finite BF16 value r:
>     - ulp(r) = 2^(e−7) when 2^e ≤ |r| < 2^(e+1) with e ≥ −126;
>     - ulp(r) = 2⁻¹³³ when |r| < 2⁻¹²⁶, zero included.
>   - *Guarantee.* Let x be in the BF16 input domain and outside the `VEXP2` cutoff domain, with ref(x) finite.
>     Then the binary32 result y satisfies |bf16(y) − ref(x)| ≤ 2·ulp(ref(x)).
>     - bf16(y) is y rounded to BF16 to nearest, ties to even, for this measurement only.
>     - A NaN or infinite bf16(y) does not satisfy the bound.
>     - The sign of a zero result is not constrained by the bound.
>   - *`VEXP2` cutoff.* For every SFU input x ≤ −127, `VEXP2` returns +0.
>     - This includes −∞, and inputs outside the BF16 input domain.
>     - The guarantee does not apply in the cutoff domain.
>     - Consequently `VEXP2` never returns NaN for −∞.
>     - The cutoff belongs to `VEXP2` only. `VRCP`, `VLOG2` and `VSIGMOID` have no cutoff.
>   - *Special values.* The special values of `VEXP2` and `VRCP` are those of §9.1.
>   - *Not covered.* v0.1 states no accuracy and no result for:
>     - an SFU input outside the BF16 input domain, except the cutoff and the rows of §9.1 that name such
>       inputs;
>     - an input for which ref(x) is infinite or f(x) is undefined, except as §9.1 states;
>     - `VLOG2` and `VSIGMOID` beyond the guarantee.
>
>     A numerical realization profile may state more. Such a statement is not an ISA guarantee.

**Proposed §9.1: special values of `VEXP2` and `VRCP` (NC-3, new).** "A NaN" means a NaN whose sign, quietness and
payload are as decision D-3 states (`option-mapping.md`). Revision 2 does not assume any payload or canonical form.

| Function | SFU input | Result |
|---|---|---|
| `VEXP2` | NaN | a NaN |
| `VEXP2` | +∞ | +∞ |
| `VEXP2` | x in the BF16 input domain with x ≥ 128 | +∞ |
| `VEXP2` | x ≤ −127, −∞ included, any SFU input | +0 (cutoff) |
| `VRCP` | +0 / −0 | +∞ / −∞ |
| `VRCP` | +∞ / −∞ | +0 / −0 |
| `VRCP` | NaN | a NaN |
| `VRCP` | x in the BF16 input domain with 0 < \|x\| ≤ 2⁻¹²⁸ | ∞ with the sign of x |

The inputs ±0, ±∞ and NaN are BF16 values. Every row therefore concerns BF16-representable inputs, except the
cutoff row, whose wider scope is the E9 text's own.

### 2.1 Review of the A2 definition (requirements of the wording review)

| Case | A2 as worded | Assessment |
|---|---|---|
| Finite BF16 inputs, normal reference | bound 2·ulp(ref). At a binade boundary, ref = 2^e, the unit is the upper binade's, so up to four BF16 values below ref are admitted. Example: `VEXP2(±0)`, ref = 1, gives bf16(y) ∈ [1 − 2⁻⁶, 1 + 2⁻⁶] | stated, not changed. This is the closest reading of "2 ulp of the BF16 rounding", and it is the weakest reading, so nobody's status changes. An ordinal "two BF16 values" metric would be stricter at binade boundaries and is not proposed |
| Subnormal reference | unit 2⁻¹³³, absolute. For `VEXP2` outside the cutoff the only BF16 input with a subnormal reference is x = −126.5, where ref = 91·2⁻¹³³ (BF16 spacing in [64, 128) is 0.5). For `VRCP`, every finite \|x\| > 2¹²⁶ gives a subnormal reference, down to about 2⁻¹²⁸ at the BF16 maximum | defined. An implementation that flushes these results to zero fails the bound there, as it already did under E9 |
| Zero reference | ulp(0) = 2⁻¹³³, so \|bf16(y)\| ≤ 2⁻¹³². This occurs for `VLOG2(1)`, and for `VSIGMOID` at large negative x, where f(x) < 2⁻¹³⁴ | defined. The sign of the result is not constrained |
| Zero input | ±0 are in the domain. `VEXP2(±0)`: ref = 1. `VRCP(±0)`: §9.1 | defined |
| Reference overflow | **For BF16 inputs it coincides exactly with the §9.1 overflow rows.** `VEXP2`: the BF16 values below 128 are at most 127.5, and 2^127.5 < 2¹²⁸ − 2¹¹⁹ ≤ 2¹²⁸, so ref(x) is infinite exactly when x ≥ 128. `VRCP`: 2⁻¹²⁸ = 32·2⁻¹³³ is BF16, and the next BF16 magnitude is 33·2⁻¹³³ > 1/(2¹²⁸ − 2¹¹⁹), so ref(x) is infinite exactly when 0 < \|x\| ≤ 2⁻¹²⁸ | no gap between the guarantee and §9.1 for BF16 inputs. Revision 1's wording for binary32 inputs is withdrawn (R-4) |
| Exceptional values | NaN, ±∞ and undefined f(x) (`VLOG2` of a negative value): only §9.1 rows apply. `VLOG2` and `VSIGMOID` specials are not covered | defined as "not covered", not as a bound |
| Tie rule of the reference (R1) | **Under R1 no tie can occur.** f(x) would have to equal a BF16 midpoint, which is a dyadic rational. For a BF16 input x: 2ˣ is an integer power of two when x is an integer, and irrational otherwise (x = p/q in lowest terms with q > 1 makes 2^(p/q) irrational); 1/x is dyadic only when \|x\| is a power of two, and then it is exact. `VLOG2` behaves the same way. `VSIGMOID` was not analysed | "ties to even" is kept for definiteness. Under R1 it is never exercised for `VEXP2` and `VRCP`. Under R2 a binary64 value can land on a midpoint, which is a double rounding |
| Relation to execution rounding | the RNE in ref and in bf16(·) defines a measurement | **states no rounding of any instruction** (not `VCVT`, not VEC arithmetic, not dequant) |

**Result.** A2 satisfies the requirements with the wording above. The one remaining metric decision is **D-1, the
reference basis**: R1 (recommended) or R2. It matters only near BF16 midpoints, where the two differ by at most one
BF16 ulp of the reference.

## 3. Proposed §5.3 text

**SFU row (`VEXP2 t` / `VRCP t` / `VLOG2 t` / `VSIGMOID t`, t ∈ ACC/VEC in place).** Semantics cell:

> SFU ops, applied to each element of the valid region of `t`. Accuracy and special values are as §9 (E10).
>
> **Fused subtraction.** In `VEXP2 t, vec`, the SFU input of each element is the binary32 value that `VSUB t, vec`
> would produce for that element, its rounding included. `VEXP2` is applied to that input, and the §9 cutoff and
> guarantee apply to it.
>
> **Fused row sum.** `VEXP2.SUM t, vec, dst` (and `VEXP2.SUM t, dst` without `vec`) first performs `VEXP2 t, vec`
> (or `VEXP2 t`).
> - It then writes to `dst`, for each row r, the sum over the valid columns of row r of the binary32 values that
>   this `VEXP2` step wrote into `t`, as stored in `t`. That is after the cutoff. No wider or unrounded
>   intermediate value is summed.
> - The additions are as `VROWSUM` defines them (§5.3, §9 "VEC reductions"), whichever scratchpad holds `t`.
> - `dst` is as §6.6 defines (E11, OD-3). It is neither `t` nor `vec`, and it holds binary32 values.

The reference to §6.6 is E10's only dependency on E11. If E11 is not accepted, the `dst` domain stays open (OD-3)
and the reference is dropped.

**`VROWMAX` and `VMAX` rows (NC-6).** The added text is marked. The existing text is kept.

> `VROWMAX dst, src` … Per-row max over valid cols. *For non-NaN elements the result is the largest element, with
> −∞ below and +∞ above every finite value. Ties between +0 and −0 give +0 (E6); a row of −0 only gives −0. If any
> element is a NaN, the result is a NaN (E10, N1; NaN as D-3).*
>
> `VMAX src, vec` … *For each element, max(src, vec[r]) (or max(src, imm)). For non-NaN operands it is the larger
> operand, ordered as for `VROWMAX`. If one operand is +0 and the other −0, the result is +0; two −0 operands give
> −0 (E10, Z1: an explicit ruling for `VMAX`, not derived from E6). If either operand is a NaN, the result is a NaN
> (E10, N1; NaN as D-3).*

**Mapping, from the definitions and not from the labels.**
- **"Deterministic NaN propagation" is N1.** N1 says that a NaN in any element makes the result a NaN.
  Revision 1's N2 returned the largest non-NaN element, which suppresses the NaN and is not propagation. N1
  decides only that the result is a NaN. It does not decide which NaN. That is D-3.
- **"+0 over −0 for `VMAX` ties" is Z1.** Z1 returns +0 for the pair {+0, −0}. Z2 left the tie unspecified.
- Read pairwise, N1 with Z1 matches the IEEE 754-2019 `maximum` operation (§9.6): NaN propagating, with −0 < +0.
  That operation also yields a quiet NaN. This correspondence is a reading aid for the reviewer to confirm, not a
  normative reference.
- **Feasibility stays open (RF-6).** The `aix-rtl` `7ddd252` comments disagree on the tie: `vec_unit.sv`
  `max_from_diff` says "+0", and `f32_misc.sv` says "the first operand" [T]. The RTL canonicalizes a NaN to
  `0x7fc00000` [T], while the reference simulator uses `np.maximum` [T]. None of this is a basis.

## 4. Proposed §9 bullet "VEC reductions" (placeholder; owned by the architecture owner)

> - **VEC reductions (E10).** The order and the rounding of the additions in `VROWSUM` and `VEXP2.SUM` are
>   [**pending the architecture decision on NC-5 (AP-3; `aix-arch` FAD-7, proposed in r0, not decided)**: either
>   "as E1, normative", or "a deterministic order fixed for a given configuration, each addition binary32 round to
>   nearest even; E1 names the reference order"]. Until that decision v0.1 states neither.

The ISA owner does not decide this text. FAD-7 proposes the second form as a *profile requirement* of
`online_softmax_v1`. Adopting it as ISA text would be a separate ISA decision with the compatibility assessment of
`architecture-r0-review.md` §3. If NC-5 is still open when E10 is accepted, E10 is accepted without this bullet.

## 5. Facts for bounded full-tile FlashAttention, separated from broader semantics

| Needed by M2-B-0 | E10 provides | Still open, outside E10 |
|---|---|---|
| SFU input of the fused form | yes (§3) | the rounding of `VSUB` itself: NC-7, a profile requirement in r0 (FAD-5) |
| Cutoff on that input; +0 | yes | — |
| Which accuracy guarantee applies | only to BF16-domain inputs. M2-B-0's scores, differences and row sums are generally outside it | binary32 SFU properties are profile fields (r0 NPF-7 to NPF-9) |
| Values the row sum adds | yes: the binary32 values written to `t` | order and rounding (NC-5) |
| Row-sum destination | by reference to E11 §6.6 | — |
| `VRCP` specials; `VEXP2` overflow and NaN (BF16 inputs) | yes (§9.1) | NaN payload (D-3) |
| Maximum, non-NaN | stated | — |
| Maximum, NaN | N1 | excluded in M2-B-0 by a runtime precondition (r0 OSV-4) |
| `VMAX` ±0 tie | Z1 | **not** excludable by precondition, because zeros occur in finite data |

**Row sum: a conditional statement, not a claim.** No positivity and no finiteness of `l` follows from an exact
exp2(0), non-negative outputs and the cutoff alone. Those three cover only C3, C4 and part of C2 below. Each
condition is listed with its source, which is the ISA, the architecture contract (r0, *proposed, not in force*),
or a runtime precondition.

| # | Condition | Source and status |
|---|---|---|
| C1 | The fused input is the `VSUB` result | **ISA**, E10 §3 (proposed) |
| C2 | fl(m − m) = +0 for finite m, and fl(x − m) ≤ 0 for x ≤ m | needs the VEC subtraction to be IEEE binary32 with RNE. **Contract**: r0 FAD-5/NPF-4. Not ISA |
| C3 | exp2(±0) is positive | **ISA** under A2: ±0 is a BF16-domain input, so bf16(y) ≥ 1 − 2⁻⁶. Exactly 1 is only the **contract** (r0 NPF-8) |
| C4 | Every other exp2 term is ≥ +0, not NaN, and finite | inputs ≤ 0 outside the BF16 domain. **Contract** only (r0 NPF-8) |
| C5 | The reduction of non-negative terms is ≥ its largest term | needs each addition to be binary32 RNE (monotone). **Contract** (r0 NPF-6). Not ISA (NC-5) |
| C6 | m is the largest element and is an element of the row (non-NaN selection); the `VMAX` m_new ≥ m | **ISA**, E10 §3 (proposed), for non-NaN operands. That no NaN occurs is C7 |
| C7 | No NaN and no +∞ in S′; block 0 of each row has a finite element | **runtime precondition** (r0 OSV-4). Not established by shapes, by the compiler or by any profile |
| C8 | A finite upper bound for `l` | **contract plus a further premise.** r0 §4.3 bounds `l` by 128·n·(1 + e). That omits the compounding of the rescale: α can exceed 1 by up to e when the maximum changes. The bound is of order 128·(1 + e)·((1 + e)ⁿ − 1)/e, before rounding. The definition of e (relative or absolute deviation) is also not stated. Finding **F-3** to the architecture owner |

**Conclusion.**
- If r0 is accepted, C1 to C7 together give **l ≥ 1** at every step. That is a guarantee of the architecture
  contract (r0 OSV-9), derived in r0 §4.3, **not an ISA guarantee**.
- **Finiteness** additionally needs the C8 premise, stated against the maximum n.
- Until then, no document in this package says that the row sum is non-zero or finite.

## 6. Normative impact (semantic-impact classification)

| Change | Class | Who could become non-conformant | Note |
|---|---|---|---|
| Cutoff domain excluded from the guarantee | **resolves a contradiction** | nobody: under E9 no result satisfied both clauses | M-8 |
| Cutoff result is **+0** | **newly established** | an implementation that returns −0 for x ≤ −127 | TCTA sim and `aix-rtl` `7ddd252` return +0: evidence, not basis |
| Cutoff applies to every SFU input ≤ −127, the fused input included | **clarification** of E9's "inputs" | an implementation that applies the cutoff to `t` before subtracting | follows from C1. Not an accuracy extension (R-5) |
| Reference value: exact value (R1) or correctly rounded binary64 (R2), rounded to nearest even | **clarification** of "the BF16 rounding of the IEEE double result" | under R1, at most implementations at the margin of a BF16 midpoint of a binary64 value | defines a measurement, not an instruction's rounding |
| Metric A2 | **clarification** of "within 2 ulp … after convert" | nobody. It is the weakest reading. A1 would have excluded results between 2 and about 2.5 ulp | — |
| Unit; subnormal, zero and overflow cases | **clarification** | nobody | — |
| BF16 input domain defined; outside it nothing is stated | **clarification** | nobody | **no extension to binary32** |
| §9.1 special values (overflow rows only on BF16 inputs) | **newly established** | an implementation with other special results | NC-3; feasibility RF-3 |
| `VEXP2.SUM` sums the binary32 values written to `t` | **clarification** of "fuses `VROWSUM`" | an implementation that sums internal or wider values | RF-5 |
| Maximum: N1 (NaN propagates) | **newly established** | an implementation that suppresses NaN in `VROWMAX`/`VMAX` | payload D-3; RF-6 |
| `VMAX` ±0 tie: Z1 (+0) | **newly established** for `VMAX` | an implementation that returns −0 or the first operand on a tie | `VROWMAX` is unchanged (E6); RF-6 |
| Encoding, edges, defaults | none | — | encoding version 1, `ISA_VERSION` 0.1.0 |

**Metadata after acceptance (not done now).** In `isa_semantics.json`:
- the `VEXP2.SUM` `dst` domain would move from OD-3 to established, through E11;
- the `vec` operand roles would gain the E10 basis.

Numerics stay referenced, not represented, under the S1-c rule. The follow-up goes through the S1-c route after
S1-c acceptance.

## 7. Proposed §16 row (for acceptance)

> | E10 | (date of acceptance) | semantic clarification resolving contradiction M-8 (§5.3, §9; new §9.1). No instruction, opcode, field, edge or encoding change | §9's `VEXP2` cutoff (inputs ≤ −127) and its 2-ulp guarantee could not both hold for BF16 inputs in (−134, −127] (M-8). The cutoff is kept, applies to every SFU input ≤ −127, and returns +0. The guarantee is excluded from the cutoff domain and is otherwise unchanged in scope: it applies to SFU inputs in the BF16 input domain, now defined, as \|bf16(y) − ref(x)\| ≤ 2 ulp(ref(x)), with ref(x) the round-to-nearest-even BF16 rounding of [the exact value / the correctly rounded binary64 value] and the unit defined for normal, subnormal and zero references. The rounding defines the reference only. No accuracy is stated for other binary32 inputs. The fused `VEXP2 t, vec` applies the function to the `VSUB` result. `VEXP2.SUM` sums the binary32 values it wrote. Special values of `VEXP2`/`VRCP` are stated (§9.1). `VROWMAX`/`VMAX` propagate NaN, and a `VMAX` tie between +0 and −0 gives +0. The E9 text is the specification at (E9 commit) and keeps its meaning. |
