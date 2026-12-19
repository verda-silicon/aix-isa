# E10 final wording package: SFU accuracy domain, `VEXP2` cutoff (M-8), special values, maximum

> **Applied as E10** (`6371210`, application candidate, not merged), **without** the fused-form paragraphs of §3
> (E10-R1 deferred; the E9 fused text is kept). See `../application/application-record.md` §2.

**Status. Final wording for application review. Not applied: `spec/aix-isa-v0.1.md` and main (`6783f6a`) are
unchanged.** The wording directions below were accepted by the ISA owner in this release. This record supersedes
`../fa-clarification/proposed-E10-sfu.md` (revision 2, `780c53f`) where they differ; revision 1 (`12555b5`) and
revision 2 are kept as the record.

- **Number.** "E10" is provisional. The number is assigned at application, in application order (§16: "New
  errata start at E10").
- **Base.** v0.1.0-E9 (main `6783f6a`).
- **Independent of** E11, K-3, VFILL, the tile-write ordering clarification, the reset proposal and S1-c. Its one
  reference to E11 (§6.6 for the `VEXP2.SUM` `dst`) is dropped if E11 is not applied (§3).
- **Unchanged.** No instruction, opcode, field, token edge, encoding, fault code or numerical default. No binary32
  accuracy bound.

## 0. Owner decisions taken into this text

| # | Direction accepted | Where in the text | Earlier option |
|---|---|---|---|
| E10-F1 | M-8: keep the `VEXP2` cutoff at x ≤ −127, return exactly +0, exclude the cutoff domain from the 2-ulp guarantee | §2 *`VEXP2` cutoff* | approved at `12555b5` review |
| E10-F2 | No `VRCP` cutoff | §2 *`VEXP2` cutoff*, last item | approved at `12555b5` review |
| E10-F3 | Metric A2 | §2 *Guarantee* | A2 (A1 kept in the record) |
| E10-F4 | Reference R1: the exact mathematical value, rounded to BF16, round to nearest, ties to even | §2 *Reference value* | D-1 = R1. R2 (correctly rounded binary64) is withdrawn |
| E10-F5 | Measurement rounding is distinct from instruction execution rounding | §2 *Reference value*, *Guarantee*; §2 *Rounding of instructions* | — |
| E10-F6 | No SFU accuracy guarantee for arbitrary binary32 inputs | §2 *Not covered* | — |
| E10-F7 | N1: NaN propagates in `VROWMAX` and `VMAX` | §3 | N1 (N2 withdrawn) |
| E10-F8 | Z1: {+0, −0} gives +0 in `VMAX` | §3 | Z1 (Z2 withdrawn) |
| E10-F9 | No canonical NaN: sign, payload and quietness of a NaN result unspecified unless separately established | §2 *NaN results* | D-3 = P1 |
| E10-F10 | NC-7 (VEC rounding), NC-8 (`VCVT` rounding) and a particular row-sum tree stay numerical-profile requirements, not ISA guarantees | §4; the "VEC reductions" placeholder of revision 2 §4 is **not** part of E10 | D-4: no ISA bullet; D-5: keep as profile requirements |

**Retained from revision 2 without a new decision, flagged for the reviewer (E10-R1):** the fused-form text of §3
(the input of `VEXP2 t, vec` is the `VSUB` result; `VEXP2.SUM` sums the values written). It was in the reviewed
revision 2 and no direction removes it. It is ISA text only once E10 is applied; it is **not** a provisional
authorization, and PA-4 stays declined for the bounded compiler stream (`p1-provisional-authorization.md`). If the
owner prefers to defer the fused semantics, §3's two "Fused" paragraphs are struck and nothing else changes.

## 1. Historical record (retained)

**Clauses replaced.** The v0.1.0-E9 text stays the meaning of revision v0.1.0-E9.

| Clause | v0.1.0-E9 text |
|---|---|
| §9, SFU bullet | "SFU: `VEXP2`, `VRCP`, `VLOG2`, `VSIGMOID` within 2 ulp of the BF16 rounding of the IEEE double result over the BF16 input domain; `VEXP2` must return exactly 0 for inputs ≤ −127 and must not produce NaN for `−inf`." |
| §5.3, SFU row, semantics | "SFU ops; accuracy ≤ 2 ulp BF16 after convert. `VEXP2` optionally fuses `VSUB` (`VEXP2 t, vec` computes `exp2(t − vec[r])`) and `VROWSUM` (`VEXP2.SUM t, vec, dst`)." |
| §5.3, `VROWMAX`, `VMAX` | "Per-row max over valid cols." / "Row-broadcast elementwise; `VMAX` is the online-softmax `m_new = max(m_old, m_tile)`." |

**Contradiction M-8 (retained unchanged).** Under the E9 text, take a `VEXP2` input x ∈ (−134, −127] that is a
BF16 value. The 2-ulp clause requires a result within 2 BF16 ulp of the BF16 rounding of 2ˣ, which is a non-zero
BF16 subnormal (at x = −127 it is 2⁻¹²⁷, 64 spacings of 2⁻¹³³ from 0). The cutoff clause requires exactly 0. No
result satisfies both. E9 states no precedence, and none was inferred.

**Disposition.** Resolved by E10-F1: the cutoff governs its domain, returns +0, and the guarantee does not apply
there. M-8 stays in the contradiction register as "resolved by E10" (`../fa-clarification/nc-decision-record.md`
§3). Under E8 and E9 the contradiction stands as the historical meaning; streams and evidence obtained under those
revisions are not relabelled.

## 2. Final text: §9 SFU bullet (replaces the E9 bullet)

> - **SFU (erratum E10).** This bullet applies to `VEXP2`, `VRCP`, `VLOG2` and `VSIGMOID`.
>   - *SFU input.* The SFU input of an element is the binary32 value the function is applied to: the element of
>     `t`, or, in the fused forms of `VEXP2`, the difference §5.3 defines.
>   - *BF16 input domain.* An SFU input is in the BF16 input domain when it is a finite binary32 value whose 16
>     low-order bits are zero: a finite BF16 value, ±0 and subnormals included.
>   - *Reference value.* For an SFU input x in the BF16 input domain, ref(x) is the exact real value f(x) of the
>     function, rounded to BF16 to nearest, ties to even, with the exponent range of binary32. ref(x) is infinite
>     when that rounding overflows, that is, when |f(x)| ≥ 2¹²⁸ − 2¹¹⁹. This rounding defines the reference only.
>   - *Unit.* For a finite BF16 value r: ulp(r) = 2^(e−7) when 2^e ≤ |r| < 2^(e+1) with e ≥ −126; ulp(r) = 2⁻¹³³
>     when |r| < 2⁻¹²⁶, zero included.
>   - *Guarantee.* Let x be in the BF16 input domain and outside the `VEXP2` cutoff domain, with ref(x) finite.
>     Then the binary32 result y satisfies |bf16(y) − ref(x)| ≤ 2·ulp(ref(x)), where bf16(y) is y rounded to BF16
>     to nearest, ties to even, for this measurement only. A NaN or infinite bf16(y) does not satisfy the bound.
>     The sign of a zero result is not constrained by the bound.
>   - *Rounding of instructions.* The roundings in *Reference value* and *Guarantee* define a measurement. They
>     state nothing about how any instruction rounds: not the SFU result itself, not `VCVT`, not VEC arithmetic,
>     not dequantization.
>   - *`VEXP2` cutoff.* For every SFU input x ≤ −127, `VEXP2` returns exactly +0. This includes −∞, and inputs
>     outside the BF16 input domain. The guarantee does not apply in the cutoff domain. Consequently `VEXP2`
>     never returns a NaN for −∞. The cutoff belongs to `VEXP2` only: `VRCP`, `VLOG2` and `VSIGMOID` have no
>     cutoff.
>   - *Special values.* The special values of `VEXP2` and `VRCP` are those of §9.1.
>   - *NaN results.* Where this specification says that a result is a NaN, its sign, its payload and whether it
>     is quiet or signalling are not specified, unless another clause states them.
>   - *Not covered.* v0.1 states no accuracy and no result for: an SFU input outside the BF16 input domain, except
>     the cutoff and the rows of §9.1 that name such inputs; an input for which ref(x) is infinite or f(x) is
>     undefined, except as §9.1 states; `VLOG2` and `VSIGMOID` beyond the guarantee. A numerical realization
>     profile may state more. Such a statement is not an ISA guarantee.

**§9.1 Special values of `VEXP2` and `VRCP` (new).**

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
cutoff row, whose wider scope is the E9 text's own ("inputs ≤ −127").

## 3. Final text: §5.3 rows

**SFU row (`VEXP2 t` / `VRCP t` / `VLOG2 t` / `VSIGMOID t`, t ∈ ACC/VEC in place), semantics cell:**

> SFU ops, applied to each element of the valid region of `t`. Accuracy and special values are as §9 (E10).
>
> **Fused subtraction.** In `VEXP2 t, vec`, the SFU input of each element is the binary32 value that `VSUB t, vec`
> would produce for that element, its rounding included. `VEXP2` is applied to that input, and the §9 cutoff and
> guarantee apply to it.
>
> **Fused row sum.** `VEXP2.SUM t, vec, dst` (and `VEXP2.SUM t, dst` without `vec`) first performs `VEXP2 t, vec`
> (or `VEXP2 t`). It then writes to `dst`, for each row r, the sum over the valid columns of row r of the binary32
> values that this `VEXP2` step wrote into `t`, as stored in `t`: after the cutoff, with no wider or unrounded
> intermediate value summed. The additions are as `VROWSUM` defines them, whichever scratchpad holds `t`. [If E11
> is applied: `dst` is as §6.6 defines; it is neither `t` nor `vec`, and holds binary32 values.]

**`VROWMAX` row:**

> `VROWMAX dst, src` … Per-row max over valid cols. For non-NaN elements the result is the largest element, with
> −∞ below and +∞ above every finite value. Ties between +0 and −0 give +0 (E6); a row of −0 only gives −0. If any
> element is a NaN, the result is a NaN (E10).

**`VMAX` row:**

> `VMAX src, vec` … For each element, max(src, vec[r]) (or max(src, imm)). For non-NaN operands it is the larger
> operand, ordered as for `VROWMAX`. If one operand is +0 and the other −0, the result is +0; two −0 operands give
> −0 (E10). If either operand is a NaN, the result is a NaN (E10).

The existing text of each row is kept; the sentences above are added. "A NaN" is as §9 *NaN results*.

## 4. What E10 does not establish (retained as profile requirements or open)

| Item | Status after E10 | Owner |
|---|---|---|
| VEC arithmetic rounding (`VSUB`, `VMUL`, `VADD`, `VSCALE_ACC`): NC-7 | **not ISA.** A requirement of a numerical profile (for example `online_softmax_v1` PGR-1) | architecture / profile |
| `VCVT` rounding mode: NC-8 | **not ISA.** "The BF16 rounding" stays as written. A profile requirement (PGR-7) | architecture / profile |
| Order and rounding of `VROWSUM` / `VEXP2.SUM` additions: NC-5 | **not ISA beyond E1.** E1's reference order stays as written; no tree is made a universal guarantee. A profile names its tree (NPF-6, PGR-3) | architecture / profile |
| Determinism of numerical results per configuration | not stated as ISA. A profile requirement (NPF-13, PGR-8) | architecture / profile |
| `VLOG2`, `VSIGMOID` special values | not covered | open |
| Accuracy for binary32 inputs outside the BF16 domain | not covered; a profile may state it | profile |

**Relation to `online_softmax_v1` r1.1 (`aix-arch` `cbb0f476`, accepted per `docs/148` `3aa8d1ba`).** Its PGR-2
("E(±0) = 1 exactly", outputs in [+0, 1]) and PGR-5 are profile statements. E10 gives E(±0) only within 2 BF16 ulp
of 1 and is not read as stating exactly 1 (`../fa-clarification/p1-isa-dependency-dispositions.md` §4). Z1 fixes
NPF-10's `VMAX` tie at ISA level once E10 is applied (r1.1 TIE-4, `docs/149` CPD-3).

## 5. Semantic-impact record

| Change | Class | Who could become non-conformant | Programs affected | Evidence (not basis) |
|---|---|---|---|---|
| Cutoff domain excluded from the guarantee | **resolves a contradiction** (M-8) | nobody: under E9 no result satisfied both clauses | none | — |
| Cutoff result exactly **+0** | **newly established** | an implementation returning −0 (or any other value) for x ≤ −127 | none lose meaning | TCTA and `aix-rtl` return +0 [T] |
| Cutoff applies to every SFU input ≤ −127, the fused input included | **clarification** of E9's "inputs" | an implementation applying the cutoff to `t` before subtracting | none | — |
| No `VRCP` cutoff | **clarification** (E9 named none) | none | none | — |
| Reference value: exact value, BF16 RNE (R1) | **clarification** of "the BF16 rounding of the IEEE double result" | at most implementations at the margin of a BF16 midpoint of a binary64 value | none | under R1 no tie occurs for `VEXP2`/`VRCP` (revision 2 §2.1) |
| Metric A2; unit; subnormal, zero, overflow cases | **clarification** | nobody: A2 is the weakest reading of "within 2 ulp … after convert" | none | — |
| Measurement rounding separated from execution rounding | **clarification** | none | none | — |
| BF16 input domain defined; nothing stated outside it | **clarification**; **no extension to binary32** | nobody | none | — |
| §9.1 special values | **newly established** | an implementation with other special results | none lose meaning | RF-3 |
| Fused `VEXP2 t, vec` input is the `VSUB` result; `VEXP2.SUM` sums written values (E10-R1) | **clarification** of "optionally fuses" | an implementation that subtracts with another rounding or sums internal or wider values | none | RF-4, RF-5 |
| N1: NaN propagates in `VROWMAX`/`VMAX` | **newly established** | an implementation that suppresses a NaN | none lose meaning | the RTL canonicalizes NaN [T]; the reference simulator uses `np.maximum` [T] |
| Z1: `VMAX` {+0, −0} → +0 | **newly established** for `VMAX` (`VROWMAX` unchanged, E6) | an implementation returning −0 or "the first operand" on a tie | none lose meaning | RTL comments disagree (`vec_unit.sv` "+0"; `f32_misc.sv` "first operand") [T]: RF-6 |
| NaN sign, payload, quietness unspecified | **clarification** (no canonical form) | none | none | targets differ (RTL `0x7FC00000`, TCTA propagates) [T] |
| Encoding, edges, fault codes, defaults | none | — | — | encoding version 1, `ISA_VERSION` 0.1.0 |

**Conformance.** Accepting this text establishes no implementation's conformance. RF-2, RF-3, RF-5 and RF-6
remain feasibility evidence requests to the RTL owner.

**Metadata after application (not done now).** Numerics stay referenced, never represented (S1-c rule; SC-9). The
`VEXP2.SUM` `dst` domain moves through E11, not E10. Follow-up goes through the S1-c route after S1-c acceptance.

## 6. Proposed §16 row

> | E10 | (date of application) | semantic clarification resolving contradiction M-8 (§5.3, §9; new §9.1). No instruction, opcode, field, edge, fault code or encoding change | §9's `VEXP2` cutoff (inputs ≤ −127) and its 2-ulp guarantee could not both hold for BF16 inputs in (−134, −127] (M-8). The cutoff is kept, applies to every SFU input ≤ −127, and returns exactly +0; the guarantee does not apply there. `VRCP`, `VLOG2` and `VSIGMOID` have no cutoff. The guarantee applies to SFU inputs in the BF16 input domain, now defined, as \|bf16(y) − ref(x)\| ≤ 2 ulp(ref(x)), with ref(x) the exact value rounded to BF16 to nearest even and the unit defined for normal, subnormal and zero references. These roundings define a measurement and state no rounding of any instruction. No accuracy is stated for other binary32 inputs. The fused `VEXP2 t, vec` applies the function to the `VSUB` result, and `VEXP2.SUM` sums the binary32 values it wrote. Special values of `VEXP2`/`VRCP` are stated (§9.1). `VROWMAX`/`VMAX` propagate NaN, and a `VMAX` tie between +0 and −0 gives +0. A NaN result's sign, payload and quietness are not specified. VEC and `VCVT` rounding and the row-sum order remain outside the ISA. The E9 text is the specification at `6783f6a` and keeps its meaning. |
