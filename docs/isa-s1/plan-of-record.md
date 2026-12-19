# ISA-S1 staged implementation — plan of record

Recorded **before** any specification, table or code change of this release. Later deviations are
added in §7 and never edited out.

## 1. Pins

| Item | Revision |
|---|---|
| `aix-isa` main at start | `6931515` (specification revision v0.1.0-E8, encoding version 1, `ISA_VERSION` 0.1.0) |
| ISA-S1 assessment | `7c246d7` on `assessment/isa-s1-instruction-semantics` |
| Read-only references | `aix-rtl` `462245c`, `tcta` `701d777`, `aix-compiler` `a1e8172`, `aix-sim` `b35d2e6` |
| Interpreter | Python 3.11.4 (installed); compatibility target Python ≥ 3.10; pytest 9.2.0 (installed). Standard library only for new code. |

## 2. Branches and task order

| # | Task | Branch | Merge to main? |
|---|---|---|---|
| T0 | this plan | `isa-s1/implementation` | no |
| T1 | **S1-a**: erratum E9 (access-table reconciliation, AT-1–AT-9 as approved), decision record, final diff review | `review/e9-access-table` from main | **yes**, after local checks |
| T2 | bring main (with E9) into `isa-s1/implementation` | `isa-s1/implementation` | no |
| T3 | **S1-b baseline**: snapshot of every original Python table and an immutable encoded reference corpus, produced by the *unchanged* code and committed before any table changes | `isa-s1/implementation` | no |
| T4 | **S1-b migration**: `isa_encoding.json` + loader; `model.py` / `encoding.py` take their tables from it under the same public names; codec algorithms untouched | same | no |
| T5 | **S1-c**: draft `isa_semantics.json`, draft schema, stdlib validator, export envelope, derived access summary, specification-table consistency checks | same | no |
| T6 | S1-d and S1-e implementation plans, cross-language conformance plan, VFILL proposal, owner handoffs, execution ledger | same | no |
| — | **stop** for S1-c schema and migration acceptance review | | |

## 3. Expected results

| Check | Expected |
|---|---|
| E9 | text only; no change to `python/`, `generated/`, opcodes, fields, encoding version, `ISA_VERSION` |
| Original-table equality | every table in §4 equal to the T3 snapshot, element for element and in order where the original is ordered |
| Binary compatibility | every corpus case encodes to the committed bytes; decode of the committed bytes gives the committed normalized fields |
| Generated views | `generated/aix_isa_pkg.sv` and `generated/aix_isa.h` byte-identical to main |
| Existing tests | the 14 existing tests pass unmodified |
| Determinism | two exports of the metadata are byte-identical; the export's source hashes match the files |
| Schema | the export validates; malformed documents and unsupported versions are rejected |
| Prose consistency | §12 opcode table, §8.1 edge table and the §1 / §2.2 access tables checked against the records; every difference either reported as a known open item or a failure |

## 4. Tables in scope for S1-b equality

`OPCODES`, `OPCODE_CODE`, `EXT`, `FIELD_SPECS` (every `F` with name, kind, pos, opt, in order), `QUEUE_OF`,
`VEC_OPS`, `EDGES`, `QUEUES`, `QUEUE_CODE`, `SPS`, `SP_CODE`, `DTYPES`, `DTYPE_CODE`, `FLAG`,
`FLAG_NEXT_SHIFT`, `QUAL_TABLES`, `INCR_FIELDS`, `INCR_FIELD_CODE`, `INCR_KINDS`, `VERSION`, `MAGIC`,
`HEADER_BYTES`, `DESC_BYTES`, `WORD_BYTES`, `MAX_DESC`, `NONE64`, plus the word, header, descriptor and
tile-reference layouts (checked against probes of the unchanged codec, since those layouts are code).

## 5. Test coverage

| Area | Tests |
|---|---|
| Baseline | snapshot equality; corpus encode bytes; corpus decode fields; negative corpus rejections |
| Loader | malformed source, unknown keys, duplicate opcodes, wrong version are rejected |
| Semantics | every opcode has a record; every operand names an encoded field; domains are scratchpads; predicates bounded; statuses from a closed vocabulary; no `established` fact without a clause basis |
| Export | determinism; hashes; schema validation; unsupported major / newer minor; malformed input |
| Consistency | §12 opcodes, §8.1 edges, §1 / §2.2 summaries against the records |

## 6. Ceilings and stop conditions

- At most 40 local `pytest` runs and 20 generation runs in total. No network except `git push`. No
  installs, no remote CI (`[skip ci]` on every commit), no execution in other repositories.
- **Stop** (record in §7, do not work around) if: any original table differs from the snapshot; any
  corpus byte differs; a generated view changes; an existing test would need to change; a prose /
  metadata contradiction would have to be resolved by precedence to release an *established* fact.
- Unresolved semantics are recorded as unresolved, never filled in.

## 7. Deviations and failed attempts

*(appended during execution)*

| # | Stage | What happened | Disposition |
|---|---|---|---|
| D-1 | T3 | The first baseline run failed `QUEUE_OF` equality on unchanged code: its key order comes from iterating the set `VEC_OPS`, so it depends on `PYTHONHASHSEED`. Confirmed with seeds 1, 2, 3 (three different orders). Nothing in the repository depends on that order (`asm.py` looks up by key). | The snapshot records `QUEUE_OF` sorted and the test compares it as a mapping. This is not a weakened check: the original never had a stable order. The migrated table will have a deterministic order. Suite run with seeds 0, 1, 3, 7. |
| D-2 | T3 | Two negative-corpus cases (`imm_not_binary32`, `scale_t_not_binary32`) did not raise after normalization: the normalized form stored every float as a binary32 bit pattern, which rounded the offending value away. | Normalized form fixed: a float that is not binary32 is stored as `{"f64": float.hex()}`, and region `scale_t` uses the same rule. |
| D-3 | T3 | Because of D-1 and D-2 the baseline was written three times. `python/` and `generated/` were unchanged at every write (`git status`); all three writes record `produced_at` `2e8b8df`. Only the last write is committed. | Recorded. |
| D-4 | T4 | First migrated run failed `FIELD_SPECS` equality: the source listed fields in opcode order, the original dict is in hand-written order (`VROWMAX`, `VROWSUM`, `VCOPY`, `VSUB`, …). | The source keeps the original key order exactly; the loader checks membership instead of order. The snapshot comparison is unchanged and passes. |
| D-5 | T5 | The first validation of the draft semantic source failed the cross-checks three times: `LOAD.IDX` marked `partial` while holding contradictory facts; `VCOUNT` marked `partial` with every fact established (its kind requirement had not been recorded); `RECV.ANY` used open item TS-2 without declaring it. | Source corrected (`LOAD.IDX` → `contradictory`; `VCOUNT` and `VROWMAX`/`VROWSUM` gain unresolved kind requirements, TS-4; TS-2 declared). The cross-check rules were not relaxed. |
| D-6 | T5 | `test_nothing_about_vfill_is_established` failed: the authoring default gave `VFILL dst` an established slot extent of 1, which no clause states. | Slot extent marked unresolved (AT-7). The test was not changed. |
| D-7 | all | Python 3.10 is not installed; compatibility with 3.10 is by inspection only (no `tomllib`, no 3.11-only syntax; `from __future__ import annotations` for `X \| None`). | Recorded; to be confirmed by CI when CI changes are approved separately. |

