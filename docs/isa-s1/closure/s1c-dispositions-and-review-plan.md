# S1-c: proposed dispositions of SC-1 to SC-10, and the non-author review plan

> **Later (review result):** `../s1c-review/README.md`: SC-4 disagreed, every other SC amended; SRV-3 and SRV-6 fail.

> **Later:** SRV-1 to SRV-9 authorized (read only, against E9): `../application/s1c-review-authorization.md`.

**Status. Proposed dispositions for the separate S1-b/S1-c review. Nothing accepted; nothing changed.** No schema,
metadata, codec, decoder, generated file or test is changed in this release, and no test was re-run. S1-d and
S1-e are not started. The migration and schema review package `../s1c-review-package.md` is preserved unchanged
apart from its pointer to this record.

## 1. Principles the dispositions apply (owner direction)

| # | Principle | Effect on the metadata |
|---|---|---|
| SCP-1 | **Absence of a constraint is not permission** | a consumer must not read a missing constraint as "permitted". Legality is stated only by an `established` fact with a basis |
| SCP-2 | **Architectural data effects, metadata effects and ordering access classifications are distinct** | a tile operand's data effect (elements written or read), its state effect (valid region, `P-ready`) and its ordering classification (read / write for §8.2, §8.4, by reference) are three facts. One never stands in for another (K-3 items 2–4; E-TW §2.2) |
| SCP-3 | **Runtime-derived N is not an encoded instruction field** | no predicate may encode N = 0 (or any valid-region-derived quantity) as an instruction-field condition |
| SCP-4 | **Unresolved and contradictory records are not normative facts** | only `established` facts may be consumed; `unresolved` and `contradictory` facts carry no claim, whatever values they hold |
| SCP-5 | **Numerical realization functions stay outside instruction metadata** | numerics are referenced by clause (§9, E1, E5, E10), never represented; profile fields (NPF-, PGR-) never enter |

## 2. Dispositions

| # | Question (`../s1c-review-package.md` §5) | Proposed disposition | Change now? |
|---|---|---|---|
| SC-1 | Status vocabulary; "only `established` may be relied on" | **sufficient, with SCP-4 stated as a consumer rule in the export header** at the next schema revision. `cross_check` already rejects an `established` fact without a basis | no |
| SC-2 | Bounded predicates sufficient? | **sufficient for field-, operand-domain- and device-conditioned cases.** Not sufficient for runtime-state conditions (SC-10), which are not to be expressed as predicates. No expression language is to be added | no |
| SC-3 | `described` constraints (`checkable: false`) | **acceptable as documented facts**, provided a consumer treats them as non-executable and they never narrow or widen legality by omission (SCP-1) | no |
| SC-4 | Place of `derived.access_summary` | **keep it derived, and label it as the ordering access classification by reference** (SCP-2). It must not be read as a data effect: for an N = 0 `MMA` the summary says `acc` is written although no element is (K-3 item 2) | label at the next schema revision |
| SC-5 | Versioning (`specification_revision` against `schema_version`; 0.x minor is breaking) | **accept.** Each applied erratum (E10, E11, E-K3, E-TW, E-VF, E-RR) bumps `specification_revision`; a vocabulary change bumps the schema minor | no |
| SC-6 | Clause correspondence (320 / 86 / 8 / 69) | **accept as the recorded state at `64b5e7d`.** After application of the errata, facts move from `unresolved` to `established` only through the S1-c route, each with the applied clause as basis. Proposed text is never a basis | no |
| SC-7 | Absence against permission (`MMA` holds `k-nonzero`, no N constraint) | **SCP-1 governs.** Absence stays acceptable in a `partial` record. Where legality is established for a case that a consumer could otherwise misread (E-K3: N = 0 legal for established forms), the record carries a `described` fact citing the clause, not a predicate | no |
| SC-8 | Attribute effects without data effects (`state.p_ready`: set / clear / not-applicable) | **the vocabulary suffices for E11 rule 2 and for `VFILL` (clear), but not for the E-K3 exception**, which depends on runtime N (SC-10). Record the exception as a `described` fact; do not add a member that encodes N. Data and state effects stay separate (GR-6, SCP-2) | no |
| SC-9 | Numerics remain referenced | **confirmed (SCP-5).** E10's metric, reference and special values, and every profile field, stay out. The `VMAX` N1/Z1 and §9.1 rows are referenced by clause only | no |
| SC-10 | Runtime-derived N | **a metadata-expressiveness limitation, preserved (SCP-3).** N = 0 is not encoded as an instruction-field predicate. If represented at all, it is a `described` fact citing E-K3. Whether a later schema models runtime-state conditions is for S1-D11 | no |

**Separate decisions unchanged:** S1-D7 (decoder tightening before S1-e), S1-D8 (`isa_encoding.json`
authoritative), S1-D10 (M-1 to M-6, Q-1; M-8 now resolved by E10 on application), S1-D11 (schema review).

## 3. Non-author review plan

**Reviewer.** Someone who wrote none of S1-b, S1-c or this release's records. The author answers questions in
writing and does not edit the artifacts during the review.

**Inputs.** The artifacts and SHA-256 of `../s1c-review-package.md` §2 (unchanged since `64b5e7d`/`b7b2724`), the
schema record `../s1c-metadata-and-schema.md`, this record, and E9 (`6783f6a`). Proposed errata are context, never a
basis.

| Step | Task | Pass criterion | Evidence produced |
|---|---|---|---|
| SRV-1 | Verify the artifact hashes | all equal §2 of the package | hash list |
| SRV-2 | MG-1 to MG-7 (migration) | each answered with the cited test or file | written answers |
| SRV-3 | Sample clause correspondence: at least 40 `established` facts across every completeness class, each traced to its `basis` clause in E9 | no fact stated beyond its clause; every mismatch recorded | sample table with outcomes |
| SRV-4 | Every `unresolved` and `contradictory` fact names an open item that exists (TS-, OD-, G-, M-, Q-, AT-) | none orphaned | list |
| SRV-5 | SCP-1: search for any consumer path that treats an absent constraint as permission | none | finding list |
| SRV-6 | SCP-2: check that no record collapses data effect, state effect and ordering classification | none collapsed; `access_summary` labelled as ordering | finding list |
| SRV-7 | SCP-3: no predicate atom references a valid-region-derived quantity | none | finding list |
| SRV-8 | SCP-5: no numerical value, metric or profile field in the schema or the data | none | finding list |
| SRV-9 | SC-1 to SC-10: agree, disagree or amend each disposition of §2 | a written verdict per item | verdict table |
| SRV-10 | Reproduction (only if the owner authorizes execution): `make test`, `make check-gen`, `python -m aix_isa export-metadata` compared byte for byte | 142 passed; generated files unchanged; export identical | logs, kept with failures |

**Rules.** No artifact is changed during the review. Every discrepancy is recorded, including those the reviewer
judges minor. SRV-10 is not run without authorization; the recorded results (142 passed, `1c687d6`) stand until then.

**Outcome.** A review record with SRV-1 to SRV-9 (and SRV-10 if authorized), then the owner's S1-c acceptance decision,
separately from S1-D7, S1-D8, S1-D10 and S1-D11.
