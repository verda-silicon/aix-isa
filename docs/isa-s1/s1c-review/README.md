# S1-c non-author review (SRV-1 to SRV-9) and reproduction (SRV-10): E9 candidate

**Status. Review completed; S1-c NOT accepted.** The review does not pass: SRV-3 and SRV-6 fail their pass criteria,
and three discrepancies are classed blocking. S1-c acceptance is the owner's decision. S1-d and S1-e are not started. No
artifact was changed during or after the review.

| File | Content |
|---|---|
| `review-record.md` | the reviewer's record, **verbatim** (SHA-256 `8fa663f8…6def`). Paths inside it point to the review scratch area, which is not kept |
| `srv10/srv10-make-test.log` | SRV-10 `make test`, one invocation, full output |
| `srv10/srv10-make-check-gen.log` | SRV-10 `make check-gen`, one invocation, full output |
| `srv10/srv10-artifact-hashes.txt` | SHA-256 of the 11 package artifacts in the pinned workspace before the runs |

## 1. Pins

| Item | Value |
|---|---|
| Candidate | aix-isa `64b5e7dc3d90422b34edbf47ed4cb977540f7be4` (S1-c draft). `python/`, `tests/`, `generated/`, `spec/`, `Makefile` and `pyproject.toml` are tree-identical at `1c687d6` and `145a809f` (`git diff --quiet`) |
| Basis | the specification at `6783f6a` (v0.1.0-E9), SHA-256 `20d0e3ed…77c6`, equal to the workspace copy |
| Artifacts | all 11 SHA-256 of `../s1c-review-package.md` §2 equal: in the workspace, at `64b5e7d` and at branch head |

## 2. Reviewer and its independence

- **Who reviewed.** A separate agent instance was given only the artifacts, the review documents and the rules. It
  received no authoring context and none of the author's conclusions.
- **What it did.** It edited nothing and asked the author no questions.
- **Limit on independence, stated plainly.** That instance is the same model family as the author of S1-b, S1-c and
  these records, and no human reviewer took part. Whether that meets the owner's "non-author" requirement is the
  owner's call. If it does not, this record still serves as a findings list for a human reviewer.

## 3. SRV-10 (authorized this round): evidence for the E9 S1-c candidate only

| Run | Workspace | Result |
|---|---|---|
| `make test`, once | `git archive` of `64b5e7d`, in a session scratch directory, outside the repository | **142 passed**, exit 0 (Python 3.11.4, pytest 9.2.0) |
| `make check-gen`, once | the same | **passed**, exit 0. `aix_isa_pkg.sv`, `aix_isa.h` and the draft metadata had the same hashes after the runs |
| `python -m aix_isa export-metadata`, compared byte for byte | — | **not run**: outside the authorized budget (two invocations). The export determinism of `test_export_is_deterministic_and_the_committed_draft_is_current` ran inside `make test` |

There was no retry and no dependency change. **These results reproduce the recorded S1-c result (142 passed) and say
nothing about v0.1.0-E13 or the branch head.** That the tests pass is not evidence against the review findings: SRV-3
and SRV-6 concern clause correspondence and labelling, which no test checks.

## 4. Outcome by step (from `review-record.md`)

| Step | Result |
|---|---|
| SRV-1 hashes | pass |
| SRV-2 migration MG-1 to MG-7 | pass with findings (RVF-11: the second decoder does not cover several field kinds) |
| SRV-3 clause correspondence | **fail**. Of 84 sampled rows (88 facts): 54 OK, 8 imprecise basis, 21 beyond their clause, 1 wrong |
| SRV-4 open items | pass with findings (no orphan; seven items are defined only inside the artifact) |
| SRV-5 absence against permission | pass with findings |
| SRV-6 effect separation | **fail** (`access_summary` unlabelled; RVF-9) |
| SRV-7 runtime predicates | pass with findings |
| SRV-8 numerics | pass with findings |
| SRV-9 dispositions | SC-4 **disagree**; SC-1, SC-2, SC-3, SC-5 to SC-10 **amend**; none agreed unchanged |

**Discrepancies.** 35 in all: 3 blocking, 8 significant, 20 minor, 4 editorial. The blocking ones:
- **RVF-2.** Eleven extent facts are established beyond §5.3, against the metadata's own open item TS-2.
- **RVF-3.** Three `BAD_SHAPE` attributions have no E9 clause. One of them is on `VCVT`, whose fault list is empty.
- **RVF-4.** `LOAD.IDX` scales are `in-row` for every qualifier, which is wrong for `f8.t`.

## 5. Author's written response

The author answers in writing and changes nothing during the review.

- **Spot-check.** Before recording, the author checked RVF-2, RVF-3 and RVF-4 against the data at `64b5e7d`.
  - `VSUB` `src` extent is `established`, basis §5.3, default `operand-valid`. The E9 §5.3 row says only "Row-broadcast
    elementwise".
  - `VCVT` `faults` is `[]`, while its `row0-taller-destination` constraint names `BAD_SHAPE`.
  - `LOAD.IDX` `dram.scales` defaults to `in-row` for every qualifier other than the two M-6 cases.
  - All three match the record. The author does not dispute any finding.
- **Dispositions.** These are the owner's. The author proposes none here, beyond noting the consequences in §6.
- **SC-4.** The reviewer's disagreement is accepted as a correction of the author's proposed label. The summary is
  computed from operand data effects and domains, not from an ordering classification, so the label proposed in
  `../closure/s1c-dispositions-and-review-plan.md` would be inaccurate.

## 6. Consequences

| For | Consequence |
|---|---|
| S1-c acceptance | the record supports **not accepting S1-c as it stands**. The owner may accept with waivers, or require a corrective S1-c revision. A corrective revision would be a metadata change against E9, which needs its own authorization and validation budget |
| The E9-to-E13 migration plan | its precondition (S1-c accepted) is not met. Its §8 lists which planned changes depend on which findings (RVF-1, RVF-2, RVF-9, RVF-10; SC-4, SC-5, SC-9) |
| The recorded S1-c result | 142 passed is reproduced (SRV-10). The clause-correspondence claim of SC-6 is not supported until RVF-2 to RVF-6 are corrected or waived |
