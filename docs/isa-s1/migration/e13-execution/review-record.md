# E13 migration: non-author review record (before the validation budget)

**Reviewer limits.** An agent of the same model family as the author: internal non-author review; not human
sign-off; not independent-toolchain verification. Read-only: nothing from `aix_isa` was imported or run (no `make`,
`pytest` or `python -m aix_isa`). Checks used `git show`/`git diff`, file reads and standard-library scratch
replicas run with `python3 -I` outside the repository (`replica.py` and `tests_replica.py` run text copies of the
`semantics.py` functions and of the test functions; `count.py` counts tests). The report is recorded as returned,
reformatted for this file.

**Inputs reviewed.** Preregistration `README.md` and plan revision 2 at `bc5ee26`; INT-1 `27232fe` (parents
`320de49`, `aaa21e95`); MIG-1 `be21aff` (whole diff, `apply_migration.py`, `applied-edits.tsv`, 53 edits); MIG-2
`ee3dfe5` (whole `tests/` diff); `spec/aix-isa-v0.1.md` at HEAD (v0.1.0-E13); `semantics.py`,
`metadata.schema.json` (0.2.0), `__main__.py`, `generate.py`, `Makefile`, all of `tests/` at HEAD; baseline
`aaa21e95` data, schema, tests and corrective validation logs. **Not reviewed:** `docs/isa-s1/release-prep/*`.

**Facts checked.**
- Input hashes at `bc5ee26` are exactly those of README §3; only three files under `python/`, `tests/`,
  `generated/` differ from `aaa21e95`.
- MEX-1 to MEX-4 and MEX-6 hold (ancestors, merge base `64b5e7dc`, disjoint paths, main = origin/main = `6783f6a0`).
- Replicas of `schema_validate` (`$defs.semantics`) and `cross_check` pass on the migrated source; the control on
  `aaa21e95` also passes.
- Status counts 306 / 197 / 10 / 21; completeness 6 / 27 / 7 / 0, as README §3.
- `access_summary` output byte-identical between `aaa21e95` and `bc5ee26`.
- Every SEM-, spec- and summary-dependent test passes in replica at HEAD, including TC-2, TC-3, TC-4, TN-2, TN-3,
  TN-4, `KNOWN_TABLE_BROADER`, the 12 index-based cross_check mutations, kind requirements, completeness,
  contradictions, faults and the specification-revision binding. Every index-based mutation target in
  `test_malformed_exports_are_rejected` and `test_cross_check_rejects_inconsistent_sources` is in a record MIG-1 did
  not touch.
- Count: 58 + 10 in the two S1-c files against 55 + 10 at `aaa21e95`; every other test file byte-identical;
  162 − 65 + 68 = **165**.
- Between `aaa21e95` and HEAD the specification changes only §2.1, §5.3, §5.4, §8.2, §8.4, §9/§9.1 and §16; none of
  the tables parsed in §1, §2.2, §4, §8.1 or §12 changed.

## Findings

| ID | Severity | Location | What is wrong | Consequence | Recommended fix |
|---|---|---|---|---|---|
| MRV-1 | **blocking** | README §4, VB-4 | `git diff --stat 6783f6a --` over the three files cannot be empty: `isa_encoding.json` does not exist at `6783f6a` (S1-b added it in `b7b2724`); the diff prints `isa_encoding.json \| 1291 +++`. Plan §7 diffs only the two views against main; the corrective VB-4 diffed against `64b5e7d` | VB-4 fails by construction after VB-1 to VB-3 are spent | Amend §4 before VB-1 (docs only): the two views against `6783f6a`; all three against `aaa21e95` (optionally `64b5e7d`) |
| MRV-2 | significant | worktree; §4 preamble; VB-1 stop condition | two uncommitted doc edits after `bc5ee26`; this record will be new | the VB-1 "any other changed or new path" stop fires | commit everything before VB-1; record `git status --short` empty in the VB-1 log |
| MRV-3 | significant | §4, VB-2 | "the summary line exactly `165 passed`" while pytest prints `165 passed in N.NNs` | ambiguous stop rule | exit 0, last line `^165 passed in [0-9.]+s$`, no failed/error/skipped/xfailed/xpassed/warning/deselected count |
| MRV-4 | minor | §2.1 "No other departure" | undeclared, clause-backed wording: (a) `outside-domain` adds "(E12)" and the illegal-forms sentence; (b) the MG-E11-2/3 notes name the constraint and add "N is runtime-derived…"; (c) the AT-7 note adds "Narrowed in place by E12 (MQ-3)"; (d) the `VMAX` statement follows the E10 row order | the departure list overstates its own accuracy; no fact asserts beyond a clause | declare them (docs only) |
| MRV-5 | minor | `n-zero-zero-work` (three MMA records) | E11 conditions on "established by the other provisions of this specification"; the data says "established by other facts of this record". With `acc` `p_ready` unresolved (TS-1) the condition is never met from the metadata | fail-closed (asserts less than E11), but unusable from the metadata alone | declare now; restore the clause wording in a later authorized round |
| MRV-6 | minor | TN-2, TN-3 | TN-2's atom half is implied by the closed atoms and `cross_check` at load; TN-3's identifier allowlist lets "accuracy A2", "within x128 of", "bound E2", "error of R1" through (it catches "−127", "128", "2⁻¹²⁸", "1e-3", "2^-7", "+0.5", "−0.0", "0x7FC00000", "0.5%") | weaker than their names, not vacuous (TN-3 checks 19 strings; the TN-2 constraint half and TN-4 are meaningful) | record as a limitation; explicit token list later |
| MRV-7 | minor | `outside-domain` | lists the row-tile and INT32 forms, not the zero-extent forms (carried only by the AT-7 cases) | a reader may take the list as exhaustive | later round |
| MRV-8 | minor | MMA family `acc` `effect` | stays `write`/`read-write` with no N = 0 note; consistent with MG-E11-5 and MQ-5 | could be misread as a per-instance effect | consider in S1-D11 |
| MRV-9 | editorial | `VEXP2.SUM` numerics; constraint text; GR-1 | (a) "accuracy is given by … §9.1" (§9.1 is special values); (b) "P-ready … unchanged" without "for acc in ACC"; (c) GR-1's E11 sentence is unconditional, mirroring the §2.1 parenthetical | none operational | later round |

