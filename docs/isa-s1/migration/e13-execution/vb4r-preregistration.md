# VB-4-R: corrective VB-4 execution (preregistration)

**Status. Preregistered; not executed.** Owner decision this round: accept VB-1 to VB-3 within scope; VB-4 is **not
waived**; exactly one corrective execution VB-4-R is authorized, with literal file paths. **The original VB-4 failure
is preserved** (`validation/README.md`, `validation/vb4-hashes.log`). Nothing is edited, regenerated, retried or
re-executed: VB-1 to VB-3 are not repeated.

## 1. What is compared

| Item | Value |
|---|---|
| Candidate | `154e9e37cb2150a087c09d99f285505fc68c88ca` (MIG-3), the commit on which VB-2 and VB-3 ran (their logs name it) |
| Run state | `isa-s1/implementation` at the commit that adds this record, worktree clean. Only `docs/` changed after the candidate (checked by the script) |
| Corrective S1-c baseline | `aaa21e95c8119733f217e9ca1db709bcc0a041a3` (accepted, CSA-1) |
| Original S1-c draft | `64b5e7dc3d90422b34edbf47ed4cb977540f7be4` |
| Prior normative revision | main `6783f6a0d09ab365fc7d2baecf6a231d2621e703` (v0.1.0-E9) |

| Required unchanged file (literal path) | Expected git blob | Expected SHA-256 | Compared with |
|---|---|---|---|
| `python/aix_isa/data/isa_encoding.json` | `aab12627119ce745aa66f7ab26a3ad73fcae8af9` | `1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3` | `aaa21e95`, `64b5e7d`; **absent at `6783f6a`** (S1-b added it): its absence there is checked, and no comparison with main is claimed |
| `generated/aix_isa_pkg.sv` | `1866249896cbef749972566eda28a3cfd52819da` | `31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0` | `aaa21e95`, `64b5e7d`, `6783f6a` |
| `generated/aix_isa.h` | `a72301c180eef9b37f5577a112f03c8012d11637` | `d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc` | `aaa21e95`, `64b5e7d`, `6783f6a` |

The blob identities were read with `git rev-parse <commit>:<path>` to write this record. That read is not the
comparison.

## 2. Command (exact)

```
ls -d /private/tmp/claude-501/s/849513448308/scratchpad/ >> <log>   # MRV-R1: the temporary-directory parent exists
bash docs/isa-s1/migration/e13-execution/vb4r.sh >> <log> 2>&1; echo "exit $?" >> <log>   # MRV-R2
```

The script (`vb4r.sh`, committed with this record) runs **35 checks**:
- **Preliminary (3):** the candidate commit exists; no path outside `docs/` changed between the candidate and HEAD;
  the worktree is clean.
- **Per file (5 × 3):**
  - the file exists;
  - it has a byte count above 0;
  - its `shasum -a 256` is 64 hex digits and equals the expected value;
  - `git hash-object` of the working file equals the expected blob;
  - the candidate's blob equals the expected blob.
- **Per reference (2 × 8):**
  - the reference blob exists and equals the expected blob;
  - `git show <ref>:<path>` exits 0 and yields more than 0 bytes, and `cmp -s` finds it byte-identical to the
    working file.
- **Absence (1):** `isa_encoding.json` is absent at `6783f6a`.

A last check confirms that all 35 ran. A non-existent path, an empty hash, an empty or failed reference read, or a
skipped check cannot pass.

## 3. Success condition and stop rule

- **Pass.** The script exits 0, its last line is `VB-4-R: PASS`, and every check line reads `PASS`: 35 checks plus
  the count check.
- **Otherwise VB-4-R fails, and work stops.**
  - No retry and no repair.
  - No E13 integration to main.
  - Any one `FAIL` line, a non-zero exit or a missing line is a failure.
- **If it passes, and only if no unreviewed divergence exists,** E13 integration to main is authorized by the owner.
  - "No unreviewed divergence" means that nothing outside `docs/` changed after the candidate. The script checks this.
  - The docs commits after the candidate are records: this one, the validation record and the review records.

## 4. Pre-execution check

`bash -n` (syntax only; nothing executed) passes. A non-author read-only review of this record and the script is
recorded in `review-record.md` §VB-4-R before the run.
