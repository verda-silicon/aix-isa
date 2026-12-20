# Semantic errata closure and bounded compiler handoff

> **Later (errata application):** E10, K-3 (as E11), VFILL (as E12) and the tile-write ordering clarification (as E13)
> are applied on the candidate; see `../application/application-record.md`. Labels E-K3, E-VF and E-TW below are pre-application.

**Status. Documentation only. Nothing applied to the specification; main stays at `6783f6a` (v0.1.0-E9).** Branch
`isa-s1/implementation`, from `43ec4e0`. No test re-run, build, generated-file, metadata, schema, codec or decoder
change; no remote CI. S1-d and S1-e not started. Sibling repositories read only.

## Records (each separately reviewable)

| Record | Kind | State |
|---|---|---|
| `E10-final-wording.md` | final errata wording + semantic-impact record (M-8 retained) | **final wording**, for application review |
| `../k3-mma-n0-clarification.md` (revision 2, §9) | final K-3 clarification | **final wording**, for application review |
| `tile-write-ordering-clarification.md` (E-TW) | new clarification direction: cross-queue tile WAW (B-1); write classification, metadata-only `LOAD` | **proposed wording** |
| `vfill-final-wording.md` (E-VF) | final bounded `VFILL` domain (AT-7) | **final wording**, for application review |
| `p1-provisional-authorization.md` | provisional compiler authorization PA-1, PA-2 (with the PV `MMA` extension), PA-3, PA-5 | **granted, provisional**; PA-4 declined; G-4 not authorized |
| `checker-handoff-b1-c10.md` | B-1 and C-10 dispositions to the RTL owner; K-3 applicability response | handoff |
| `reset-recovery-erratum-proposal.md` (E-RR) | instruction-visible reset and recovery | **proposed wording**; architecture decision record not yet available |
| `s1c-dispositions-and-review-plan.md` | SC-1 to SC-10 dispositions; non-author review plan | proposed; S1-c review separate |

**E11** stays a proposal (`../fa-clarification/proposed-E11-s1d9.md`, revision 2 with A-K1). The provisional
authorization covers the parts of it the bounded stream needs.

## Inputs reviewed (read only)

| Repository | Revision | Documents |
|---|---|---|
| `aix-arch` | `3aa8d1ba` | `docs/148` r1.1 final acceptance record |
| `aix-arch` | `85967a86` | `docs/149` M2-B P1 architecture decisions (CPD-0 to CPD-6, PLG gates) |
| `aix-arch` | `e2d27278` | `docs/150` reset and recovery assessment (RRP-1 to RRP-10). No later decision record exists (`git ls-remote`) |
| `aix-compiler` | `d9b033d` | `docs/m2b-p1-entry-addendum.md` (RCN-, PBC-, GT-, PA-5, OD-C9/C10) |
| `aix-rtl` | `36d43e4` | `k3-clarification-applicability.md`; `closure-continuation-results.md`; `closure-results.md`; `c10-analysis.md`; `reset-recovery.md`; the conformance assessment's B-1 row |

## Application order (not decided)

Numbers are assigned at application in application order. Each record states its dependencies: E10's only E11
reference is dropped if E11 is not applied; the K-3 / E11 `P-ready` exception is order-independent; E-VF states its
own `P-ready` clearing; E-TW and E-RR depend on none of the others.

## Decisions still open

| # | Decision | Record |
|---|---|---|
| 1 | Apply E10, E-K3, E-VF (final wording) to the specification | each record |
| 2 | E10-R1: keep or defer the fused-form text | `E10-final-wording.md` §0 |
| 3 | E-TW wording | `tile-write-ordering-clarification.md` |
| 4 | PZ-1: confirm zero `row0`/`col0` add no offset for the bounded stream, or leave it inherited | `p1-provisional-authorization.md` §4 |
| 5 | E-RR wording, after the architecture decision record (RRQ-1 to RRQ-3) | `reset-recovery-erratum-proposal.md` |
| 6 | E11 final wording (A-K1 included) | `../fa-clarification/proposed-E11-s1d9.md` |
| 7 | S1-c acceptance, after the non-author review | `s1c-dispositions-and-review-plan.md` |