## Verdicts

- **Q1 (edits match the plan; nothing beyond the clauses): AGREE**, subject to MRV-4 and MRV-5. Every hunk maps to a
  logged edit and every edit to an MG-, R2- or MEX-D item; the E10, E11, E12 and E13 facts follow the clause text;
  E10-R1, PA-1/2/3/5, PZ-1, NC-*, SRQ-1, E-RR and E-S1D9 are absent from the data; no basis beyond E13.
- **Q2 (data effects vs ordering classification): AGREE.** GR-10 is separate and claims no correspondence with
  `effect`; GR-6 absent; no `effect` value changed; `semantics.py` byte-identical; summary identical.
- **Q3 (schema 0.2.0 and `cross_check`): AGREE.**
- **Q4 (all tests pass; 165): AGREE.** Export-dependent tests pass once VB-1 has run and MIG-3 is committed.
- **Q5 (no weakening; new tests meaningful): AGREE**, with MRV-6.
- **Q6 (VB-1, VB-3, VB-4 hold): DISAGREE on VB-4 as written (MRV-1); AGREE on VB-1 and VB-3.** `export-metadata`
  writes only the draft; `generate.py` does not import `semantics`; the encoding is unchanged.
- **Q7 (exact commands and stop rule): DISAGREE until MRV-1 and MRV-3 are restated.**

**Gate: no.** Blocking: MRV-1. Once MRV-1 and MRV-3 are corrected in the preregistration (docs only; no change to the
data, tests or §3 input hashes) and the worktree is committed clean (MRV-2), the budget may be spent as preregistered.
MRV-4 to MRV-9 do not block.

## A1. Delta confirmation of amendment A1

The same reviewer, same limits, read-only, reviewed only `git diff -- docs/isa-s1/migration/e13-execution/README.md`
against `bc5ee26`.

1. **MRV-1 fixed.** VB-4 diffs the two views against `6783f6a` and all three files against `aaa21e95` and `64b5e7d`;
   all three diffs are empty on the current tree; the three hashes are unchanged; plan §7 is followed.
2. **MRV-3 answered.** `^165 passed in [0-9.]+s$` matches the form of the baseline line (`162 passed in 0.69s`); the
   forbidden-count list adds `xpassed` and `deselected`, read as "no such count".
3. **MEX-D8 to MEX-D10 declare MRV-4 and MRV-5 accurately.** MRV-A1-1 (editorial): the MEX-D9 Plan cell did not name
   MG-E10-3 for the `VMAX` reordering. **Fixed by the author before commit** (docs only).
4. **§6 records MRV-6 to MRV-9 faithfully**, with no softening.
5. **Data, tests and §3 hashes unchanged** (`git diff --stat bc5ee26 -- python tests generated` empty).

Precondition MRV-2: the four doc files must be committed and `git status --short` empty before VB-1.

**Gate: yes**, once those files are committed and the worktree is clean.

## VB-4-R. Review of the corrective VB-4 preregistration and script (at `7509ced`)

The same reviewer, same limits, read-only; `vb4r.sh` was not run. Its `check()` and `one()` functions were copied
unchanged into a throwaway repository under the scratchpad to test the failure modes.
- Every path is a literal quoted argument; `bash -n` passes; no CR characters.
- A missing file fails all 7 of its checks. An empty file fails `nonempty` and `bytes-equal`. An absent reference
  blob fails `ref-blob` and `bytes-equal`. An unwritable temporary directory fails `bytes-equal`. `cmp -s` catches
  byte differences. The hash must match `^[0-9a-f]{64}$`.
- The expected blobs and SHA-256 values agree at `154e9e3`, `aaa21e95`, `64b5e7d` and HEAD, and the two views at
  `6783f6a`. `isa_encoding.json` is absent at `6783f6a`.
- The count of 35 is right and enforced.
- The non-docs and worktree checks are correct (between the candidate and HEAD only 8 files under
  `docs/isa-s1/migration/e13-execution/` changed). Limitation: a `git diff` error would read as 0, but only with a bad
  candidate id or a wrong directory, and either makes the run fail elsewhere.
- **Findings, neither blocking:**
  - MRV-R1 (minor): `mktemp` is not checked; record with `ls -d` that the scratchpad exists before the run.
  - MRV-R2 (minor): the exit status went to the terminal, not to the log.
  - **Both are addressed in the preregistration's §2 command before the run** (docs only).

**Gate: yes.**

