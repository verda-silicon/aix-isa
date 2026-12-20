# E-S1D9 and E-RR reconciled against `aix-arch` docs/153 and docs/155; authorization labels

> **Later:** RCN-1 is answered. `aix-arch` `ce05a3e0` `docs/157` ERN-6 confirms the narrowing of E-RR 10.4 to core-local state.

**Status. Reconciliation record; nothing applied.** E-S1D9 and E-RR stay **separate erratum applications**, each to be
applied (and numbered) on its own, and neither is combined with the metadata migration or with any encoding or
metadata release. No wording in `S1D9-final-wording.md` or `reset-erratum-reconciled.md` is changed by this record.

- **Inputs, read only.** `aix-arch` `docs/153` at `7aa94583`, and `docs/155` and `docs/156` at `2bb1e175` (branch
  `arch/contract-coordination-r2`, not merged there).
- **ISA side.** `isa-s1/implementation` at `a5ba351`.
- docs/155 pinned the ISA at `145a809f`. It did not read `a5ba351`, which applied E10 to E13 and wrote the reconciled
  E-RR, the final E-S1D9 wording and PZ-1.

## 1. E-S1D9 final wording against docs/155

| docs/155 item | E-S1D9 final wording (`S1D9-final-wording.md`) | Result |
|---|---|---|
| CCR-5, per-row vectors (`VROWMAX`, `VROWSUM` `dst`, `vec` operands) | §1.1 definition (column 0, region `(M, 1)`); §1.2 (§6.6) | **consistent**; PA-1 content is contained |
| CCR-5, full-tile closure with the PV-MMA extension (LM-1, LM-10, LM-11) | §1.4 items 1, 2 and 4: `MMA`/`MMA.T` with `row0 = 0`, `wide = 0`, full `a` and `b`, and a full `acc` when accumulating, leave `acc` full. A full ACC `a` operand is the `[T_M, T_N]` slot (§1.1) | **consistent**; PA-2 (a) to (c) content is contained (checked clause by clause against `pinned-authorization-record.md` §3) |
| CCR-5, `MMA.T` with T_K = T_N = 128 | §1.5 | **consistent**; PA-3 content is contained, and §1.5 is more general (any T_K = T_N) |
| CCR-5, fused selection (PA-4 declined; OEC-7 unfused) | F-3: `VEXP2.SUM` keeps its destination and layout only; values deferred as E10 defers them | **consistent**; no fused semantics enter |
| CCR-2 (`fill(-0.0)`, `accumulate = 0` on the recurrence path) | not touched. Such a fill is folded into `accumulate = 0` and emits no `VFILL`. A `VFILL` with `imm = 0x80000000` is inside the E12 domain in any case (E12 keeps the sign of zero), so no ISA wording is needed | **no change** |
| V1R-3 (`VROWSUM` association and padding for a target profile) | not touched: reduction association stays a profile requirement (application record §3) | **consistent** |
| Rule 7 (cross-program `P-ready`) against E-RR 10.3 (c) (after reset no tile is `P-ready`) | rule 7 defers to "a reset erratum" by description, not by number | **consistent in either application order** |

**No wording change to E-S1D9 is needed.** Its application stays conditional on the owner's decision. Once it is applied
and merged, PA-1 to PA-3 lapse as `pinned-authorization-record.md` §3 states.

## 2. Reconciled E-RR against docs/153 and docs/155

