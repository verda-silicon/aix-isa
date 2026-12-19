# Proposed erratum E10: SFU accuracy domain, `VEXP2` cutoff (M-8), fused forms, special values, maximum

**Status.** This is a proposal for normative wording review. It is **not applied**: `spec/aix-isa-v0.1.md` is
unchanged, and no merge to main happens without review.

- **Numbering.** "E10" and "v0.1.0-E10" are provisional. They are assigned at acceptance, after E9, because §16
  says "New errata start at E10".
- **Base.** Specification revision v0.1.0-E9 (main `6783f6a`).
- **Source of the direction.** The ISA owner's acceptance of `../fa-numerical-interface-assessment.md` and of M-8.
- **Kind.** E10 is a *semantic clarification that resolves contradiction M-8*. It also newly establishes
  special-value and maximum semantics. **It is not editorial.** Its impact is listed in §6.
- **Unchanged.** No instruction, opcode, field, token edge, encoding or numerical default changes. No new
  binary32 accuracy bound is introduced.
- **Bracketed text.** Text in [square brackets] marks alternatives that the reviewer chooses between.

## 1. Clauses replaced (kept verbatim in the historical record)

| Clause | v0.1.0-E9 text (preserved; it stays the meaning of revision v0.1.0-E9) |
|---|---|
| §9, SFU bullet | "SFU: `VEXP2`, `VRCP`, `VLOG2`, `VSIGMOID` within 2 ulp of the BF16 rounding of the IEEE double result over the BF16 input domain; `VEXP2` must return exactly 0 for inputs ≤ −127 and must not produce NaN for `−inf`." |
| §5.3, SFU row, semantics cell | "SFU ops; accuracy ≤ 2 ulp BF16 after convert. `VEXP2` optionally fuses `VSUB` (`VEXP2 t, vec` computes `exp2(t − vec[r])`) and `VROWSUM` (`VEXP2.SUM t, vec, dst`)." |
| §5.3, `VROWMAX`, `VMAX` rows | "Per-row max over valid cols." / "Row-broadcast elementwise; `VMAX` is the online-softmax `m_new = max(m_old, m_tile)`." |

**The M-8 contradiction, recorded.** Under the E9 text, take a `VEXP2` input x ∈ (−134, −127] that is a BF16
value.

- The 2-ulp clause requires a result within 2 BF16 ulp of the BF16 rounding of 2ˣ. That value is a non-zero BF16
  subnormal. At x = −127 it is 2⁻¹²⁷, which is 64 spacings of 2⁻¹³³ from 0.
- The cutoff clause requires exactly 0.

No result satisfies both. E9 states no precedence, and none is inferred.

## 2. Proposed §9 SFU text (replaces the SFU bullet)

> - **SFU (erratum E10).** This bullet applies to `VEXP2`, `VRCP`, `VLOG2` and `VSIGMOID`.
>   - *SFU input.* The SFU input of an element is the binary32 value the function is applied to. That is the
>     element of `t`, or, in the fused forms of `VEXP2`, the difference §5.3 defines.
>   - *BF16 input domain.* An SFU input is in the BF16 input domain when it is a finite binary32 value whose 16
>     low-order bits are zero. In other words, it is a finite BF16 value, including ±0 and subnormals.
>   - *Reference value.* For an SFU input x, ref(x) is the IEEE binary64 result of the function at x, rounded to
>     BF16 with round-to-nearest-even. This rounding defines the reference only. It states nothing about how any
>     instruction rounds its result.
>   - *Unit.* For a finite BF16 value r, ulp(r) = 2^(e−7) when 2^e ≤ |r| < 2^(e+1) with e ≥ −126, and
>     ulp(r) = 2⁻¹³³ when |r| < 2⁻¹²⁶ (zero included).
>   - *Guarantee.* Let x be in the BF16 input domain, outside the `VEXP2` cutoff domain, with ref(x) finite. Then
>     the binary32 result y satisfies
>     [**A2, recommended:** |bf16(y) − ref(x)| ≤ 2·ulp(ref(x)), where bf16(y) is y rounded to BF16 with
>     round-to-nearest-even for this measurement only]
>     [**A1:** |y − ref(x)| ≤ 2·ulp(ref(x))].
>   - *`VEXP2` cutoff.* For every SFU input x ≤ −127, `VEXP2` returns +0. This includes −∞, and inputs outside
>     the BF16 input domain. The guarantee does not apply in the cutoff domain. Consequently `VEXP2` never returns
>     NaN for −∞. The cutoff belongs to `VEXP2` only. `VRCP`, `VLOG2` and `VSIGMOID` have no cutoff.
>   - *Special values.* The special values of `VEXP2` and `VRCP` are those of §9.1.
>   - *Not covered.* v0.1 states no accuracy for:
>     - an SFU input outside the BF16 input domain (in particular a binary32 value whose low-order bits are not
>       all zero);
>     - an input for which ref(x) is infinite or NaN;
>     - a special value not listed in §9.1;
>     - `VLOG2` and `VSIGMOID` beyond the guarantee.
>
>     The result there is not specified by v0.1. A numerical realization profile may state more; such a statement
>     is not an ISA guarantee.

