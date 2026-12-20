# Release record (prepared): E-S1D9, the tile-state package

**Status. Prepared for a later, separate application; not applied, not numbered, not authorized.** Nothing in the
E9-to-E13 metadata migration applies it, and no file under `spec/`, `python/`, `tests/` or `generated/` is changed
for it.

## 1. Wording and inputs

| Item | Pin |
|---|---|
| Wording | `../application/S1D9-final-wording.md` at `a5ba351c` (final text §1; consistency with E10 to E13 §2; semantic impact §3; §16 row §4). Supersedes `../fa-clarification/proposed-E11-s1d9.md` where they differ |
| Reconciliation | `../application/reconciliation-docs153-docs155.md` §1 (`239fe02`): no wording change; label notes for XOM-10, XOM-12, XOM-38 |
| Architecture numbering | `aix-arch` `ce05a3e0` `docs/157` ERN-2 (separate application, next free number), ERN-3 (old labels: "E11" in `docs/151`, `docs/155`, `docs/156` means this package) |
| **Latest coordination** | `aix-arch` `9e49b72f` `docs/159`: XST-9 (kept separate from the E13 migration and E-RR), XST-14 (lapse rules preserved: PA-1 to PA-3 at E-S1D9 merge or rejection); `docs/160` XOM-48 "proposed (final wording); separate application" |
| **Latest numerical handoff** | `docs/159` XST-18 and `docs/157` §7 (V1C-1 to V1C-7): the target-owned profile V1TI-1 still needs the exact unfused `VROWSUM` association, its padding rule, the PGR-6 premises and the unfused `VEXP2` input statement. **These are profile obligations of the target owner, not ISA text.** E-S1D9 states the `VROWSUM` destination and valid region only; it states no association, padding contribution or rounding, and must not be read as answering V1C-2 to V1C-5 |

## 2. Application plan (for a later authorization)

| # | Step |
|---|---|
| RLE-7 | **Number.** Next free at application (E14 or E15, with E-RR, `docs/157` ERN-2) |
| RLE-8 | **Base.** The validated E13 state. `S1D9-final-wording.md` §2 already reconciles it with E10 (value rules stay E10's; fused values deferred, F-3), E11 (A-K1 exception), E12 (`VFILL` clears `P-ready` itself) and E13 (ordering classification distinct from rule 2's attribute effect) |
| RLE-9 | **Specification edits.** §2.1, §5.4, §6.3 and new §6.6 as in the final text; revision line; §16 row |
| RLE-10 | **Metadata in the same change, through the S1-c route only.** This is a substantive metadata change, unlike E-RR: `p_ready` facts that cite TS-1 and valid-region facts that cite TS-2 become established where the package states them (`clear` on ACC destinations, `set` on in-place `VCVT`, unchanged on sources); OD-3 closes for the row-operation destinations. The E11 N = 0 exception depends on runtime N and stays a `described` fact, never a predicate (SC-10). Partial tiles, masks, `wide`, `row0`/`col0` (G-4), `LOAD.IDX` effects, row-tile roles and T_K ≠ T_N stay open. The exact fact list is derived against the accepted E13 data at that time, not now |
| RLE-11 | **Schema.** Expected to stay 0.2.0: the values needed (`clear`, `set`, `replace`, `preserve`) are in the closed vocabularies. Any vocabulary change would need its own review and version |
| RLE-12 | **Validation.** Its own preregistration, non-author review and four-execution budget |

## 3. Consequences that follow only at merge to main (not authorized here)

- PA-1, PA-2 (with the P·V extension) and PA-3 lapse when E-S1D9 is applied **and merged to main**, or rejected
  (`../application/pinned-authorization-record.md` §3). The compiler then re-pins to the merged text (DR-5). See
  `compiler-pin-consequences.md`.
- Application on `isa-s1/implementation` without merge does not lapse them.
