# Checker handoff to the RTL owner: B-1 and C-10 dispositions, and the K-3 applicability review

> **Later:** B-1 applied as E13 and C10-Q1 confirmed: `../application/checker-acceptance-b1-c10q1.md`.

**Status. ISA-owner dispositions for the RTL owner, given before any new checker characterization is interpreted
as ISA conformance evidence.** Documentation only. `aix-rtl` is read only.

- **Reports addressed** (`git show`, not modified): `aix-rtl` `36d43e4` — `docs/rtl-e8/k3-clarification-applicability.md`
  (AD-1, AD-2); `closure-continuation-results.md` (`76902df`) §5.3 (x040), §7 (C-10), §13–§14; `closure-results.md`
  §9, §11; `c10-analysis.md`; `docs/assessment/rtl-e8-conformance-assessment.md` l. 475 (B-1).
- **ISA texts referred to:** the tile-write ordering clarification (`tile-write-ordering-clarification.md`, E-TW,
  proposed); the K-3 clarification revision 2 (`../k3-mma-n0-clarification.md`, final wording, not applied); E9
  (normative).

## 1. B-1: unordered cross-queue WAW on a tile

| | Disposition |
|---|---|
| **Historical (E8, E9)** | **ambiguous.** §8.2 defines conflicts for DRAM only; the tile obligations cover read-after-write and write-after-read. Neither "non-conformant by itself" nor "only when a later read observes it" is the E8/E9 meaning |
| **Prospective (E-TW, once applied)** | **non-conformant by itself.** Two writes of one tile by different queues must be ordered by happens-before whether or not the tile is read. After an unordered conflict, the tile's contents, valid region and `P-ready` are unspecified |
| Detection | a checker diagnostic, never a §10 fault code; hardware need not detect it |
| **Existing evidence** | **not relabelled.** x040 (CK2-D2 `f1-tc1`) stays a stopped mandatory failure with monitor class `N?` and diagnostics `RW_UNORDERED` + `WAW_UNORDERED`, the read `conditional_B1`, exactly as recorded. Every earlier `conditional_B1` classification keeps that label |
| New characterizations | a run classified against E-TW must say so ("classified under proposed E-TW, not applied"). The monitor's WAW mode may default to "non-conformant" for such runs. Runs classified under E8/E9 keep `conditional_B1` |

**Your x040 expectation correction (§14.1).** Whether to re-preregister CK2-D2 as `N?` / `RW_UNORDERED` +
`WAW_UNORDERED` is your decision. Under E-TW the write-write conflict is itself a non-conformance; under E8/E9 it is
`conditional_B1`. Either expectation must name the ISA text it is computed against.

## 2. C-10: metadata-only writes

| Question (yours) | Disposition |
|---|---|
| Is a `LOAD.*` with an empty extent that **sets the valid region** of `dst` a write of `dst` for §8.2/§8.4, whatever tile it produced? | **yes, confirmed.** By E4 (checks on references) already under E9, and stated explicitly in E-TW §2.2. This applies to every such `LOAD`, not only one that produced a `b` (the narrower `c48b762` RQ-5) |
| Does that make a zero-extent `LOAD` legal? | **no.** The classification states ordering only. Whether a zero-extent `LOAD`, or any other zero-extent form, is legal is not decided here |
| K-R1: is an N = 0 `MMA`'s `acc` a write when nothing of it is written? | **yes**: a write (non-accumulating) or a read and write (accumulating), by reference (K-3 item 2). No physical access and no tile-state change follows from it |
| Does C10-P1 (issue-time destination-write events, every `MMA` including N = 0, all four slots when `wide`) match the architectural classification? | **its event model matches** E4, E-TW §2.2 and K-3 item 2 for the forms covered. Whether to adopt it, and its allocation, are yours. The ISA does not prescribe a checker design |
| `wide` slots in C10-P1 | an ordering record for all four slots is consistent with the classification. It does not make `wide = 1` an established N = 0 form (K-3 item 1) |

**Status of C-10 itself.** It is a debug-checker observability defect, not an RTL datapath defect and not an ISA
question. Its existing results x041–x046 are debug-checker evidence and stay as recorded.

## 3. When a checker characterization may be cited as ISA conformance evidence

None of these is satisfied today; they are the conditions, not a release.

| # | Condition |
|---|---|
| CE-1 | The ISA text the verdicts are computed against is named: E9 (normative), or a named proposal (E-TW, K-3 revision 2), marked "not applied" until application |
| CE-2 | The checker's write and read classification matches that text: by reference (E4), metadata-only writes included (C-10 corrected or modelled), N = 0 `MMA` `acc` writes included (K-R1), WAW per E-TW or marked `conditional_B1` |
| CE-3 | Every verdict is mapped to the ISA class it supports (conformant / non-conformant / conditional), and the mapping is preregistered |
| CE-4 | Checker verdicts are reported as debug-checker evidence. `UNTOKENED_*`, `VALID_MISMATCH` and `ACC_NOT_CONVERTED` are simulator-only (§10); a debug checker fault is not a §10 hardware fault; `UNORDERED_DRAM_ACCESS` and any E-TW diagnostic are diagnostics, not fault codes |
| CE-5 | An implementation's conformance is never inferred from checker acceptance alone (§8.4: the tile checks are sufficient, not necessary; and RTL is tested with conformant streams) |

## 4. K-3 applicability review (`k3-clarification-applicability.md`)

| Your item | ISA response |
|---|---|
| AD-2 (`P-ready` preserved) satisfied by R-A′ (no metadata field written) | **noted, consistent with K-3 item 4 and RQ-4/RQ-4a.** Your limit is correct: "no field written" is observed; survival of `P-ready` = 1 is static. The optional directed control is yours to decide; nothing is requested |
| AD-1 matches the queue protocol and the monitor; the checker write side does not record it (C-10) | **agreed**; §2 above |
| No preregistered expectation changes | noted |
| **R-A′'s condition is form-independent** (`MMA.MASKED`, `wide`, `row0` with N = 0 take the same zero-work path), unverified and unclaimed; reviewer confirmation requested | **acceptable as an implementation choice within the repair authorization.** The ISA repair obligation is bounded to the established forms (`../k3-rtl-handoff.md` §2) and is not extended. Taking the same zero-work path for unestablished forms is not prohibited, establishes no semantics for them, and is not evidence of conformance for them. RQ-6 (no contamination of a following established instruction) is protected by it. Keep them unverified and unclaimed, as you state |
| M = 0 (R-A′ requires `m != 0`) | M = 0 remains undecided. No behaviour is required or endorsed |

## 5. Not decided here

B-2, B-4, B-6, B-7; TS-3 for N ≥ 1; M = 0; the reset contract (see `reset-recovery-erratum-proposal.md`); drain
versus abort (R-4, in that proposal).