**Proposed §9.1: special values of `VEXP2` and `VRCP` (NC-3, new).** In every row "NaN" means a quiet NaN; its
payload is not specified.

| Function | SFU input | Result |
|---|---|---|
| `VEXP2` | NaN | NaN |
| `VEXP2` | +∞, or finite x ≥ 128 | +∞ |
| `VEXP2` | x ≤ −127, −∞ included | +0 (cutoff) |
| `VRCP` | +0 / −0 | +∞ / −∞ |
| `VRCP` | +∞ / −∞ | +0 / −0 |
| `VRCP` | NaN | NaN |
| `VRCP` | finite x with \|1/x\| ≥ 2¹²⁸ (computed exactly) | ∞ with the sign of x |

## 3. Proposed §5.3 text

**SFU row (`VEXP2 t` / `VRCP t` / `VLOG2 t` / `VSIGMOID t`, t ∈ ACC/VEC in place).** Semantics cell:

> SFU ops, applied to each element of `t`; accuracy and special values as §9 (E10).
>
> **Fused subtraction.** `VEXP2 t, vec`: for each element, the SFU input is the binary32 value that `VSUB t, vec`
> would produce for that element, rounding included. `VEXP2` is applied to that input, and the §9 cutoff and
> guarantee apply to it.
>
> **Fused row sum.** `VEXP2.SUM t, vec, dst` (and `VEXP2.SUM t, dst` without `vec`) first performs
> `VEXP2 t, vec` (or `VEXP2 t`). It then writes to `dst`, for each row r, the per-row sum of the values now in
> `t`, computed as `VROWSUM` defines it (§5.3, §9 "VEC reductions"), whichever scratchpad holds `t`. `dst` is as
> §6.6 defines (E11, OD-3) and is neither `t` nor `vec`. `dst` holds binary32 values.

The reference to §6.6 is E10's only dependency on E11. If E11 is not accepted, the `dst` domain stays open (OD-3)
and the reference is dropped.

**`VROWMAX` and `VMAX` rows (NC-6).** The added text is marked; existing text is kept.

> `VROWMAX dst, src` … Per-row max over valid cols. *For non-NaN elements the result is the largest element,
> with −∞ below and +∞ above every finite value. Ties between +0 and −0 give +0 (E6). If any element is NaN, the
> result is [**N1:** NaN] [**N2:** the largest non-NaN element, or NaN if all are NaN] (E10).*
>
> `VMAX src, vec` … *For each element, max(src, vec[r]) (or max(src, imm)). For non-NaN operands it is the larger
> operand, ordered as for `VROWMAX`. Ties between +0 and −0 give [**Z1:** +0] [**Z2:** either zero; not specified]
> (E10; an explicit ruling, not derived from E6). NaN: as `VROWMAX` [N1/N2].*

**`VMAX` tie.** Z1 is the only choice consistent with E6, but **Z1 is a new ruling for `VMAX`**: E6 names
`VROWMAX` only. Choosing Z2 leaves the current state recorded explicitly.

## 4. Proposed §9 bullet "VEC reductions" (placeholder; owned by the architecture owner)

