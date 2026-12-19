# S1-c independent schema and migration review package

**Status.** This package is prepared for a reviewer who did not write S1-b or S1-c. It is **separate from the
FlashAttention clarification package** (`fa-clarification/`), and it accepts nothing.

- S1-d and S1-e have not begun.
- Nothing is merged to main.
- No file under `python/`, `generated/`, `tests/` or `spec/` was changed to prepare it.

## 1. What is under review, and what is not

| In scope | Not in scope |
|---|---|
| **Migration (S1-b):** the encoding tables moved from Python literals to `isa_encoding.json`, with equality and binary compatibility | normative ISA wording (E10, E11, E12, VFILL): the FA package |
| **Schema (S1-c):** `metadata.schema.json`, its vocabulary, status model, predicates, constraints, versioning and export envelope | S1-D9: its content now lives in proposed E11 and is reviewed there |
| **Metadata content (S1-c):** `isa_semantics.json` facts against the clauses they cite | S1-D4 (compiling C/C++ in tests), prepared separately |
| Decisions S1-D7, S1-D8, S1-D10, S1-D11, **each separately** | S1-d, S1-e |

## 2. Artifacts (SHA-256 at this submission; unchanged since the commit named)

| File | Last changed | SHA-256 |
|---|---|---|
| `python/aix_isa/data/isa_encoding.json` | `b7b2724` | `1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3` |
| `python/aix_isa/data/isa_semantics.json` | `64b5e7d` | `505fca527e451005641e3137d5d8c538b4c3faf9aa021917b715fd37993ed062` |
| `python/aix_isa/data/metadata.schema.json` | `64b5e7d` | `385eb6181fd73cf6aa5be1310bfba2ceb7a11ed4db7b70a31691b2e95eaf4899` |
| `python/aix_isa/source.py` | `b7b2724` | `ec024f6560ee6a081e59038ee3628c65d17e23280cb3e1de7c3ee9d92e1b5256` |
| `python/aix_isa/semantics.py` | `64b5e7d` | `b18896c83bb444bc54e27821f9a259ec5def50048b3872ca9200a776e1b9a912` |
| `generated/draft/aix_isa_metadata.json` | `64b5e7d` | `e186642cfb56f49146ba2b7a864317d5fe48a18e22d61e4ea6de196a5133190a` |
| `generated/aix_isa_pkg.sv` | `773075f` (main) | `31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0` |
| `generated/aix_isa.h` | `773075f` (main) | `d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc` |
| `tests/baseline/corpus_v1.json` | `32b0234` | `b293761813d90730effbb886b8acf1534009703358be403b9e88b4da5fe0de57` |
| `tests/baseline/negative_v1.json` | `32b0234` | `1575d03be59c7352dbbe81647cac50967f0083707ccdcb289ece37183dd02396` |
| `tests/baseline/tables_v1.json` | `32b0234` | `6f02dd7be1d28d2af39b9507e7beffa768693e54ea9f3478c73eb13151576bf8` |

## 3. Recorded results (preserved; not re-run for this package)

| Result | Recorded at | Source |
|---|---|---|
| **142 tests passed** (`make test`) | S1-c (`64b5e7d`), and recorded again at `1c687d6` | `README.md` ledger; `fa-clarification/nc-decision-record.md` §0 |
| `make check-gen` passes; `generated/aix_isa_pkg.sv` and `aix_isa.h` are byte-identical to main | each S1 stage, and `1c687d6`. A `git diff main` of the two files is empty at this submission | the same |
| Metadata export deterministic (byte-identical repeated export) | S1-c | `README.md` ledger |
| Every failure on the way (D-1 to D-6) recorded with its disposition. No check weakened | — | `plan-of-record.md` §7 |

No code, data or generated file has changed since `1c687d6`, so these results stand. **They were deliberately not
re-run to collect a pass.** The reviewer may reproduce them:
- `make test`;
- `make check-gen`;
- `python -m aix_isa export-metadata`, compared with `generated/draft/aix_isa_metadata.json`.

Those runs are the reviewer's to authorize.

## 4. Migration review checklist (S1-b)

