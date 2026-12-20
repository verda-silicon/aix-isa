# Validation record: E9-to-E13 metadata migration

> **Later: VB-4-R passed.** The owner accepted VB-1 to VB-3 within scope, did not waive VB-4, and authorized one
> corrective execution, VB-4-R (`../vb4r-preregistration.md`, reviewed, gate "yes"). It ran once at `df46298`:
> **36 / 36 checks PASS, exit 0** (`vb4r.log`). The three files exist and are non-empty. Their SHA-256 and git blobs
> equal the preregistered values at the candidate `154e9e3`, at the corrective baseline `aaa21e95` and at `64b5e7d`.
> The two views are byte-identical (`cmp`) to main `6783f6a`; `isa_encoding.json` is absent at main, as expected.
> Nothing outside `docs/` changed after the candidate. **The original VB-4 failure below is preserved unchanged.**

**Status. Budget spent once, as authorized. VB-1, VB-2 and VB-3 equal their preregistered expectations. VB-4
FAILED: it was not executed as preregistered, and it produced no valid comparison. The failure is the author's
execution error. It is preserved as a failed result. It is not retried, repaired or replaced inside this budget.**
The candidate is submitted for acceptance with this failure on record.

| Item | Value |
|---|---|
| Candidate | `154e9e37cb2150a087c09d99f285505fc68c88ca` (MIG-3), on `2a37565` (preregistration with amendment A1; review gate "yes") |
| Interpreter | `/Users/kevinli/miniconda3/bin/python3`, Python 3.11.4, pytest 9.2.0; shell zsh |
| Logs | this directory. Written outside the worktree during the runs and copied here afterwards. Exit codes were captured directly, with no pipe |

| # | Execution (once) | Preregistered | Result |
|---|---|---|---|
| VB-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` on `2a37565`, with the worktree clean (`status before: []`) | exit 0; only the draft changes | **as expected.** Exit 0; `git status --short` shows only ` M generated/draft/aix_isa_metadata.json`; new SHA-256 `ee8ca1b91ac28e78e521a4d7d4bf26ae3a6e4cb856268c2c5017181947624721`. Committed as produced in MIG-3 `154e9e3` (that file only) |
| VB-2 | `make test` | exit 0; last line `^165 passed in [0-9.]+s$`; no other count | **as expected.** `165 passed in 0.69s`, exit 0 |
| VB-3 | `make check-gen` | exit 0 | **as expected.** Exit 0 |
| VB-4 | `shasum -a 256` of the three files; `git diff --stat` of the two views against `6783f6a`, and of all three files against `aaa21e95` and `64b5e7d` | the three §3 hashes; all diffs empty | **FAILED: not executed as preregistered** (`vb4-hashes.log`) |

## VB-4 failure

- **What happened.** The commands passed the three paths through an unquoted shell variable (`$F`). zsh does not
  split it into words.
  - `shasum` received one non-existent path and printed `No such file or directory`, so **no hash was produced**.
  - Each `git diff --stat` received the same single non-existent pathspec. Their empty output therefore **compares
    nothing and is not evidence** that the files are unchanged.
- **Classification.** A failed VB-4. It is the author's execution error, not a property of the candidate. The stop
  rule (preregistration §4) applies: no retry, no repair, no second comparison inside this budget.
- **What the record therefore does not establish.** That the encoding (`isa_encoding.json`) and the generated SV/C
  views are byte-identical to `aaa21e95`, `64b5e7d` and main, after the budget.
- **Context, stated as context and not as a substitute.**
  - The pre-budget review compared these files at `bc5ee26`: hashes as preregistered, all diffs empty
    (`../review-record.md`, A1 item 1).
  - The only commits after `bc5ee26` changed `docs/` and, in MIG-3, `generated/draft/aix_isa_metadata.json` only.
  - VB-3 (exit 0) shows that the views equal what the generator produces from the unchanged tables. It is not a
    byte comparison with main.
  - None of this replaces VB-4.
- **Remedy (owner's decision).** A new authorization that names its own budget, for example one VB-4 execution with
  the paths written literally. Or acceptance with VB-4 recorded as failed.

## Scope of this evidence

- **What it shows.** On the migrated candidate, the export regenerates with no other change, the 165 package tests
  pass, and the generated views equal the generator's output.
- **What it does not show.**
  - Clause correspondence. That rests on the migration and the internal non-author review (same model family; not
    human sign-off; not an independent toolchain).
  - Any implementation behaviour or RTL conformance.
  - The VB-4 comparison.
