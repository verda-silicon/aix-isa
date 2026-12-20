# E15 candidate (W-F1): informative correction of E5's accuracy statement, preregistration and record

**Status: candidate revision 2** (answers review WRV-1 to WRV-6, §5). Awaiting its delta review; not validated, not merged.
- **Acceptance unit.** W-F1. It is separate from E-S1D9, whose lane is stopped at a local schema blocker
  (`isa-s1/e15-candidate` `a8cef07`), and from NF-1, which is ruled NF-R1 only with no erratum.
- **Branch.** `isa-s1/wf1-e5-correction`, from main `153e077` (v0.1.0-E14).
- **Number.** **E15**: the next free number, since E-S1D9 is not applied. If E-S1D9 is applied later, it takes the
  next free number then.

## 1. Authorization (project owner, 2026-12-20; summarized)

The owner approved options O-1 and O-2 for W-F1, as a separate informative correction to E5 under the next erratum
number. It is not combined with NF-1 or E15's substantive changes. The corrected text must:
- distinguish the pre-conversion `fixed48` sum, the exact dot product, the final rounded binary32 result and E1's
  float32 accumulation;
- verify the analytical bound independently, including the zero-operand case, subnormal rounding, finite-result
  conditions and the overflow and special-value exclusions;
- present the truncation bound on the pre-conversion sum, accounting for conversion rounding on the final result;
- claim no general bound relative to E1;
- retain historical measurements only with their workload, baseline and provenance;
- reword RTL bit-exactness as an implementation claim;
- preserve the original E5 text and explicitly supersede the incorrect statement.

The owner authorized the same four validation classes as E15, once each, under a separate ledger and a non-author
review, with conditional integration if every check passes and no normative numerical behaviour changes.

## 2. Exact change (`apply_e15_wf1.py`, run once on the `153e077` inputs)

| File | Change | After |
|---|---|---|
| `spec/aix-isa-v0.1.md` (base `bccfc180…`) | revision line v0.1.0-E15; **new informative §9 bullet** after the `MMA` bullet; numbering note ("E15 defines v0.1.0-E15. New errata start at E16."); §16 row E15. The **E5 row is byte-identical** (asserted: SHA-256 of the `\| E5 \|` line `607b7aa5…a01e`). The E14 §10.1 to §10.5 span is byte-identical (asserted: `f8949df2…4987`) | blob `be29da4c12c34067784a207254bd565f851f5a91`, SHA-256 `a6819d9140ea7f9ea33adbc9b255f12f5f225bd329cb86ef0339b7c067de27cb` |
| `python/aix_isa/data/isa_semantics.json` (base `8502cdc5…`) | `specification_revision` → v0.1.0-E15 **only**. No fact represents E5's accuracy statement (a fixed-string search found the bound only in the spec) | blob `9b8e582b…`, SHA-256 `312d60a21848e533367a0df932d5d42a60e5c4b0b869cefb8caa3d1964917ac0` |
| `tests/test_s1c_semantics.py` | envelope assertion → v0.1.0-E15 (same strength) | blob `761d723b…`, SHA-256 `e71d1500…3441` |
| `tests/test_s1c_spec_consistency.py` | **new** `test_e15_fixed48_accuracy_is_informative_and_e5_is_kept`: the E5 row hash; the bullet's informative label and supersession; the four quantities; the truncation bound "bounds S̃, not y"; subnormal rounding; overflow; no E1 bound; tcta provenance; the implementation claim; the old bound absent from §9 and present exactly twice in the spec (the E5 record and the E15 quote) | blob `b44cd3f9…`, SHA-256 `b6fb7bcb…55f1` |
| encoding, codec, SV/C views, schema | **unchanged** | — |

**Normative content: none changed.**
- The `fixed48` definition (E5), E1, E6 and §9's conformance tolerance are untouched.
- The bullet says it "states no requirement and changes no result".

**Not changed (recorded):** the comment in `python/aix_isa/model.py` line 106, "the RTL is bit-exact to `fixed48`".
It is a code comment, not specification text, and editing it would widen this change.

**Expected test count: 167** (166 + 1). This is a static count. All positive strings of the new test occur where asserted,
and the negative strings do not occur there (author replica, not evidence).

## 3. Analytical content of the bullet (for the independent verification)

