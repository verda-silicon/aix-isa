# ISA-S1 staged implementation — submission for S1-c schema and migration acceptance review

Branch `isa-s1/implementation` (not merged to main). Main carries E9 (`6783f6a`, specification revision
v0.1.0-E9). Stop point: **S1-d and S1-e are not started; nothing here is merged without approval.**

| Deliverable | Where |
|---|---|
| Plan of record, deviations and failed attempts | `plan-of-record.md` (committed first, `ca58941`) |
| S1-a: accepted E9 specification revision and decision record | main `6783f6a`; `docs/review/E9-decision-record.md` |
| S1-b: declarative migration; original-table equality and binary-compatibility evidence | `python/aix_isa/data/isa_encoding.json`, `source.py`; `tests/baseline/`; `s1c-metadata-and-schema.md` §2 |
| S1-c: draft schema, semantic metadata, clause correspondence, spec-table consistency, unresolved records | `isa_semantics.json`, `metadata.schema.json`, `semantics.py`, `generated/draft/aix_isa_metadata.json`; `s1c-metadata-and-schema.md` §3–§7 |
| VFILL clarification proposal | `vfill-clarification-proposal.md` (§5: status after the compiler's peeling choice) |
| FlashAttention numerical interface: guarantees, unresolved semantics, NC-1..NC-10, new contradiction M-8 (accepted, documentation only) | `fa-numerical-interface-assessment.md` |
| FlashAttention clarification release: proposed E10 (M-8, SFU) and E11 (S1-D9), NC decision record, owner requests | `fa-clarification/README.md` |
| Final wording review submission (revision 2): E10, E11 revised; E12 (K-3, `MMA` with N = 0); option mapping; architecture r0 review; VFILL revision 3 | `fa-clarification/README.md` |
| S1-c independent schema and migration review package | `s1c-review-package.md` |
| **Priority: K-3 disposition record (`MMA` with N = 0); owner decisions in §7** | `k3-mma-n0-disposition.md` |
| **K-3 proposed normative clarification (standalone; for wording review)** | `k3-mma-n0-clarification.md` |
| **K-3 handoff to the RTL owner (repair gate released)** | `k3-rtl-handoff.md` |
| **S1-c corrective route: owner decision (no waivers; agent reviewer accepted as internal non-author); corrective branch `isa-s1/s1c-corrective-e9`; migration answers MQ-1..MQ-5** | `s1c-review/owner-decision-and-corrective-route.md` |
| **Corrective S1-c accepted** (`aaa21e95`; schema 0.2.0; 162-test validation in scope); S1-b follow-up SBF-1/SBF-2; SRQ-1 (`SETSCALE`/`SETMASK` immediate) | `s1c-review/corrective-acceptance-record.md`, `s1b-followup/README.md`, `application/srq-1-set-immediate.md` |
| **Owner acceptance of E10–E13 (not a clean validated release; not merged); option 2; authorizations in force; E-S1D9/E-RR reconciled with docs/153, docs/155** | `application/acceptance-record.md`, `application/reconciliation-docs153-docs155.md` |
| **S1-c non-author review SRV-1..9 (does not pass: SRV-3, SRV-6; 3 blocking findings) and SRV-10 reproduction (142 passed, check-gen passed; E9 candidate only); S1-c not accepted** | `s1c-review/README.md` |
| **E9-to-E13 metadata migration plan and validation budget** (revision 2; executed this round) | `migration/E9-to-E13-metadata-migration-plan.md` |
| **E9-to-E13 migration execution: INT-1, MIG-1..3, preregistration, review, VB-1..VB-4** | `migration/e13-execution/README.md` |
| **Release preparation (not applied): E-RR, E-S1D9; compiler pin consequences of an E13 merge** | `release-prep/` |
| **E13 integrated to main `01f24a3`** (v0.1.0-E13; encoding version 1 unchanged); VB-4-R; integration record; compiler handoff after E13; findings register | `migration/e13-execution/integration-record.md`, `migration/e13-execution/vb4r-preregistration.md`, `release-prep/compiler-handoff-after-e13.md`, `migration/e13-execution/findings-register.md` |
| **E-RR candidate E14** (branch `isa-s1/e-rr-candidate`; reviewed; awaiting H-4 and a validation authorization) | `release-prep/E-RR-candidate.md` on that branch |
| **Errata application (E10 SFU, E11 K-3, E12 VFILL, E13 tile-write ordering; candidate v0.1.0-E13, not merged); S1-D9 final wording; reconciled reset erratum; pinned compiler authorization (PZ-1); B-1/C10-Q1 acceptance; S1-c review authorization; validation record** | `application/application-record.md` |
| **Semantic errata closure: E10, K-3 and VFILL final wording; tile-write ordering (B-1) and reset proposals; provisional compiler authorization PA-1/2/3/5; checker handoff; S1-c dispositions** | `closure/README.md` |
| **M2-B P1: ISA dispositions of the E10/E11 dependencies; proposed provisional authorization PA-1 to PA-3; architecture r1.1 record** | `fa-clarification/p1-isa-dependency-dispositions.md` |
| **Reset and recovery: instruction-visible questions for the architecture owner (RC-1 to RC-8)** | `reset-recovery-coordination.md` |
| S1-d, S1-e plans; X-1 to X-9 conformance plan | `s1d-s1e-and-conformance-plans.md` |
| Compiler, RTL, simulator and checker-owner handoffs | `owner-handoffs.md` |
| Execution ledger | below |

## Execution ledger

All runs local, existing tools only (Python 3.11.4, pytest 9.2.0, `git`). No installs, no remote CI
(every commit `[skip ci]`), nothing executed in another repository.

| Step | Runs | Result |
|---|---|---|
| E9 branch: `make test`, `make check-gen` | 2 test runs, 1 check | 14 passed; generated current |
| E9 merged main: `make test` | 1 | 14 passed |
| Baseline production (`tests/s1b_corpus.py --write`) | 3 writes at `2e8b8df`, unchanged code (plan D-1 to D-3) | last write committed `32b0234` |
| Pre-migration suite | 4 runs (seeds 0, 1, 3, 7 and default) | first failed (D-1, D-2), then 71 passed |
| Post-migration suite | 4 runs | first failed (D-4), then 71 passed; seeds 0, 5, 11 |
| With source tests | 1 | 97 passed |
| Semantic source validation | 3 | failed twice by cross-check (D-5), then valid |
| With S1-c tests | 3 runs | first failed (D-6), then 142 passed; seeds 0, 9 |
| `make check-gen` after each stage | 4 | pass; `generated/aix_isa_pkg.sv`, `aix_isa.h` byte-identical to main |
| Metadata export | 3 | deterministic (byte-identical repeated export) |
| Totals | ~20 pytest runs, ~10 generation/check runs | within the plan's ceilings (40 / 20) |

Pre-existing tests were never modified. No failing check was weakened; every failure is recorded in the
plan §7 with its disposition.

## Remaining decisions and blockers

| # | Item | Owner |
|---|---|---|
| S1-D7 | tighten the Python decoder's acceptance of malformed streams before S1-e | ISA |
| S1-D8 | accept `isa_encoding.json` as authoritative in scope; amend the spec's provenance sentence at merge | ISA |
| S1-D9 | errata for TS-1 (`P-ready` clearing) and TS-2 (valid-region effects): wording proposed in `fa-clarification/proposed-E11-s1d9.md` | ISA |
| S1-D10 | rulings on M-1 to M-6 and Q-1; they block releasing the affected records as normative | ISA |
| S1-D11 | schema review before 1.0 (checklist SC-1 to SC-10 in `s1c-review-package.md`) | ISA, compiler, simulator |
| K-3 | historical status: unspecified (accepted). Approved: legal zero-work form for established forms; `acc` data, valid region and `P-ready` unchanged; ordering classification as for N ≥ 1 (D-K1 to D-K4, K-R1, K-R2). Final wording review: `k3-mma-n0-clarification.md` revision 2 and E11 amendment A-K1. RTL repair gate released (`k3-rtl-handoff.md`) | ISA wording; RTL |
| M2-B P1 ISA gate | grant or decline PA-1 to PA-3 (`fa-clarification/p1-isa-dependency-dispositions.md` §3), or accept the E11 text; PA-4 declined; G-4 not authorized | ISA |
| Reset and recovery | RC-1 to RC-8; architecture owner first (`reset-recovery-coordination.md`) | architecture, ISA |
| AT-7 | `VFILL` domain, immediate, extent and state effects (proposal attached); `aixc` emits `VFILL` today | ISA, compiler |
| M-8, NC-1 to NC-10 (dispositions: `fa-clarification/nc-decision-record.md`) | §9 exact-zero rule against the 2-ulp bound; SFU, fused-form, VEC, `VCVT`, `MMA.T` and full-tile clarifications. NC-5 (order), NC-7 and NC-8 are profile decisions | ISA; architecture for the profile decisions; RTL feasibility |
| OD-1 to OD-4, TS-3, TS-4, G-4 | operand domains, MMA result valid region, VEC kinds, addressing | ISA |
| S1-D4 | permission to compile C/C++ in `aix-isa` tests (S1-d D-1, S1-e) and the matching CI change, prepared separately | ISA, CI |
| X-8 | RTL execution correspondence of the corpus | RTL |
| transitive tile checks | simulator and RTL debug checker are direct-edge only | simulator, RTL |
| E8 obligations | `UNORDERED_DRAM_ACCESS`, RTL DRAM vectors, memory-controller visibility, config-C timing, reference-simulator location | simulator, RTL, integration |
| unchanged | NPD-1 to NPD-6; G-1 to G-10 (G-1 partly addressed by S1-c data, not by implementation); U1–U8; X1–X6. Architecture A normative, B56/S24 experimental | various |
