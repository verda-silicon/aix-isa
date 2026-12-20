# E15 candidate (W-F1): informative correction of E5's accuracy statement, preregistration and record

**Status: candidate.** Not reviewed yet, not validated, not merged.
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
| `spec/aix-isa-v0.1.md` (base `bccfc180…`) | revision line v0.1.0-E15; **new informative §9 bullet** after the `MMA` bullet; numbering note ("E15 defines v0.1.0-E15. New errata start at E16."); §16 row E15. The **E5 row is byte-identical** (asserted: SHA-256 of the `\| E5 \|` line `607b7aa5…a01e`). The E14 §10.1 to §10.5 span is byte-identical (asserted: `f8949df2…4987`) | blob `51313852acfa79cd174fe1100801475884463f3c`, SHA-256 `0ef9990ffb2023e4a81bca404ab08bfca93a9ee1fd12bb862f261cfc87259991` |
| `python/aix_isa/data/isa_semantics.json` (base `8502cdc5…`) | `specification_revision` → v0.1.0-E15 **only**. No fact represents E5's accuracy statement (a fixed-string search found the bound only in the spec) | blob `9b8e582b…`, SHA-256 `312d60a21848e533367a0df932d5d42a60e5c4b0b869cefb8caa3d1964917ac0` |
| `tests/test_s1c_semantics.py` | envelope assertion → v0.1.0-E15 (same strength) | blob `761d723b…`, SHA-256 `e71d1500…3441` |
| `tests/test_s1c_spec_consistency.py` | **new** `test_e15_fixed48_accuracy_is_informative_and_e5_is_kept`: the E5 row hash; the bullet's informative label and supersession; the four quantities; the truncation bound "bounds S̃, not y"; subnormal rounding; overflow; no E1 bound; tcta provenance; the implementation claim; the old bound absent from §9 and present exactly twice in the spec (the E5 record and the E15 quote) | blob `3ffa6e28…`, SHA-256 `2c015daf…5e94` |
| encoding, codec, SV/C views, schema | **unchanged** | — |

**Normative content: none changed.**
- The `fixed48` definition (E5), E1, E6 and §9's conformance tolerance are untouched.
- The bullet says it "states no requirement and changes no result".

**Not changed (recorded):** the comment in `python/aix_isa/model.py` line 106, "the RTL is bit-exact to `fixed48`".
It is a code comment, not specification text, and editing it would widen this change.

**Expected test count: 167** (166 + 1). This is a static count. All 11 positive strings of the new test occur in §9,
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
| WB-7 provenance | tcta `701d777` `tests/test_sim.py` lines 489 to 503, `default_rng(0)`: Gaussian 64 × 128 by 128 × 128 within 0.5 ulp of the exact float64 product; softmax-like A within 2^-23 · 128 · A* · B* + 2^-24 · \|S\|. The aix-rtl `README.md` §3 pointer is untraceable: aix-rtl's README history (from 2026-12-06) never lists `fixed48` errors. It is withdrawn |

## 4. Validation (preregistered; separate ledger; each run once after the non-author review)

**Commit chain.**
1. `C` is the commit that records the non-author review.
2. WV-1 runs on `C` with a clean tree. Its output is committed as `C+1`, which contains the draft only.
3. WV-2 to WV-4 run on `C+1` with a clean tree.
4. The logs are written outside the repository during the runs and committed at `C+2`.

| # | Command (exact, in `bash`) | Expected | Stop if |
|---|---|---|---|
| WV-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0. Only `generated/draft/aix_isa_metadata.json` changes (old SHA-256 `c803268101de77500d274a412beb330bae04ab0ef8540aa1bc6baee9c6b2be53`). The delta is exactly three lines: the envelope and `semantics.specification_revision` v0.1.0-E14 → v0.1.0-E15, and `sources[isa_semantics.json].sha256` `8502cdc5…` → `312d60a2…`. The new hash is recorded, not predicted | any other change |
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
