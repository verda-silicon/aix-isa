# E-S1D9 after E14: release proposal and status of the remaining provisional authorizations

Status: **proposal**. E-S1D9 is not applied, and nothing was executed.

## 1. Basis

- **Wording:** `../application/S1D9-final-wording.md`, final text, at `a5ba351c`.
- **Release plan:** `../release-prep/E-S1D9-release-record.md`, RLE-7 to RLE-12.
- **Base for application:** main `153e077` (v0.1.0-E14).
- **Number:** **E15**, the next free number.

## 2. Re-check against the applied E14 (H-3)

| E-S1D9 clause | E14 | Relation |
|---|---|---|
| §6.3 rule 4: after a fault, `P-ready` of every tile is not specified | §10.3 (c): after reset no tile is `P-ready`, and every valid region is empty | **consistent**, because the two cover different intervals: fault to reset, and after reset. Proposed consequential edit **ES-1**: "After the fault and until reset, the `P-ready` attribute of every tile is not specified …; after reset, §10.3 (c)." |
| rule 7: "Whether `P-ready` persists across programs is not specified …, except as a reset erratum may state" | E14 is that reset erratum: §10.3 (c) | **ES-2**: "…, except that after reset no tile is `P-ready` (§10.3 (c), E14)." |
| §1.4 valid-region closure | §10.3 (c), valid regions empty after reset | consistent; no edit |
| rule 5 (faulted partial writes; nothing rolled back) | §10.3 (e) and §10.4 | consistent; no edit |
| §16 row: "not specified after a fault" | | **ES-3**: "not specified after a fault until reset (§10.3 (c))" |

- ES-1 to ES-3 make no semantic change to either erratum: they cite E14 where E-S1D9 deferred to "a reset erratum".
- They do not touch E14's H-4 span. §10 is unchanged.
- They are inside E-S1D9's own text, so they go through E-S1D9's non-author review.

## 3. Proposed release (E15)

1. A candidate branch from main `153e077`:
   - spec edits §2.1, §5.4, §6.3 and §6.6 as in the final text, plus ES-1 to ES-3;
   - the revision line v0.1.0-E15;
   - the §16 row.
2. **Metadata in the same change, through the S1-c route only** (RLE-10). The exact fact list is derived against
   the E14 data:
   - the `p_ready` facts citing TS-1;
   - the valid-region facts citing TS-2;
   - OD-3 closed for the row-operation destinations;
   - E11's N = 0 exception stays a `described` fact.
   
   Schema 0.2.0 is expected (RLE-11). This is a **substantive** metadata change. It needs its own non-author review
   and must not broaden any accepted semantics beyond the package text.
3. Its own preregistration and four-execution bounded validation (RLE-12), then a separate merge decision.

## 4. Remaining provisional authorizations (unchanged by E14)

| Grant | Lapse or gate | Status at main `153e077` |
|---|---|---|
| PA-1 (per-row vectors at column 0) | E-S1D9 §6.6 and §2.1 applied and merged, or rejected | in force, provisional |
| PA-2 incl. (c) (full-tile closure, P·V `MMA`) | E-S1D9 §2.1 applied and merged, or rejected | in force, provisional |
| PA-3 (equal-shape `MMA.T` index meaning) | E-S1D9 §5.4 applied and merged, or rejected | in force, provisional |
| PZ-1 (zero `row0`/`col0`, bounded stream) | G-4 | in force, provisional, bounded |
| PA-4 (fused `VEXP2`, `VEXP2.SUM`) | — | still declined (E10-R1 deferred) |
| PA-5 | E10 §5.3 | superseded (unchanged) |

- E14 discharges none of these.
- PA-1 to PA-3 lapse only at E15's merge to main, or at the rejection of E-S1D9. The compiler then re-pins (DR-5).

**Owner decision needed:** authorization to prepare the E15 candidate, with ES-1 to ES-3, and its metadata fact
derivation.
