# K-3 disposition record: legality of `MMA` with N = 0

**Status: ISA-owner disposition for immediate handoff to the RTL owner.** It is a documentation and static
assessment only.
- The clarification proposed in §4 is **not applied**.
- An architecture-owner decision on it is requested (§5).
- No encoding, specification, metadata, simulator, RTL or other repository is changed.
- Nothing was executed.

This record stands alone. It takes priority over, and supersedes where they differ, §3 and §4 of
`fa-clarification/proposed-E12-mma-empty-product.md` (`780c53f`). Those sections cited the reference simulator as
a supporting reading. **This record does not.**

## 1. Question and report

- **Question.** Is an `MMA` whose product has N = 0 output columns explicitly legal, explicitly illegal, or
  unspecified in the pinned normative ISA?
- **Report.** The RTL owner states it at `aix-rtl` `0641809`, `docs/rtl-e8/corrective-results.md` §5 (read with
  `git show`, not modified):
  - an N = 0 `MMA` leaves operand-read activity after its completion;
  - that activity corrupts rows 0–4 of the following ordinary `MMA` (K3-1);
  - the corruption occurs with and without the K-2 repair.
- **Status of the repair.** The functional repair is blocked pending this disposition.

## 2. Pinned ISA and basis

- **Pinned ISA.** Specification revision v0.1.0-E9, main `6783f6a`. Line numbers below are of that file. The
  RTL report cites E8 `6931515`. The E8→E9 diff touches none of the clauses below: its hunks are §1, the §2.2
  table, the §5.1–§5.3 rows and §16. The answer is therefore the same at both.
- **Excluded from the basis, as instructed:**
  - **Encoding availability.** The `MMA` word has no extent field, so the encoding cannot express N at all.
  - **Simulator behaviour.** No simulator or RTL behaviour is used below.

| Clause | Text | Bearing |
|---|---|---|
| §5.4, l. 181 | `MMA acc, a, b, accumulate, wide` … "`acc (+)= a × b`" | the product is defined. No dimension is stated |
| §5.4, l. 182 | `MMA.T` … "`b` is read transposed" | the same |
| §5.4, l. 183–184 | `MMA.MASKED`; the `row0` addendum: "the tile's valid rows grow to cover the union" | the forms named |
| §2.1, l. 64 | "Partial tiles are expressed by `rows_valid`/`cols_valid` fields on the instruction … Elements outside the valid region are undefined after the instruction." | partial tiles exist. **No lower bound on any extent is stated** |
| §6.2, l. 248 | "`rows_valid`/`cols_valid` bound the DRAM access … A consumer `MMA` must use the same valid bounds" | the MMA shape follows its operands' valid regions. This is implied, not given as a formula |
| §8.4, l. 330 | `VALID_MISMATCH`: "an `MMA` consuming columns/rows beyond the producing load's valid region" | N = 0 consumes nothing beyond any region |
| E6, l. 569 | "`MMA` with `K = 0` is `BAD_SHAPE`; `K > 128` is `BAD_SHAPE` under `fixed48`" | **the only MMA dimension prohibitions.** N is not named |
| §10, l. 431, 433 | `BAD_SHAPE` is a decode fault. "Hardware faults stop all queues" | no N trigger exists |
| E4, l. 568 | "an instruction that names an untokened tile faults even if its valid region is empty and no data is read" | the text treats operands with empty valid regions as subject to the ordinary rules. It does not say that such an instruction is legal |
| §6.3, l. 252 | "Reading an ACC tile as A that is not `P-ready` is a fault (`ACC_NOT_CONVERTED`)" | an A-from-ACC requirement with no extent condition |
| §8.6.1, l. 351 | **Completion**: "all of its architectural effects have taken place — every scratchpad element and tile attribute it writes is observable by any instruction of the same core issued afterwards; every DRAM read it performs has sampled memory; …" | applies to every work instruction. Scratchpad *reads* are not listed |
| §8.6.2, l. 362–363 | 2: producer-prefix rule. 3: "the effects on any state that both access … as if `x` completed before `y` was issued" | no extent exception |
| §8.2, l. 304–305 | 1: full before read. 2: "Free before overwrite … every read of the previous contents by another queue … happens-before the overwrite" | no extent exception |
| §8.6.3, l. 378 | "then `x` completes before `y` is issued" | the same |

## 3. Decision: **unspecified**

| Category | Finding |
|---|---|
| Explicitly legal? | **No.** No clause states that N = 0, or any zero output extent of an `MMA`, is legal |
| Explicitly illegal? | **No.** E6 is the only MMA dimension prohibition, and it names K only. `VALID_MISMATCH` does not apply. §10 has no refusal or fault for N = 0, and no architectural refusal exists |
| **Unspecified** | **Yes.** The form is not prohibited, and no clause states its meaning. The general clauses (§5.4 with §2.1, §8.6) suggest a zero-work reading. The effect on `acc`'s metadata is not determined: TS-3 for the valid region, TS-1 for `P-ready`. Nor is it determined which operand requirements apply when no element is read |

