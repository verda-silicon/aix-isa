# Option mapping and remaining decisions (wording review of `12555b5`)

> **Later (semantic errata closure):** D-1 = R1; D-3 = P1 (sign, payload, quietness unspecified); D-4 = no ISA
> bullet; D-5 = profile requirements; V-2 accepted; V-6 = H-a; V-7 = illegal. See `../closure/README.md`.

Each preference given at the review is mapped to an option **by the option's definition**, quoted, and not by its
label. Feasibility questions stay open where the evidence is static or conflicting.

## 1. Preferences mapped to options

| Preference given | Option definitions (revision 1, `12555b5`) | Mapped to | Why, from the definition | Feasibility, still open |
|---|---|---|---|---|
| Prefer A2 if its exact definition meets the requirements | A1: "\|y − ref(x)\| ≤ 2·ulp(ref(x))". A2: "\|bf16(y) − ref(x)\| ≤ 2·ulp(ref(x)), where bf16(y) is y rounded to BF16 with round-to-nearest-even for this measurement only" | **A2** | A2 meets the requirements once zero, subnormal, overflow and exceptional cases are written out (E10 §2.1). Its RNE defines a measurement only | RF-2 (conformance over the BF16 domain) |
| Deterministic NaN propagation; no payload assumed | N1: "If any element is NaN, the result is NaN". N2: "the largest non-NaN element, or NaN if all are NaN" | **N1** | N1 propagates: any NaN input gives a NaN. N2 suppresses NaN, so it is not propagation. N1 fixes only that the result *is* a NaN. **Which NaN is D-3** | RF-6: NaN handling of `max_from_diff`. Targets differ on the payload [T] |
| +0 over −0 for `VMAX` ties, consistent with `VROWMAX` | Z1: "Ties between +0 and −0 give +0". Z2: "either zero; not specified" | **Z1** | Z1 returns +0 for {+0, −0}, which is the E6 rule applied to `VMAX`. It is an explicit new ruling, not derived from E6 | RF-6: the RTL comments disagree (`vec_unit.sv` "+0"; `f32_misc.sv` "first operand") [T] |
| `P-ready` Option A in principle | A: "Only `VCVT` in place … sets `P-ready` … Every other write … clears it … Reading … does not change `P-ready`". B: "after any other write, `P-ready` is *unspecified*" | **A**, restated by destination reference (E11 §3 rules 1–7) | A is deterministic, and its seven effects are now exact | RF-8: every write path, metadata-only writes included |

## 2. Decisions that remain (for final wording review)

D-2 was the NaN rule. It is decided (N1), so the number is not reused.

| # | Decision | Options | Recommendation | Where |
|---|---|---|---|---|
| **D-1** | SFU reference basis | **R1**: the exact value f(x), rounded to nearest even BF16. **R2**: the correctly rounded binary64 value, then rounded to BF16 | **R1**. Under R1 no tie occurs for `VEXP2`/`VRCP`. R2 is a double rounding, and "the IEEE double result" names no unique value for `exp2` | E10 §2, §2.1 |
| **D-3** | NaN results (`VEXP2`, `VRCP`, `VROWMAX`, `VMAX`; any later NC-7/NC-8) | **P1**: sign, quietness and payload not specified. **P1d**: as P1, but the NaN is a fixed function of the input bits for a given configuration. **P2**: a canonical quiet NaN (`0x7FC00000`; `0x7FC0` in BF16). **P3**: one of the input NaNs, quieted | **P1 now**. P1d, if the architecture owner's determinism field (r0 NPF-13) is to become ISA text. P2 and P3 only with RF-6 and RF-7 evidence. The targets differ: the RTL canonicalizes, while TCTA propagates the input [T] | E10 §2 (§9.1), §3 |
| D-4 | VEC reductions bullet (NC-5) | "as E1, normative", or "deterministic per configuration; E1 the reference order" | the architecture owner's (FAD-7 proposes the second, as a profile requirement) | E10 §4 |
| D-5 | NC-7 and NC-8 as ISA errata | adopt now, or keep as profile requirements | **keep as profile requirements**, on the four prerequisites of `architecture-r0-review.md` §3.3 | `architecture-r0-review.md` §3 |
| D-6 | E12 (K-3) parts | (a) only, or (a) and (b) | **(a) and (b)**. (b) restates consequences of §6.2, §8.6.4 and E4, and settles checker coverage | `proposed-E12-mma-empty-product.md` §4 |
| V-2 | VFILL tier 2 | include, or defer | include, with the same rule | `../vfill-clarification-proposal.md` §7.5 |
| V-6 | VFILL out-of-domain handling | H-a (not specified), or H-b (`BAD_SHAPE`, an existing code with a new trigger) | H-a until RF-10 | §7.4 |
| V-7 | VFILL into INP/WGT/STATE, or beyond the tile | illegal, or unspecified | illegal | §7.5 |

**Decided at the review and written in:**
- the M-8 direction;
- A2;
- N1 (propagation);
- Z1;
- Option A;
- OD-3 and NC-10, narrowly;
- per-row vectors in column 0, `(M, 1)`;
- `MMA.T` for T_K = T_N only;
- the VFILL golden subset as minimum coverage;
- row tiles, INT32 and zero extents left out of the VFILL domain;
- no new fault code.

**Not decided by anyone here:**
- partial tiles, masks, `wide`, `row0` (G-4);
- T_K ≠ T_N;
- M = 0;
- TS-3 beyond full tiles;
- VFILL V-3 to V-5.
