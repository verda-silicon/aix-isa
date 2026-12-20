# K-3 handoff to the RTL owner (`aix-rtl`): approved N = 0 disposition

**The K-3 functional repair gate is released, and the authorization remains in effect.** This handoff comes from
`aix-isa`, branch `isa-s1/implementation`. It modifies no other repository.

- **Revision.** Updated after the final decision addendum (K-R1, K-R2, scope). The first version is at `499260d`.
- **Clarification.** `k3-mma-n0-clarification.md` (revision 2) holds the exact proposed wording. That wording is
  under review and not yet applied to the specification. The decisions below are approved, so the repair need not
  wait for it.
- **Reports addressed.** `aix-rtl` `0641809`, `docs/rtl-e8/corrective-results.md` §5; and, read statically,
  `f2f5f2a` (`rtl-e8/closure`): `docs/rtl-e8/k3-analysis.md`, `c10-analysis.md`, `reset-recovery.md`,
  `closure-results.md` §11. Those documents cite `aix-isa` `780c53f`; they predate `499260d` and this revision.

## 1. Two texts, kept distinct

| | Historical: v0.1.0-E8 (`6931515`) and v0.1.0-E9 (`6783f6a`) | Approved, prospective: the K-3 clarification |
|---|---|---|
| N = 0 legality | **unspecified**: not explicitly legal, not prohibited (`k3-mma-n0-disposition.md` §3) | **legal**, zero-work, for established forms only |
| Basis | no clause names it; E6 prohibits only K = 0 and K > 128 under `fixed48` | owner decisions D-K1 to D-K4, K-R1, K-R2 |

Your earlier classification, "legal by absence", is superseded. The ISA did not permit N = 0. It becomes legal from
the clarification onward. Your own reading at `f2f5f2a` ("absence of a prohibition is not treated as permission")
agrees with the historical status.

## 2. Bounded scope of the repair obligation

The requirements apply to these forms only, each with `accumulate` 0 or 1:

| Form | In the repair obligation? |
|---|---|
| `MMA`, `row0 = 0`, `wide = 0`, `acc` in ACC or STATE, `a` in INP or ACC | **yes** |
| `MMA.T` with T_K = T_N (v1: 128 = 128) | **yes** |
| `MMA.MASKED`; `row0 ≠ 0`; `wide = 1`; partial-tile forms not otherwise established; `MMA.T` with T_K ≠ T_N | **no.** The clarification establishes nothing for them, and the repair obligation does not extend to them |

RQ-6 (no contamination) protects the *following* instruction. It applies whenever that following instruction is
itself established, whatever the form of the N = 0 instruction before it. An implementation must never let any
instruction corrupt a later legal one (your `k3-analysis.md` §2 states the same).

## 3. Requirements for the v1 core

| # | Requirement | Clarification item |
|---|---|---|
| RQ-1 | **Legal.** An N = 0 instruction in scope that meets every requirement of the N ≥ 1 form completes without a fault | 1, 2 |
| RQ-2 | **Operand requirements unchanged.** The operand domains still apply. K = 0, and K > 128 under `fixed48`, remain `BAD_SHAPE` (E6). K agreement still applies (`VALID_MISMATCH`). An A operand in ACC must be `P-ready`, otherwise `ACC_NOT_CONVERTED`. The metadata-only `LOAD` that produced `b` is a write (E4) | 2 |
| RQ-2a | **Ordering classification (K-R1).** For token ordering and the §8.4 checks, `acc` is **written** when `accumulate = 0`, and **read and written** when `accumulate = 1`, by reference, exactly as for N ≥ 1. This is an architectural ordering obligation. It requires **no** physical access to `acc` and **no** tile-state update. A checker that infers writes from data traffic must still record this write (your C-10; the MMA half of C10-P1's "MMA with N = 0 into `acc`" is settled by this. The empty-extent `LOAD` half, earlier E12 part (b), is **not** decided here) | 2 |
| RQ-3 | **Zero work.** No accumulator element is computed or written. No operand element needs to be read | 3 |
| RQ-4 | **Accumulator data and valid region preserved.** Unchanged, for accumulating and non-accumulating forms. Valid elements stay valid, invalid stay invalid, no new valid element appears | 4 |
| RQ-4a | **`P-ready` preserved (K-R2, new).** For `acc` in ACC, `P-ready` is unchanged: set stays set, clear stays clear. The ordering write of RQ-2a does not clear it | 4 |
| RQ-5 | **Completion.** The instruction completes, and any following `PUSH` publishes, under the existing rules: completion (§8.6.1) and the producer-prefix rule (§8.6.2). After completion it leaves no pending architectural effect | 5 |
| RQ-6 | **No contamination.** The following ordinary `MMA` uses its own operands and produces its own correct result (§5.4), whatever its timing. **K3-1 (rows 0–4) violates this** | 5 |
| RQ-7 | **Safe reuse.** Once the token is consumed, an overwrite of the N = 0 instruction's operand tiles by another queue takes full effect. Residual activity has no observable effect on those resources, or on any other | 5 |

## 4. Static observation on candidate R-A (not a prescription)

`k3-analysis.md` §5 describes R-A (go from `S_SETUP` to `S_META` when `m == 0 || n == 0`) and says: "The
`S_META` write of `acc`'s valid region and `pready` is unchanged: rows M, cols 0 (or per-slot for `wide`), as for
any MMA of the same form."

Read against the approved disposition:

- Writing the valid region as rows M, cols 0 would **replace** `acc`'s valid region. RQ-4 requires it unchanged.
  RQ-4 was already part of the released requirements (D-K3, `499260d`), so this is within the authorized repair.
- Writing `pready` in `S_META` may clear or otherwise change it. RQ-4a requires it unchanged. RQ-4a is new.
- **Instruction.** If preserving `P-ready` (RQ-4a) exposes an RTL implementation issue **outside** the authorized
  K-3 repair, report it **separately**; do not fold it into the K-3 repair. Whether it is outside is yours to
  determine.
- R-A's M = 0 branch is outside the obligation (M = 0 is not decided). Whether R-A takes it is your design choice;
  no behaviour for M = 0 is required or endorsed.

## 5. What is not required

- **Any particular zero-work implementation.** R-A, R-B, gating the fill engine, or giving `S_SETUP` resets
  precedence are all possible. None is prescribed.
- **The end of every internal operand-read signal at completion.** Residual internal activity is permitted only
  if RQ-4 to RQ-7 hold.
- **H-R6 / FP-4.** Your stricter no-residual-read invariant is acceptable as your own requirement.
- **Physical accumulator access.** RQ-2a is an ordering classification only.

## 6. Not decided; do not depend on these

- M = 0, other zero extents (empty-extent `LOAD` as a write: earlier E12 part (b)), partial tiles, `MMA.MASKED`,
  `row0 ≠ 0`, `wide = 1`, T_K ≠ T_N, and N for a wide product;
- TS-3 for N ≥ 1; B-1, B-2, B-4, B-6, B-7;
- the reset contract (R-2) and drain versus abort (R-4): see `reset-recovery-coordination.md`. They are
  coordinated with the architecture owner and not decided.

**Later (semantic errata closure):** the K-3 wording is final (`k3-mma-n0-clarification.md` §9). B-1, C-10 and your
applicability review (`36d43e4`) are answered in `closure/checker-handoff-b1-c10.md`; the reset proposal is
`closure/reset-recovery-erratum-proposal.md`.

Your existing evidence stays as recorded: K3-1, K3-1b, K3-2, K3-3, the closure-release vectors and the
preregistered FP-4. Nothing is requested to be run from here. Whether to run anything is your decision.