| docs/153 / docs/155 item | Reconciled E-RR (`reset-erratum-reconciled.md`) | Result |
|---|---|---|
| CCR-9: E-RR (`145a809f`) 10.1 to 10.5 consistent with RSH-2, RSH-3, RSH-5; 10.3 (d) matches RSH-S3; 10.5 matches RSH-4 and RSH-S1 to RSH-S4; RRQ-1 met | carried forward unchanged, **except 10.4** | consistent |
| **10.4 delta (made at `a5ba351`, after the text docs/155 reviewed).** The earlier 10.4 said no stale effect is observable "in … the results of any later instruction". That could be read as promising memory-write quiescence, which docs/153 RSH-S1 assigns to system integration | 10.4 now limits the recovery boundary to the core's own architectural state (tiles and attributes, tokens, registers, status word). DRAM-write quiescence and resource release stay in 10.5 as open system obligations | **consistent with RSH-3 and RSH-S1 on the ISA reading. Architecture re-confirmation of the 10.4 delta is requested** (RCN-1), because CCR-9 reviewed the earlier text |
| CCR-10: RTL SR-5 (`start` clears status for every fault class) is a further predicted failure against RRP-1 and E-RR 10.2 item 1 | already listed (`reset-erratum-reconciled.md` SR-5 row): covered by 10.2 items 1 and 4. Static RTL reading only | consistent; **no RTL conformance is claimed**; FL-1 needs the RTL owner's own disposition |
| docs/156 XOM-14 ("proposed; wording review; application") | reconciled wording at `a5ba351`; not applied | status update for the architecture: wording reconciled, application pending owner decision |
| docs/156 XOM-31 (write quiescence), XOM-33 (descriptor and register reinitialization) | 10.5 and 10.3 (d) | open system obligations; unchanged |

**No wording change to E-RR is needed beyond the 10.4 delta already made.** Its application stays conditional on the owner's
decision and on RCN-1.

## 3. Authorization labels in docs/155 and docs/156 (PA-1, PA-2, PA-3, PA-5, PZ-1)

**Owner decision this round:** PA-1, PA-2 (with the P·V extension), PA-3, PA-5 and PZ-1 are **in force** for the bounded
compiler stream of `pinned-authorization-record.md` §2. PA-4 remains declined, and the fused semantics remain deferred.
The pinned record is preserved unchanged.

The architecture's records were written against `145a809f` and use labels and lapse triggers that no longer read
correctly:

| # | docs/155 / docs/156 text | Problem | ISA reading (controlling for an ISA grant) |
|---|---|---|---|
| RCN-2 | docs/156 XOM-10: PA-1 to PA-3 "lapse at E11 application" | **Label collision.** "E11" there is the old name of the S1-D9 package. In ISA numbering E11 is K-3, already applied at `fd9dd86`. Read literally, XOM-10 would say the grants lapsed | PA-1 to PA-3 lapse when **E-S1D9** is applied **and merged to main**, or is rejected. They are in force |
| RCN-3 | docs/155 CCR-5 and docs/156 XOM-12: PA-5 lapses "at E10 application, after which E10 section 3 governs" | E10 is now applied on the branch (`6371210`) as accepted wording, but it is not a validated release and must not yet be merged | PA-5 lapses when E10 is **merged to main**, or is rejected (pinned record §3). **PA-5 is in force.** There is no gap: the applied E10 `VMAX` and `VROWMAX` rows (§5.3) have the same content as PA-5 for the stream |
| RCN-4 | docs/156 XOM-38: PZ-1 "open: inherited reading, not granted" | answered after docs/156 was written | **PZ-1 is confirmed** for the bounded stream (`pinned-authorization-record.md` §4); non-zero `row0`/`col0` and G-4 stay open (XOM-13 unchanged) |
| RCN-5 | docs/156 XOM-11, XOM-15, XOM-16, XOM-39 ("proposed") | applied on the branch as E10, E11, E12, E13 | applied as accepted wording; not a validated release; not merged; the VFILL specification/metadata mismatch is open (option 2) |

These are notes for the architecture owner's next re-pin. Nothing in `aix-arch` is modified from here.

## 4. Requests

| # | To | Request |
|---|---|---|
| RCN-1 | architecture owner | re-confirm E-RR 10.4 as narrowed at `a5ba351` against RSH-3 and RSH-S1 |
| RCN-2 to RCN-5 | architecture owner | re-pin XOM-10, XOM-12, XOM-38 and the "proposed" rows to `isa-s1/implementation` at this record, with the ISA numbering of `application-record.md` |
