# Owner acceptance of the E10 to E13 application; option 2; authorizations preserved

**Status. Owner decisions recorded as given; nothing merged.** Branch `isa-s1/implementation` from `a5ba351c`. Main
stays at `6783f6a` (v0.1.0-E9). No S1-d, no S1-e, no new codec, no encoding change, no remote CI.

## 1. E10 to E13: accepted wording and numbering

| # | Decision |
|---|---|
| AC-1 | **E10 (`6371210`), E11 (`fd9dd86`), E12 (`ec0aca6`) and E13 (`d82792a`) are accepted as submitted**, in wording and in numbering (`application-record.md` §1) |
| AC-2 | **The validation result is kept unchanged in the historical record:** `make test` 141 passed, 1 failed; `make check-gen` passed (`validation/make-test.log`, `validation/make-check-gen.log`, both unchanged) |
| AC-3 | **The candidate v0.1.0-E13 is not a clean validated release, and must not yet be merged to main.** It stays on `isa-s1/implementation` |

## 2. The `VFILL` failure: a specification/metadata revision mismatch (option 2)

| # | Decision |
|---|---|
| AC-4 | **Option 2 of `application-record.md` §5 is selected.** The metadata is migrated from E9 to E13 separately, and only after S1-c acceptance. The plan, with its validation budget, is submitted first: `../migration/E9-to-E13-metadata-migration-plan.md` |
| AC-5 | The failure of `test_vfill_is_marked_encoded_undocumented_in_both_places` is classified as a **revision mismatch**. The specification is at E13, and the draft metadata declares and describes E9 |
| AC-6 | **Not done:** the current-spec consistency check is not weakened, skipped or marked expected-to-fail; the specification is not edited to satisfy the test; and no record claims that the E9 metadata describes E13. The test keeps failing on the branch until the migration lands |

## 3. Authorizations preserved

| # | Decision |
|---|---|
| AC-7 | **PA-1, PA-2 (with the P·V extension), PA-3, PA-5 and PZ-1 are in force** for the bounded compiler stream of `pinned-authorization-record.md` §2. That record is preserved unchanged, including its lapse rules (merge to main, or rejection) |
| AC-8 | **PA-4 remains declined. The fused semantics (E10-R1) remain deferred** |
| AC-9 | The architecture's records use an older label ("E11" for the S1-D9 package) and an "application" lapse trigger. The ISA reading is recorded in `reconciliation-docs153-docs155.md` §3, so the grants are not misread as lapsed |

## 4. Separate errata applications

| # | Decision |
|---|---|
| AC-10 | **E-S1D9 and E-RR stay separate erratum applications.** Each is applied, numbered and validated on its own. Neither is combined with the other, or with the metadata migration, into an unreviewed metadata or encoding release |
| AC-11 | Reconciled against `aix-arch` docs/153 and docs/155: `reconciliation-docs153-docs155.md`. No wording change is needed to either. The E-RR 10.4 narrowing is submitted to the architecture owner for re-confirmation (RCN-1) |

## 5. S1-c review (this round)

- **SRV-1 to SRV-9.** Completed read-only against E9 and the pinned artifacts. **The review does not pass:** SRV-3 and SRV-6
  fail. There are 35 discrepancies: 3 blocking (RVF-2, RVF-3, RVF-4), 8 significant, 20 minor and 4 editorial. SC-4 is
  disagreed, and SC-1 to SC-3 and SC-5 to SC-10 are amended.
- **SRV-10.** Run once each, in an isolated pinned workspace at `64b5e7d`: `make test` 142 passed, `make check-gen`
  passed. This is evidence for the E9 S1-c candidate only.
- **Record.** `../s1c-review/README.md`, with the reviewer's verbatim record and the full logs. It also states the limit
  of the reviewer's independence: it is an agent instance of the same model family, and no human took part.
- **Acceptance.** **S1-c is not accepted.** That decision is the owner's, so the precondition of the metadata migration is
  not met.