> - **VEC reductions (E10).** The order and the rounding of the additions in `VROWSUM` and `VEXP2.SUM` are
>   [**pending architecture decision AP-3**: either "as E1, normative", or "implementation-defined and
>   deterministic for a given configuration; E1 names the reference simulator's order"]. Until AP-3 is decided,
>   v0.1 states neither.

The ISA owner does not decide this text. It enters E10 only after AP-3 (`owner-requests.md`). If AP-3 is still
open when E10 is accepted, E10 is accepted without this bullet, and §5.3's "as `VROWSUM` defines it" keeps the
current undecided state.

## 5. Facts for bounded full-tile FlashAttention, separated from broader semantics

| Needed by M2-B-0 | E10 provides | Still open, outside E10 |
|---|---|---|
| SFU input of the fused form | yes (§3) | the rounding of `VSUB` itself (AP-1) |
| Cutoff on that input; +0 | yes | — |
| Which accuracy guarantee applies | only to BF16-domain inputs. M2-B-0's scores, differences and row sums are generally outside it | any binary32 property (AP-4, profile only) |
| Values the row sum adds | yes: the values written to `t` | order and rounding (AP-3) |
| Row-sum destination | by reference to E11 §6.6 | — |
| `VRCP` specials, `VEXP2` overflow and NaN | yes (§9.1) | — |
| Maximum, non-NaN | stated (existing reading) | — |
| Maximum, NaN | N1/N2 | excluded in M2-B-0 by precondition (`owner-requests.md` §3) |
| `VMAX` ±0 tie | Z1/Z2 | **not** excludable by precondition (zeros occur in finite data) |

**Row sum non-zero: a conditional statement, not a claim.** After E10, `l > 0` for a row in M2-B-0 follows
**only if all of these hold**:

| # | Condition | Status |
|---|---|---|
| C1 | The fused input is the `VSUB` result | E10 §3 |
| C2 | m is an element of the row (non-NaN maximum is a selection), and m − m gives ±0 | the first part needs no NaN (precondition). The second holds for any IEEE-rounded binary32 subtraction: **AP-1** |
| C3 | `VEXP2(±0)` is within the guarantee, so bf16(y) ≥ 1 − 2⁻⁶ under A2 (±0 is a BF16 input) | E10 §2 |
| C4 | Every other term is ≥ +0 and not NaN | **not established**: those inputs are outside the BF16 domain. Needs AP-4 or an E10 extension. The latter is not proposed |
| C5 | The reduction of non-negative terms is ≥ its largest term rounded downward (monotone IEEE additions) | **AP-3** |

`l` finite additionally needs an upper bound on the terms, which is also outside the BF16 domain (AP-4). Until C2,
C4 and C5 are established, no document in this package says that the row sum is non-zero.

## 6. Normative impact

| Change | Class | Who could become non-conformant | Note |
|---|---|---|---|
| Cutoff domain excluded from the guarantee | resolves a contradiction | nobody: under E9 no result satisfied both clauses | M-8 |
| Cutoff result is **+0** | newly established | an implementation that returns −0 for x ≤ −127 | TCTA sim and `aix-rtl` `7ddd252` (`vec_unit.sv:325–326`) return +0: evidence, not basis |
| Cutoff applies to the fused input | clarification of "inputs" | an implementation that applies the cutoff to `t` before subtracting | follows from C1 |
| Reference rounded with RNE | clarification of "the BF16 rounding" | implementations at the margin of a tie | defines a measurement, not an instruction's rounding |
| Metric A2 (or A1) | clarification of "after convert" | under A1, results between 2 and about 2.5 ulp. A2 changes nobody's status | A2 is recommended because it is weaker |
| BF16 input domain defined; NaN, ∞ and infinite references excluded | clarification | nobody (the bound was meaningless there) | **no extension to binary32** |
| §9.1 special values | newly established | an implementation with other special results | approved in principle (NC-3); needs RTL feasibility (RF-3) |
| `VEXP2.SUM` sums the values written to `t` | clarification of "fuses `VROWSUM`" | an implementation that sums internal values | RF-5 |
| Maximum: NaN (N1/N2), `VMAX` tie (Z1/Z2) | newly established | depends on the choice | approved in principle (NC-6); RF-6 |
| Encoding, edges, defaults | none | — | encoding version 1, `ISA_VERSION` 0.1.0 |

**Metadata after acceptance (not done now).** In `isa_semantics.json`:

- the `VEXP2.SUM` `dst` domain would move from OD-3 to established, through E11;
- the `vec` operand roles would gain the E10 basis.

Numerics stay referenced, not represented, under the S1-c rule. The follow-up goes through the normal S1-c route
after S1-c acceptance.

## 7. Proposed §16 row (for acceptance)

> | E10 | (date of acceptance) | semantic clarification resolving contradiction M-8 (§5.3, §9; new §9.1). No instruction, opcode, field, edge or encoding change | §9's `VEXP2` cutoff (inputs ≤ −127) and its 2-ulp guarantee could not both hold for BF16 inputs in (−134, −127] (M-8). The cutoff is kept and returns +0. The guarantee is excluded from the cutoff domain and is otherwise unchanged: it applies to SFU inputs in the BF16 input domain, now defined, measured against the RNE BF16 rounding of the binary64 result in BF16 ulps of that reference. No accuracy is stated for other binary32 inputs. The fused `VEXP2 t, vec` applies the function to the `VSUB` result. `VEXP2.SUM` sums the values it wrote. Special values of `VEXP2`/`VRCP` (§9.1) and NaN and signed-zero rules of the maximum are stated. The E9 text is the specification at (E9 commit) and keeps its meaning. |