| Claim | Statement |
|---|---|
| WB-1 exact sum | S̃ = S when every non-zero A operand has `ea_max − ea ≤ 15` and every non-zero B operand `eb_max − eb ≤ 18`; S̃ = S = 0 when A* = 0 or B* = 0 |
| WB-2 truncation bound | \|S̃ − S\| ≤ (2^-15 + 2^-18) · A* · B* for 1 ≤ K ≤ 128 with finite operands; on S̃, not y |
| WB-3 near-tightness | an example with K = 128 reaches about 0.875 of WB-2 |
| WB-4 conversion | y finite iff \|S̃\| < 2^128 − 2^103; then \|y − S̃\| ≤ 2^-24 · \|S̃\| for \|S̃\| ≥ 2^-126 and ≤ 2^-150 below |
| WB-5 final result | \|y − S\| ≤ WB-2 + max(2^-24 · \|S̃\|, 2^-150) when y is finite |
| WB-6 exclusions | NaN and infinite operands; the sign of a zero y; the mask and accumulator step; K outside 1 to 128; no bound relative to E1 |
| WB-7 provenance | tcta `701d777`: `rtl/README.md` §3 (E5's "aix-rtl's `README.md` §3"; added in `0d2735f`), with figures against E1's sequential sums that the cited test does not compute; and `tests/test_sim.py` lines 489 to 509, with bounds against the float64 product and comparisons with E1 (max error not larger; identical specials) |

## 4. Validation (preregistered; separate ledger; each run once after the non-author review)

**Commit chain.**
1. `C` is the commit that records the non-author review.
2. WV-1 runs on `C` with a clean tree. Its output is committed as `C+1`, which contains the draft only.
3. WV-2 to WV-4 run on `C+1` with a clean tree.
4. The logs are written outside the repository during the runs and committed at `C+2`.

| # | Command (exact, in `bash`) | Expected | Stop if |
|---|---|---|---|
| WV-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0. Only `generated/draft/aix_isa_metadata.json` changes (old SHA-256 `c803268101de77500d274a412beb330bae04ab0ef8540aa1bc6baee9c6b2be53`). The delta is exactly three lines: the envelope and `semantics.specification_revision` v0.1.0-E14 → v0.1.0-E15, and `sources[isa_semantics.json].sha256` `8502cdc5…` → `312d60a2…`. The new export's own SHA-256 is recorded, not predicted (the source hash `312d60a2…` above is the raw-file SHA-256 of `isa_semantics.json`) | any other change |
| WV-2 | `make test` | exit 0; last line `^167 passed in [0-9.]+s$`; no failed, error, skipped, xfailed, xpassed, warning or deselected count | anything else |
| WV-3 | `make check-gen` | exit 0 | non-zero |
| WV-4 | `bash docs/isa-s1/release-prep/wf1/wv4.sh <C, literal>` | 39 PASS lines, `WV-4: PASS`, exit 0. It pins the four inputs at `C` and at HEAD, and checks the encoding and views byte-identical to `153e077` and `aaa21e95` | any FAIL |

**Stop rule:**
- The first deviation stops the W-F1 unit.
- There is no retry and no repair within the budget.
- The evidence is kept.

**Integration condition:** all four met; no normative text changed (the review confirms); main has not diverged from
`153e077`. Then a `--no-ff` merge with `[skip ci]`.

**Date:** `DATE = "2026-12-20"`. A later UTC date at application changes the spec blob and needs a delta review
first.

## 5. Review of revision 1 (`25d8119`; non-author; gate no) and revision 2

Revision 1 review, Part A (independent mathematics, exact arithmetic):
- WB-1, WB-2, WB-4 and WB-5 were proved and stress-tested on about 108,000 cases with 0 failures. The tests
  included zero and subnormal operands, subnormal S̃ (the maximum error was exactly 2^-150), the overflow threshold
  and every truncation boundary.
- WB-3: 0.87505.
- The factor 1.98 is correct. A factor of 8 or more holds for no-truncation cases; examples reach 8.06 and 16.0.
- The exclusions are essentially complete.

| # | Severity | Finding | Revision 2 |
|---|---|---|---|
| WRV-1 | blocking | "E5's pointer … has no traceable content and is withdrawn" is false. E5's "aix-rtl's `README.md` §3" is tcta `701d777` `rtl/README.md` §3, which lists the measured errors against E1's sums. The search had looked in the wrong repository | **corrected**: the figures are kept with their tcta commit and path, their stated E1 baseline, and the fact that the cited test does not compute them. The withdrawal is removed, and the test asserts it is absent |
| WRV-2 | significant | "compares … with the exact float64 product, not with E1" is inaccurate: the test also compares with E1 (max error not larger; identical specials) | **corrected**: both baselines are stated, and the "not with E1" assertion is replaced |
| WRV-3 | minor | "exact" float64 product; the shared `rng`; the `+ 1e-30` term | **corrected**: "the float64 product of the BF16 operands"; the shared generator is stated; `+ 10^-30` is added |
| WRV-4 | minor | "by about 8" had no recorded construction, and larger factors exist | **corrected**: "a factor of 8 or more", with the construction (A = 128 × 1.0, B = 64 × 255/128 then 64 × 255 · 2^-18; the earlier W-F1 review's NT-1, 8.03) |
| WRV-5 | minor | A* and B* must range over the operands from which E5 takes `ea_max`/`eb_max` | **corrected** |
| WRV-6 | editorial | "its maximum"; `acc_mode`; the record's sentence on the WV-1 hash | **corrected** |

`wv4.sh`: the spec and consistency-test pins are updated (`be29da4c…`, `b44cd3f9…`). The semantics and envelope-test
pins are unchanged. A static replica of the new test's assertions found 0 mismatches.

## 6. Revision 2 delta review (non-author, static; on `723af9f`): gate yes

| # | Finding | Disposition |
|---|---|---|
| WRV-R2-1 to WRV-R2-6 | WRV-1 to WRV-6 are resolved accurately. The README §3 figures match tcta `0d2735f`/`701d777`. Both test baselines are stated correctly. The WRV-4 construction was confirmed in exact arithmetic: no truncation, \|y − E1\| = 8.03 × E5's old bound. The A*/B* wording keeps WB-2 valid | closed |
| WRV-R2-7 | editorial: (a) in the test sentence \|S\| is the test's float64 product, which "against the float64 product" makes clear; (b) the 8.03 figure belongs to this construction, while the reviewer's earlier 8.06 was a different one | accepted; not changed (it would alter the spec blob) |

Static checks:
- `25d8119..723af9f` changes only the §9 bullet, the E15 row and the consistency test.
- The E5 row (`607b7aa5…`) and the E14 span (`f8949df2…`) are unchanged, and no normative text changed.
- A replica of the test passes against the spec.
- The `wv4.sh` pins equal the `723af9f` blobs.
- The apply script reproduces all four files.
- The record's pins, the WV-1 delta and the count of 167 are accurate.
- DATE matches the UTC date.

**Gate: yes.** This commit is the reviewed candidate `C` for WV-1 to WV-4.
