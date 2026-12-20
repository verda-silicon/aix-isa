# Release record (prepared): E-RR, reset and recovery erratum

**Status. Prepared for a later, separate application; not applied, not numbered, not authorized.** Nothing in the
E9-to-E13 metadata migration applies it, and no file under `spec/`, `python/`, `tests/` or `generated/` is changed
for it. Prefix `RLE-` (release preparation), checked against every branch of the eight repositories.

> **Later.** After the E13 integration (main `01f24a3`), E-RR was prepared as candidate erratum **E14** on branch
> `isa-s1/e-rr-candidate` (record `docs/isa-s1/release-prep/E-RR-candidate.md` on that branch). It is based on
> `aix-arch` `44a9dd77` docs/161 RRH-1 to RRH-4, plus the owner's G-1b strengthening of 10.2 items 2 and 4 (no fetch,
> dispatch, front-end execution, issue, publication, consumption, retirement or `FINISH`; no counter change ends the
> stop; draining kept separate; how the stop is held is unspecified).
> - **Review:** independent non-author review, revisions 1, 2 and 2a.
> - **Gates:** H-4 architecture confirmation and a separate validation authorization. Not validated, not merged.

## 1. Wording and inputs

| Item | Pin |
|---|---|
| Wording | `../application/reset-erratum-reconciled.md` at `a5ba351c` (§3: new §10.1 to §10.5; decisions RR-D1 to RR-D6). It supersedes `../closure/reset-recovery-erratum-proposal.md` (`145a809`) where they differ |
| Architecture reset decisions | `aix-arch` `7aa94583` `docs/153` (RSH-1 to RSH-5, RSH-S1 to RSH-S4); `e2d27278` `docs/150` |
| Narrowing of 10.4 confirmed | `aix-arch` `ce05a3e0` `docs/157` ERN-6; **latest:** `9e49b72f` (`arch/contract-coordination-r4`) `docs/159` XST-16, which reconfirms ISA RCN-1: the recovery boundary covers core-local architectural state only; DRAM write landing after it stays with 10.5 and RSH-S1 |
| Latest obligation matrix | `9e49b72f` `docs/160`: XOM-7 closed for architecture; **XOM-14 "proposed (reconciled wording); separate application"**; XOM-30 (harness frozen), XOM-41 (FL-1 planned), XOM-31 (write quiescence, system integration) and XOM-33 (descriptor and register reinitialization, host) open |
| RTL reading (no conformance claimed) | `aix-rtl` `70c28620` `reset-fl1-plan.md` §6 (V-6 revised to core-local criteria, matching XST-16); FL-1 not implemented; RR-D4 multi-fault coverage gap recorded by the RTL owner (XST-17) |

**No wording change is needed from the latest handoff.** `docs/159` adds no reset requirement; it reconfirms the
reconciled 10.4 and keeps the system obligations (RSH-S1 to RSH-S4, OB-8) separate (XST-17).

## 2. Application plan (for a later authorization)

| # | Step |
|---|---|
| RLE-1 | **Number.** The next free number at application: E14 if applied before E-S1D9, E15 after it (`docs/157` ERN-2). The record keeps the label E-RR until then |
| RLE-2 | **Base.** The validated E13 state (the migrated candidate of this round, once accepted). No clause E-RR touches (§8.3, §8.6.5, §8.6.6, §10) is changed by E10 to E13 |
| RLE-3 | **Specification edits.** The §10.1 to §10.5 text of the reconciled record; a "Specification revision: v0.1.0-E1n" line; the §16 errata row. No instruction, opcode, field, token edge, fault code or encoding change |
| RLE-4 | **Metadata in the same change.** `specification_revision` must follow the specification, because `test_specification_revision_matches_the_specification` binds them; an erratum applied without the metadata bump fails that test by design. Whether `fault_classes` (whose `class` values are `termination`, `execution`, `decode`, `simulator-only`) needs any change for RR-D2 ("latched status and stop for every hardware fault, `TOKEN_TIMEOUT` included") is **to be determined against the applied text, not assumed**. No reset state is represented per instruction today (GR-8) |
| RLE-5 | **Order with E-S1D9.** E-RR 10.3 (c) ("after reset no tile is `P-ready`") and E-S1D9 rule 7 meet: E-S1D9 rule 7 defers the cross-program case to a reset erratum. Either order is consistent; the second applied cites the first |
| RLE-6 | **Validation.** Its own preregistration, non-author review and four-execution budget (export, `make test`, `make check-gen`, hash/diff of the encoding and generated views), as for the E13 migration |

## 3. Not changed by this record

- **Ownership stays separate:** RTL FL-1 and the reset harness; system write quiescence (RSH-S1); host
  reinitialization (RSH-S3); target-profile qualification.
- **No RTL conformance is claimed:** the RTL's SR-4 to SR-6 reading is a static prediction, not evidence.
- **Not applied, not merged:** nothing here is merged to main.
