# B-1 accepted and applied (E13); C10-Q1 confirmed: record for the RTL owner

**To:** the RTL owner (`aix-rtl`). **Status.** The tile-write ordering clarification is applied as **E13** on the
application candidate (`d82792a`, not merged). This supersedes the "proposed" status in
`../closure/checker-handoff-b1-c10.md`, which is otherwise kept. Read (not modified): `aix-rtl` `93887d27`
(`checker-closure-results.md`, `c10p1-preregistration.md`), which cites `aix-isa` `43ec4e0` and did not yet see
`145a809`.

## 1. B-1

| | Disposition |
|---|---|
| Historical (E8, E9, and E10 to E12) | **ambiguous**, unchanged |
| From v0.1.0-E13 | an unordered cross-queue write-write conflict on a tile is non-conformant by itself (§8.2 obligation 5) |
| After a conflict | elements, valid region and `P-ready` unspecified. A later ordered write specifies **only** what it writes and sets: elements it does not write stay unspecified (E13 wording) |
| Detection | diagnostic, not a §10 fault code; hardware need not detect |
| **x040** | **unchanged**: a stopped mandatory failure, monitor class `N?`, `RW_UNORDERED` + `WAW_UNORDERED`, the read `conditional_B1`. **x047** stays as recorded under its corrected E8/E9 expectation. No classification made under E8/E9 is relabelled |
| New runs | a run classified against E13 names it ("v0.1.0-E13, application candidate, not merged" until merge) |

## 2. C10-Q1 (`c10p1-preregistration.md` §1, D-1)

> **Confirmed.** A `LOAD.*` (`LOAD.2D`, `LOAD.3D`, `LOAD.IDX`) whose execution updates the valid region of its
> `dst`, including to an empty region, is an architectural **write** of `dst` by reference for §8.2 and §8.4, whatever
> tile it produces and whether or not any element or DRAM byte is accessed (E4; E13 *Tile accesses for ordering*).

**Limits, stated in E13:**
- **Not permission to execute every zero-extent `LOAD`.** Whether a zero-extent `LOAD` form is legal is not decided;
  the classification applies wherever another clause makes the form legal and its execution updates metadata.
- **Three facts kept separate:** the access classification (ordering), the data effect (elements written: none
  here) and the metadata effect (the valid region set; `P-ready` of an ACC `dst` per the S1-D9 package rule 6 once
  applied).
- **Your RAW and WAR cases conditional on C10-Q1** (C10D-RAW, C10-WAR): under E13 their write classification is
  stated text, so a run classified against E13 may expect "N". For runs classified against E8/E9, the ISA position
  recorded at `145a809` (the classification follows from E4's by-reference checks) stands, but it is your choice
  whether to keep those expectations marked conditional; nothing already recorded is relabelled. A WAW aspect, if
  any, follows §1.

**K-R1** stays as settled: an N = 0 `MMA` writes (or reads and writes) `acc` by reference, now applied text (E11
item 2; E13).

## 3. C10-P1

Its event model (issue-time destination writes for every `LOAD.*` and every `MMA`, N = 0 included) matches the applied
classification. Whether and when to release C10-P1, and its allocation, are yours. Checker verdicts remain
debug-checker evidence, never ISA conformance (`../closure/checker-handoff-b1-c10.md` §3, CE-1 to CE-5).
`UNORDERED_DRAM_ACCESS`, any E13 diagnostic and debug-checker faults stay distinct from §10 hardware fault codes.

## 4. Other items in `93887d27` for the ISA owner

| Item | Disposition |
|---|---|
| D-5: normative K-3 wording; M = 0; masked/wide/`row0` N = 0 | K-3 applied as **E11** (`fd9dd86`). M = 0 and the masked/wide/`row0` forms stay unestablished; your form-independent repair condition stays acceptable as an implementation choice (`../closure/checker-handoff-b1-c10.md` §4) |
| Reset fault-latch scope (`reset-fault-latch-scope.md`, SR-5, SR-6, FL-1) | reconciled reset erratum: `reset-erratum-reconciled.md`. SR-5 (status cleared by `start`) is addressed by the latched-status rule. No RTL conformance is claimed; FL-1 stays your disposition |