| # | Question for the reviewer | Evidence |
|---|---|---|
| MG-1 | Does every original table equal its pre-migration snapshot (26 tables, order kept where it was ordered)? | `test_s1b_baseline.py`; `tables_v1.json` produced from the unchanged codec at `2e8b8df` |
| MG-2 | Are the Python types and public names unchanged? | `s1c-metadata-and-schema.md` §1–§2 |
| MG-3 | Do the 8 corpus programs encode to the committed bytes, and decode back to the committed fields? | `corpus_v1.json` |
| MG-4 | Do the 27 negative encode inputs still raise `EncodeError`? Is the decoder's recorded behaviour on the 11 malformed streams unchanged, including its acceptances? | `negative_v1.json`; `s1c-metadata-and-schema.md` §2 |
| MG-5 | Does a second decoder written only from `isa_encoding.json` agree with the codec? | `test_s1b_source.py` |
| MG-6 | Is the duplicate-key and malformed-source rejection adequate? | `source.py`; 14 malformed sources |
| MG-7 | Were pre-existing tests left unmodified? | the 14 tests in `test_encoding.py`, `test_model.py` and `test_generate.py` |

## 5. Schema and metadata review checklist (S1-c)

| # | Question | Pointer |
|---|---|---|
| SC-1 | Status vocabulary (`established`, `unresolved`, `contradictory`, `not-applicable`): is "only `established` may be relied on" enforced and sufficient? | `s1c-metadata-and-schema.md` §3; `cross_check` |
| SC-2 | Bounded predicates (conjunctions of atoms, no expression language): sufficient for the known conditional cases? | §3 |
| SC-3 | `described` constraints (`checkable: false`): acceptable as documented facts? | §3; S1-D11 |
| SC-4 | Place of `derived.access_summary` in the export | §6; S1-D11 |
| SC-5 | Versioning: `specification_revision` against `schema_version`; the 0.x rule that "any minor change is breaking" | §6 |
| SC-6 | Clause correspondence: 320 established facts, each with a basis; 86 unresolved; 8 contradictory; 69 not-applicable | §4 |
| **SC-7 (new)** | **Absence against permission.** The `MMA` records hold `k-nonzero` (E6) and no N constraint. The export cannot distinguish "no constraint stated" from "explicitly permitted". K-3 showed this matters (`fa-clarification/proposed-E12-mma-empty-product.md` §5). Does the schema need an explicit "permitted, basis …" fact, or is absence acceptable while the record is `partial`? | `isa_semantics.json` `MMA` |
| **SC-8 (new)** | **Attribute effects without data effects.** E11 rule 6 and E12 (b) make metadata-only writes destination writes. GR-6 already separates data and state effects. Confirm that the `state.p_ready` vocabulary (`set`, `clear`, `not-applicable`) can express "clear on every destination operand, whatever the extent", without a new member | `metadata.schema.json` `state` |
| **SC-9 (new)** | **Numerics remain referenced.** E10's metric, reference and special values, and r0's profile fields, must not enter the metadata. Confirm that the schema has no member that would invite them | §3 ("Numerics are referenced … never represented") |
| **SC-10 (new, K-3)** | **Derived extents in predicates: a metadata-expressiveness limitation (owner direction).** The K-3 clarification establishes an N = 0 case for the established `MMA` forms, and the E11 amendment A-K1 makes their `P-ready` effect depend on it. N is derived from the runtime valid region of `b`, not from an instruction field, so the bounded predicate vocabulary cannot express it. **It must not be encoded as an instruction-field predicate.** No schema or metadata change is made as part of the clarification. Open for S1-D11: whether a later schema represents runtime-state conditions at all, and how (for example as a `described` case) | `k3-mma-n0-clarification.md` §5 |

**Later (semantic errata closure):** proposed dispositions of SC-1 to SC-10 and a non-author review plan are in
`closure/s1c-dispositions-and-review-plan.md`. This package is otherwise unchanged.

## 6. Decisions, kept separate

| # | Decision | Recommendation (unchanged from `s1c-metadata-and-schema.md` §7) | Interaction with this release |
|---|---|---|---|
| S1-D7 | Tighten the Python decoder's acceptance of malformed streams, as one erratum before S1-e | yes | none |
| S1-D8 | `isa_encoding.json` authoritative within its scope; amend the spec's provenance sentence at merge | yes | none |
| S1-D10 | Rulings on M-1 to M-6 and Q-1. M-8 is now proposed for resolution by E10 | M-1 and Q-1 first | M-8's record would follow E10. K-3 is not a contradiction |
| S1-D11 | Schema review before 1.0 | review SC-1 to SC-10 | SC-7 to SC-10 are new |

**Not decided by this package:**
- the acceptance of S1-c;
- the merge;
- the metadata updates that E10, E11 or E12 would cause. Those go through the S1-c route after S1-c acceptance.