"Not prohibited" is not "legal". The RTL owner's classification "legal by absence" is **a reading, not an
established permission**.

Prohibiting N = 0 is **not proposed**. It would be a retroactive semantic change, and here it would be justified
only by the RTL defect.

## 4. Smallest normative clarification (proposed; for architecture-owner decision)

Proposed as an addition to §5.4. The numbering ("E12") is assigned at acceptance. Bracketed text is a decision of
§5.

> *Empty product.*
> 1. **Definition.** For `MMA`, `MMA.MASKED` and the `row0` form, N is the number of columns of the valid region
>    of `b`. For `MMA.T` it is the number of rows of the valid region of `b`, which is read transposed.
> 2. **Legality.** An instruction with N = 0 that meets every other requirement of §5.4, §6.2, §6.3 and E6 (in
>    particular K ≥ 1) is legal.
> 3. **Zero work.** It computes no product and writes no element of `acc`. No architectural result depends on any
>    element of `a`, `b`, `mask` or `acc`. This holds with `accumulate = 0` and with `accumulate = 1`.
> 4. **Operand requirements.** Its operand references are subject to every requirement that applies to the same
>    instruction with N > 0:
>    - token obligations and the tile checks, by reference (§8.2, §8.4, E4);
>    - the K requirements (E6, `VALID_MISMATCH`);
>    - [**D-K2:** `P-ready` for an A operand in ACC (§6.3)].
> 5. **Accumulator metadata.** Its effect on the valid region of `acc` is [**D-K3**]. Its effect on `P-ready` of
>    an ACC `acc` is that of any `MMA` into that tile (TS-1).
> 6. **Completion.**
>    - It completes as any work instruction (§8.6.1).
>    - After its completion it has no further effect on any architectural state.
>    - No later instruction's result depends on it, beyond its stated effects.
>    - The producer-prefix rule (§8.6.2 rule 2), same-queue effects (§8.6.2 rule 3) and happens-before (§8.6.3)
>      apply without exception.

**What each element settles.**

| Item required | Proposed answer | Element |
|---|---|---|
| Zero-work instruction? | **yes** | 3 |
| Operand-read requirements | every reference requirement of the N > 0 form. **No element read is required.** Reading elements is permitted only insofar as no architectural result is affected | 3, 4 (D-K2) |
| Accumulator data effects | no element of `acc` is written. The content of elements outside `acc`'s resulting valid region follows §2.1 | 3, 5 |
| Accumulator metadata effects | valid region: **D-K3**. `P-ready`: as any `MMA` into the tile (TS-1; cleared under the proposed E11 rule) | 5 |
| Valid-region effects | **D-K3**. No general partial-tile rule is decided | 5 |
| Accumulating against non-accumulating | identical: zero work in both. With `accumulate = 1` no element of `acc` is read or added. No new validity check on `acc` is introduced | 3 |
| `MMA.T` | the same rule, with N taken from the rows of `b`. Nothing is said about T_K ≠ T_N | 1 |
| `MMA.MASKED`, `row0` form | the same zero-work rule. Metadata as for those forms; nothing further is decided | 1, 5 |
| Completion | §8.6.1 unchanged. With no element written, completion requires only that its attribute effects, if any, are observable. After completion it has no further effect | 6 |
| Producer-prefix | a `PUSH` after it is published not earlier than its completion (§8.6.2 rule 2), as for any instruction | 6 |
| Subsequent resource reuse | a token so published discharges §8.2 obligation 2 for `a`, `b`, `mask` and `acc`, as for any `MMA`. Another queue may then overwrite them, and that overwrite must take effect fully. A later `MMA` of the same queue must compute `a × b` of its own operands (§5.4). **K3-1 violates this requirement** | 6 |

**Not proposed, and not part of this decision:**
- zero extents of any other instruction;
- M = 0;
- partial-tile semantics in general;
- TS-3 for N > 0;
- T_K ≠ T_N;
- any change to §8.6.1's definition of completion (D-K4 is recorded as a separate, optional question).

## 5. Architecture-owner decisions requested

| # | Decision | Options | Recommendation |
|---|---|---|---|
| **D-K1** | Legality | **legal** (§4) / prohibited (a new `BAD_SHAPE` trigger) | **legal**. Prohibition would be retroactive, and is unjustified apart from the defect |
| D-K2 | `P-ready` requirement for an ACC A operand when no element is read | applies / does not apply | **applies**. It keeps every check reference-based, as E4 does |
| **D-K3** | Valid region of `acc` after an N = 0 product | (a) left as TS-3 for every `row0 = 0` MMA; (b) `(M, 0)`, so prior elements become undefined by §2.1; (c) unchanged, a true no-op on `acc` | **(a)**, the smallest: no partial-tile rule is decided. A program must not rely on `acc`'s valid region or contents after an N = 0 product until TS-3 is decided |
| D-K4 (optional, separate) | Should completion also mean that the unit's operand accesses have ended? | no change (effect-based) / strengthen §8.6.1 for all instructions | **no change here**. It is a general rule, outside K-3. The RTL may hold the stricter H-R6 as its own requirement |

