# K-3 handoff to the RTL owner (`aix-rtl`): approved N = 0 disposition

**The K-3 functional repair gate is released.** This handoff comes from `aix-isa`, branch
`isa-s1/implementation`. It modifies no other repository.

- **Clarification.** `k3-mma-n0-clarification.md` holds the exact proposed wording. That wording is under review
  and not yet applied to the specification. The decisions below are approved, so the repair need not wait for it.
- **Report addressed.** `aix-rtl` `0641809`, `docs/rtl-e8/corrective-results.md` §5.

## 1. Two texts, kept distinct

| | Historical: v0.1.0-E8 (`6931515`) and v0.1.0-E9 (`6783f6a`) | Approved, prospective: the K-3 clarification |
|---|---|---|
| N = 0 legality | **unspecified**: not explicitly legal, not prohibited (`k3-mma-n0-disposition.md` §3) | **legal**, zero-work |
| Basis | no clause names it; E6 prohibits only K = 0 and K > 128 under `fixed48` | owner decisions D-K1 to D-K4 |

Your earlier classification, "legal by absence", is superseded. The ISA did not permit N = 0. It becomes legal from
the clarification onward.

## 2. Requirements for the v1 core

These apply to `MMA`, `MMA.MASKED`, the `row0` form and `MMA.T` (T_K = T_N), each with `accumulate` 0 or 1.

| # | Requirement | Clarification item |
|---|---|---|
| RQ-1 | **Legal.** An N = 0 instruction that meets every requirement of the N ≥ 1 form completes without a fault | 2 |
| RQ-2 | **Operand requirements are unchanged.** The operand domains still apply. K ≥ 1 and K ≤ 128 under `fixed48` remain `BAD_SHAPE` (E6). K agreement still applies (`VALID_MISMATCH`). An A operand in ACC must be `P-ready`, otherwise `ACC_NOT_CONVERTED`. The token obligations and checker treatment apply by reference, with `acc` treated as written, or read and written when accumulating. The metadata-only `LOAD` that produced `b` is a write (E4). Checker modelling (C-10) is yours to decide | 2 |
| RQ-3 | **Zero work.** No accumulator element is computed or written. No operand element needs to be read | 3 |
| RQ-4 | **Accumulator preserved.** The data and valid region of `acc` stay unchanged, in all four slots for `wide`. Valid elements stay valid, invalid elements stay invalid, and no new valid element appears. This holds for accumulating and non-accumulating forms, and with `row0` (no row union) | 4 |
| RQ-5 | **Completion.** The instruction completes, and any following `PUSH` publishes, under the existing rules: completion (§8.6.1) and the producer-prefix rule (§8.6.2). After completion it leaves no pending architectural effect | 5 |
| RQ-6 | **No contamination.** The following ordinary `MMA` uses its own operands and produces its own correct result (§5.4), whatever its timing. **K3-1 (rows 0–4) violates this** | 5 |
| RQ-7 | **Safe reuse.** Once the token is consumed, an overwrite of the N = 0 instruction's operand tiles by another queue takes full effect. Residual activity has no observable effect on those resources, or on any other | 5 |

## 3. What is not required

- **Any particular zero-work implementation.** Skipping the A fill when `n_blocks = 0`, gating the fill engine,
  or giving `S_SETUP` resets precedence are all possible. None is prescribed.
- **The end of every internal operand-read signal at completion.** Residual internal activity is permitted only
  if RQ-4 to RQ-7 hold.
- **H-R6.** Your stricter no-residual-read invariant is acceptable as your own requirement.

## 4. Not decided; do not depend on these

- the `P-ready` attribute of an ACC `acc` after an N = 0 `MMA` (K-R2, with E11);
- M = 0, other zero extents, partial tiles, T_K ≠ T_N, and N for a wide product.

Your existing evidence stays as recorded: K3-1, K3-1b, K3-2, K3-3 and the preregistered FP-4. Nothing is requested
to be run from here. Whether to run anything is your decision.
