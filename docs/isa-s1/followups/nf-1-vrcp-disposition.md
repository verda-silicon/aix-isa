# NF-1 (RTL): `VRCP(±2¹²⁷)` returns ±0. ISA disposition and release proposal

Status: **proposal; no normative change proposed**. E10 is not weakened. Nothing was executed.

## 1. Source

The finding is in `aix-rtl`, read-only, at `origin/rtl-e8/closure` `d0a781d`:
- `docs/rtl-e8/v1ti-1-designation.md` §5.3 step 6 and §5.5;
- `docs/rtl-e8/e13-applicability-review.md` §7.

It is the RTL owner's derivation [D] and was not executed. In the designated reciprocal `f_rcp`:
- v = ±2¹²⁷ gives fn = 0, r = 2²⁴ and ex = 0.
- That takes the subnormal branch, where r mod 2²⁴ = 0 drops the leading one, so the result is ±0.
- It is the only input with r = 2²⁴ and ex ≤ 0. Every other input whose reciprocal is subnormal keeps its leading
  one in the shift. Its accuracy there is [N] in the RTL record.

## 2. Clause-level reading of E10 (`aix-isa` main, §9 SFU bullet)

| E10 clause | At x = ±2¹²⁷ |
|---|---|
| *BF16 input domain*: "finite binary32 value whose 16 low-order bits are zero" | 2¹²⁷ = 0x7F000000, so x is in the domain |
| *Reference value*: exact f(x) rounded to BF16 RNE, binary32 exponent range | f(x) = ±2⁻¹²⁷ = 64 · 2⁻¹³³, a BF16 subnormal, exactly representable, so ref(x) = ±2⁻¹²⁷, finite |
| *Unit*: ulp(r) = 2⁻¹³³ for \|r\| < 2⁻¹²⁶ | ulp(ref) = 2⁻¹³³ |
| *Guarantee*: \|bf16(y) − ref(x)\| ≤ 2 · ulp(ref(x)) | y = ±0 gives 64 ulp, so **the guarantee is not met** |
| *`VEXP2` cutoff*: "`VRCP` … ha[s] no cutoff" | there is no exception |
| §9.1 `VRCP` rows | they cover ±0, ±∞, NaN and 0 < \|x\| ≤ 2⁻¹²⁸ only. **No row covers large finite inputs** |
| *Not covered* | not applicable: x is in the domain and ref(x) is finite |
| "The sign of a zero result is not constrained by the bound" | it does not apply: ref ≠ 0, so the bound is still violated |

**Disposition (ND-1).**
- E10 applies at ±2¹²⁷ without ambiguity, and a result of ±0 does not conform to it.
- NF-1 is a **predicted RTL implementation non-conformance** to E10, not an ISA defect and not a contradiction.
- The ISA text needs no change. Adding a `VRCP` exception or cutoff for large inputs would weaken E10, and is
  **not proposed**.
- The same reading covers every x in the BF16 input domain with 2¹²⁶ < \|x\| < 2¹²⁸: those reciprocals are
  subnormal or round to the smallest normal, and the guarantee applies to all of them. The ISA states no special case
  for them.

## 3. Proposed release (separate from E14; bounded)

| # | Item | Kind |
|---|---|---|
| NF-R1 | Record ND-1 in the findings register and send it to the RTL owner: E10 stands; `VRCP(±2¹²⁷)` must give bf16(y) within 2 ulp of ±2⁻¹²⁷. The repair, whether a corrected profile (V1TI-2) or an RTL change, is the RTL owner's, with its own review and verification | docs only |
| NF-R2 (optional) | An informative sentence in §9 *Guarantee*: "In particular, the guarantee applies where ref(x) is subnormal, for example `VRCP` at \|x\| > 2¹²⁶." It is informative, adds no requirement and is not needed for ND-1. If adopted, it would be its own erratum with a metadata revision bump, review and validation | optional erratum, informative |
| NF-R3 (optional) | A static test asserting the clause facts of §2: no `VRCP` cutoff, and the §9.1 `VRCP` rows limited to the four listed. It would run in that release's own budget | test |

The ISA owner decides: NF-R1 alone, which is recommended, or with NF-R2 and NF-R3.

## 4. Not claimed

- No RTL conformance or non-conformance is established by the ISA. NF-1 is the RTL owner's [D].
- The ISA asserts nothing about `f_rcp` on other inputs.
