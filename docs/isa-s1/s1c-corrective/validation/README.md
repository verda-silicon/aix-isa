# Validation record: S1-c corrective candidate revision 2 (E9 baseline)

**Status. Budget spent once, as authorized. Every result equals its preregistered expectation. The candidate is
submitted for corrective S1-c acceptance and is not accepted.** No retry, no change between runs, no dependency
change.

| Item | Value |
|---|---|
| Candidate | `b549a50f71f9af1e880df9c98d9f23ea53dbe73a` (`isa-s1/s1c-corrective-e9`); the regenerated draft is committed as produced in `3db37f9` |
| Gate | non-author correction review: revision 1 `review-record-correction.md` (0 blocking; gate "yes" on CRV-1); revision 2 delta `review-record-correction-r2.md` (SHA-256 `af183506…0ef3`; 0 blocking, 0 significant; gate "yes") |
| Interpreter | `/Users/kevinli/miniconda3/bin/python3`, Python 3.11.4, pytest 9.2.0. Recorded in every log (review R2-2) |
| Logs | this directory. They were written outside the worktree during the runs and copied here afterwards, so VB-1's `git status` was not disturbed (review R2-1). Each exit code was captured directly, with no pipe |

| # | Execution (once) | Preregistered | Result |
|---|---|---|---|
| VB-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | only the draft export changes | **exit 0.** `git status` shows only `generated/draft/aix_isa_metadata.json`, new SHA-256 `0baece55…f9f650` (`vb1-export-metadata.log`) |
| VB-2 | `make test` | 162 passed | **162 passed**, exit 0 (`vb2-make-test.log`) |
| VB-3 | `make check-gen` | exit 0 | **exit 0** (`vb3-make-check-gen.log`) |
| VB-4 | SHA-256 and `git diff --stat 64b5e7d` of `isa_encoding.json`, `aix_isa_pkg.sv`, `aix_isa.h` | `1db05dbf…96c3`, `31bbb21b…f7b0`, `d11e6bb7…28fc`; empty diff | **equal; empty diff** (`vb4-hashes.log`) |

## Scope of this evidence

- **What it shows.** These runs cover the E9-basis corrective candidate only. The package's tests and the generated-view
  check pass on it. The encoding and the SV/C views are byte-identical to `64b5e7d`, and so to main `6783f6a`.
- **What it does not show.** Clause correspondence. That rests on the corrections and on the non-author reviews,
  which are internal reviews by the same model family: not a human sign-off and not an independent toolchain. The
  runs say nothing about E10 to E13 or any implementation.

## Open after this submission (owner decisions)

- **CRV-9.** Where RVF-12 and RVF-14 are deferred to: widen S1-D7, or open a separate S1-b follow-up.
- **CRV-13.** Whether the SETSCALE and SETMASK immediate (`s32 imm` against "Immediates are IEEE binary32") is a
  further mismatch.
- **Editorial items not changed after the gate.** Changing them would alter the validated candidate, so they stay as
  they are:
  - review R2-3: the §4 policy text and the `check_version` docstring still say only that unknown members are
    tolerated; README §10.1 (CRV-11) governs;
  - R2-4: `not-applicable` exists both as a status and as a P-ready value, now consistently defined;
  - R2-5: the description next to `$ref` on `element_semantics` is ignored by the validator.
- **Acceptance.** Corrective S1-c acceptance is the owner's decision.
