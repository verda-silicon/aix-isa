# Ruling: what E5's "48-bit fixed-point window" constrains (ISA owner interpretation; no erratum)

**Status.** This is an interpretation ruling of the ISA owner on the applied text at main `d9b7f86` (v0.1.0-E15).
- **Accepted by the project owner (2026-12-20):** "the 48-bit width applies to each per-level accumulator and … the combined value may require 57 bits. Do not apply the 48-bit limit to the combined value. This is a specification interpretation, not RTL numerical qualification." FW-N1 (negative truncation), FW-N2 (sign of a zero result) and FW-N3 (the block that defines the exponent window) stay separate and open where the text does not establish them. Sent to the Architecture owner (A-row of `../owner-handoffs.md`) and the RTL owner (R-10).
- It changes no specification text, no `fixed48` behaviour and no metadata.
- It introduces no numerical erratum. None was authorized.
- **No Architecture decision is required:** the controlling text determines the answer.

**Authority.**
- E5 (§16), which is the controlling definition of `fixed48`.
- E6 (`K > 128` is `BAD_SHAPE` under `fixed48`; "the window assumes ≤ 128 products").
- §2.3 (BF16).
- §9 (one rounding to binary32).
- E15's §9 bullet is informative and was not used as authority.
- Implementation behaviour (RTL, simulator) was not consulted as authority.

## 1. The question

E5 says that `fixed48` "sums the K products of an output element exactly in a 48-bit fixed-point window". It also
says that "the K signed products of each level are summed exactly, the sums combined as `acc0 · 2^9 + acc1`", and that
the result "is rounded once to binary32". The question is whether the 48 bits constrain:
- (a) each per-level accumulator `acc0`, `acc1`;
- (b) the combined value `acc0 · 2^9 + acc1`;
- (c) neither, as a normative limit.

## 2. Ruling

> **FW-1.** Under `acc_mode = "fixed48"`, for 1 ≤ K ≤ 128 (E6), `acc0` and `acc1` are the **exact** integer sums of
> their level's signed products. "48-bit" is the width of each per-level accumulator. For every legal input each sum
> fits a 48-bit two's-complement value: |acc0| ≤ 65025 · 2^31 < 2^47 and |acc1| ≤ 65025 · 2^30 < 2^46. No wrap,
> saturation or truncation of an accumulator can occur, and none is part of the definition.
>
> **FW-2.** The combined value `acc0 · 2^9 + acc1` is **not** limited to 48 bits. It is formed exactly: |·| < 2^56,
> which needs up to 57 bits signed. It is multiplied by `2^(ea_max + eb_max − 301)` and rounded **once** to binary32
> (RNE, subnormals, overflow to ±∞). No intermediate truncation, rounding or loss of low-order bits takes place.
>
> **FW-3.** The only information discarded before that rounding is the operand truncation E5 states:
> - A is truncated toward zero below the window, and is 0 when more than 22 binades below the maximum;
> - B level 1 "also keeps everything beyond, truncated".
>
> **FW-4.** An implementation may use any datapath that produces this value bit-exactly. A datapath that holds or
> rounds the combined value in 48 bits does not implement E5.

Readings (a) and (c) give identical results, because no legal input reaches the accumulator width. Reading (b)
contradicts E5.

## 3. Derivation

Integer arithmetic on E5's definition. A BF16 significand `m` is at most 255 (8 bits with the hidden bit; at most 127
for a subnormal).

| Quantity | Maximum magnitude | Bits (magnitude) |
|---|---|---|
| A term `ma · 2^(15 − d_A)` | 255 · 2^15 | < 2^23 |
| B level 0, `mb · 2^(9 − d_B)`, d_B ≤ 9 | 255 · 2^9 | < 2^17 |
| B level 1, `mb · 2^(18 − d_B)`, d_B ≥ 10; smaller for d_B > 18 | 255 · 2^8 | < 2^16 |
| `acc0`, K = 128 | 128 · 255² · 2^24 = 65025 · 2^31 = 139 640 124 211 200 ≈ 0.9922 · 2^47 | 47, so it fits signed 48 |
| `acc1`, K = 128 | 65025 · 2^30 ≈ 0.496 · 2^47 | 46 |
| `acc0 · 2^9 + acc1`, K = 128 | ≈ 508.5 · 2^47 < 2^56 | 56, so it needs 57 bits signed |
| `acc0 · 2^9`, K = 1 (a = b = 1.9921875) | 65025 · 2^33 | 49 |

**Consistency with E6.** The coarse bound 128 · 2^23 · 2^17 = 2^47 is what "the window assumes ≤ 128 products"
expresses for a signed 48-bit level accumulator. The exact limit is K ≤ 129, since 129 · 65025 < 2^23; K = 130 needs
49 bits. E6's K ≤ 128 is therefore sufficient for reading (a). Under reading (b) no K would be sufficient: even K = 1
gives 49 bits.

**Why reading (b) fails.**
- **Wrap or saturate at 48 bits.** A single product (K = 1, a = b = 1.9921875) would already be corrupted. That
  contradicts "summed exactly".
- **Keep the top 48 bits, then round.** This is a double rounding, which contradicts "rounded once". A witness:
  - K = 3, all exponents 127, with a = [1.9921875, 1.0, 2^-22] and b = [1.9921875, 2^-23, 2^-25];
  - acc0 = 1 090 938 470 400 and acc1 = 2^24 + 1, so the combined value has 49 bits;
  - the exact sum is S̃ = S = 255² · 2^-14 + 2^-23 + 2^-47, which lies just above a binary32 halfway point;
  - truncating to 48 bits drops 2^-47 and leaves an exact tie, which rounds to even. The two results differ by 1 ulp.

## 4. Independent check

- A separate agent was given only the question and the controlling text, not this ruling.
- It reached the same ruling with the same bounds, the E6 consistency and the witness.
- The ISA owner re-derived the bounds and re-checked the witness in exact integer arithmetic. Both were run outside
  the repository. These are review checks, not qualification evidence.

## 5. Related points in E5 not decided here (no change made; recorded for a later, separately authorized erratum)

| # | Point |
|---|---|
| FW-N1 | **Signed truncation.** "Truncated toward zero" implies that the shifts truncate the magnitude before the sign is applied. A two's-complement arithmetic shift of a negative value floors instead. The text supports sign-magnitude truncation; a one-line clarification would remove any doubt |
| FW-N2 | **Sign of a zero result.** It is unspecified when `acc0 · 2^9 + acc1 = 0`, whether from −0 products or from cancellation. E15 also excludes it. It is observable through the following binary32 accumulator step |
| FW-N3 | **The "block" that sets `ea_max` and `eb_max`.** A wider block than the K valid operands moves the window, but cannot increase the bounds above, because a larger maximum only shrinks the shifts |

## 6. Recipients

- **RTL owner.** A check of the datapath against FW-1 to FW-4 is the RTL owner's. This record makes no RTL
  conformance claim.
- **Compiler owner.** No compiler action is needed. Numerics stay §9, E1, E5 and E6.