## 6. Handoff to the RTL owner

**The repair is unblocked under the recommended disposition.** These requirements hold under D-K1 = legal and
under **every** option of D-K2, D-K3 and D-K4. Only a decision to prohibit N = 0 would change the repair, and that
decision is not recommended.

| # | Requirement on the v1 core | Basis |
|---|---|---|
| RQ-1 | An N = 0 `MMA` (any of `MMA`, `MMA.T`, `MMA.MASKED`, `row0`, `accumulate` 0 or 1) completes without a fault when K ≥ 1 and the other requirements hold | §4 elements 2, 3 |
| RQ-2 | **It does not change the result of any later instruction.** In particular, the next `MMA` computes `a × b` of its own operands, whatever their timing relative to the N = 0 instruction | §5.4; §4 element 6 |
| RQ-3 | It writes no element of `acc` | §4 element 3 |
| RQ-4 | Its completion, and any `PUSH` after it, keep the producer-prefix rule. Once that `PUSH`'s token is consumed, an overwrite of its operand tiles by another queue takes effect fully, and the N = 0 instruction affects nothing | §8.6.2 rules 2–3; §8.2 obligation 2 |
| RQ-5 | Its operand references go through the token checker as for any `MMA`. A metadata-only `LOAD` that produced its `b` is a write for the checker (E4; C-10 is the RTL owner's) | E4, §8.4 |
| — | Residual reads after `done` that affect no result are **not** an ISA violation by themselves (§8.6.1 is effect-based). H-R6 is the RTL owner's stricter rule. **Not starting an A fill when `n_blocks = 0` is one compliant design, not an ISA requirement** | §8.6.1 |
| — | The `acc` valid region after N = 0 is **not** a repair requirement until D-K3 is decided | §5 |

**To the compiler owner, for information:** N = 0 is unspecified, not prohibited. Do not rely on `acc` after an
N = 0 product (D-K3). Until K-3 is repaired, the v1 core corrupts a following `MMA` with a different A operand.
M2-B-0 contains no N = 0 `MMA`.

## 7. Owner decisions on this record (review of `c48b762`)

§1–§6 above are kept unchanged as the submitted record.

| # | Decision | Effect |
|---|---|---|
| §3 finding | **accepted**: under v0.1.0-E9, and identically under E8, an `MMA` with N = 0 is unspecified, neither explicitly legal nor explicitly illegal | historical status preserved. The existing ISA is not described as permitting N = 0 |
| D-K1 | **approved**: legal zero-work form, accumulating and non-accumulating. Other requirements, the K rules, completion and the producer-prefix rule stay in effect. `MMA.T` only for T_K = T_N. No generalization to M = 0, K = 0 or other instructions | clarification item 2 |
| D-K2 | **approved**: the `P-ready` requirement for an ACC A operand stays, even when N = 0. Unrelated E11 questions are not settled | clarification item 2 |
| D-K3 | **revised** from the recommendation (a) "TS-3" to: accumulator data and valid region **unchanged** | clarification item 4, with narrow exceptions to §2.1 and the `row0` union |
| D-K4 | **decided**: no universal rule that operand reads end at completion. Effect-based requirements instead. A stricter implementation invariant is acceptable. No RTL implementation is prescribed | clarification item 5 |
| RTL gate | **released** | `k3-rtl-handoff.md` |

**Supersession history.**
- `fa-clarification/proposed-E12-mma-empty-product.md` (`780c53f`) was the first draft. It was superseded where
  they differ by §4 of this record (`c48b762`).
- §4 of this record is superseded by `k3-mma-n0-clarification.md`. The substantive change is D-K3.
- All three texts are kept.

## 8. Final decision addendum (review of `499260d`)

| # | Decision | Effect |
|---|---|---|
| Historical finding and core clarification | **accepted** | unchanged |
| K-R1 | **approved**: ordinary `MMA` access classification for token ordering. Non-accumulating: an accumulator write. Accumulating: an accumulator read and write. It requires no data access and no tile-state update | clarification revision 2, item 2 |
| K-R2 | **approved**: `P-ready` of `acc` preserved; data, valid region and `P-ready` unchanged. The ordering write classification does not clear `P-ready` | item 4; E11 amendment A-K1 (rule 2 exception) |
| Scope | the zero-work rule applies only to otherwise legal and established forms. It establishes nothing for `MMA.MASKED`, `row0`, `wide` or partial tiles. `MMA.T` keeps T_K = T_N. The narrow valid-region exceptions stay | item 1; `k3-rtl-handoff.md` §2 bounds the repair obligation |
| RTL | the repair authorization remains in effect. A `P-ready` issue outside it is reported separately | `k3-rtl-handoff.md` §4 |
| S1-c | SC-10 kept as a metadata-expressiveness limitation; no schema or metadata change | `s1c-review-package.md` |

**Supersession.** Revision 1 of the clarification (`499260d`) is superseded by revision 2 where they differ. The
revision 1 statement that `MMA.MASKED`, `row0` and `wide` are in scope is withdrawn by the scope decision. It is
kept in the history.
