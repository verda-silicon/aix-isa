# S1-b / S1-c — declarative sources, draft semantic metadata and schema

Status: **draft, submitted for S1-c schema and migration acceptance review. Not merged to main.**
Branch `isa-s1/implementation`. Specification revision v0.1.0-E9 (main `6783f6a`).

## 1. Files

| File | Role | Status |
|---|---|---|
| `python/aix_isa/data/isa_encoding.json` | encoding and architectural-identity tables (S1-b) | proposed authoritative within its scope (§12 tables, §8.1 edges, opcode→queue) |
| `python/aix_isa/data/isa_semantics.json` | per-opcode semantic metadata (S1-c) | **draft** |
| `python/aix_isa/data/metadata.schema.json` | schema of the export, JSON Schema 2020-12 subset | **draft**, `x-schema-version` 0.1.0 |
| `python/aix_isa/source.py` | loading, duplicate-key rejection, structural validation of the encoding source | |
| `python/aix_isa/semantics.py` | stdlib schema validator, cross-checks, derived access summary, export envelope, version policy | |
| `generated/draft/aix_isa_metadata.json` | the export (`python -m aix_isa export-metadata`) | draft; checked current by a test, not by `make check-gen` |
| `tests/baseline/*.json` | pre-migration table snapshot, reference corpus, negative corpus | immutable; produced at `2e8b8df` |

Public Python names are unchanged: `OPCODES`, `FIELD_SPECS`, `QUEUE_OF`, `VEC_OPS`, `EDGES`, `FLAG`,
`QUAL_TABLES`, `DTYPES`, `INCR_FIELDS`, the size constants and `Q` / `SP`. `encode` / `decode` are
unchanged code. `Q` and `SP` stay Python enumerations and are checked against the source at import.

## 2. Migration equality and binary compatibility (S1-b evidence)

| Check | Result | Test |
|---|---|---|
| Every original table equals the pre-migration snapshot (26 tables, ordered where the original is ordered; `QUEUE_OF` as a mapping, see plan D-1) | pass | `test_s1b_baseline.py::test_every_table_equals_the_snapshot` |
| Python types unchanged (list / dict / set / tuple of `Q`, `F` dataclass, bytes) | pass | `…::test_table_types_are_unchanged` |
| 8 corpus programs (every opcode, every optional-field combination, loop-variant forms up to three extension words, descriptor sharing and first-use order, field-width boundaries, immediates incl. −0.0, ±inf, smallest subnormal, max binary32) encode to the committed bytes, from the builders **and** from the stored normalized form | pass | `…::test_corpus_encodes_to_the_baseline_bytes` |
| Decoding the committed bytes gives the committed normalized fields, which equal the inputs | pass | `…::test_corpus_decodes_to_the_baseline_fields` |
| 27 negative encode inputs raise `EncodeError` | pass | `…::test_negative_encode_inputs_are_rejected` |
| 11 malformed streams: decoder behaviour identical to the recorded behaviour | pass | `…::test_decoder_behaviour_on_malformed_streams_is_unchanged` |
| `generated/aix_isa_pkg.sv`, `generated/aix_isa.h` byte-identical (SHA-256) | pass; `make check-gen` passes | `…::test_generated_views_are_byte_identical_to_the_baseline` |
| A second decoder written only from the layouts in `isa_encoding.json` decodes the corpus like the codec | pass | `test_s1b_source.py::test_source_layouts_decode_the_corpus_like_the_codec` |
| 14 malformed sources and invalid / duplicate-key JSON rejected | pass | `test_s1b_source.py` |
| The 14 pre-existing tests | pass, **unmodified** | `test_encoding.py`, `test_model.py`, `test_generate.py` |

Observed behaviour of the comparison authority recorded by the negative corpus, **not changed**:

| Malformed stream | Python `decode` today |
|---|---|
| bad magic, bad version, opcode ≥ 40, instruction-count mismatch, missing extension word | `EncodeError` |
| truncated in the descriptor table; empty input | `struct.error` (not `EncodeError`) |
| truncated in the middle of the last word | **accepted** (short slice read as a smaller integer) |
| queue code that disagrees with the opcode | **accepted** (decoded with the stated queue) |
| an unused flag bit set; a reserved header byte set | **accepted** (ignored) |

These matter for S1-e: a native decoder that rejects them will differ from the authority. Whether the
authority should be tightened is decision S1-D7 (§7).

## 3. Semantic metadata model

One record per opcode (40). Every fact is an object with a `status`:

| Status | Meaning |
|---|---|
| `established` | stated by the clauses in `basis`; the only status a consumer may rely on |
| `unresolved` | not stated; `open` names the open item; values, if any, are not claims |
| `contradictory` | the specification states incompatible things; `open` names the item; nothing is asserted |
| `not-applicable` | the attribute does not exist for this operand (for example `P-ready` on INP) |

Per record: `class`, `completeness` (`complete` · `partial` · `contradictory` · `encoded-undocumented`),
`v1` (`no-statement` · `not-implemented`, from E6 only: no implementation conformance is claimed),
`basis`, `operands`, `dram`, `registers`, `constraints`, `faults`, `open`.

Per tile operand: encoded `field`; `role`; `domain` (scratchpads, with conditional cases); data
`effect` (`read` · `write` · `read-write`, conditional); written or read `extent`; `slots` (wide = 4);
`requires` (state requirements: `p-ready`, `kind-row`, `kind-2d`, `valid-entries-at-least`);
`state` (`valid_region`: replace from fields · preserve · union rows at `row0`; `p_ready`: set · clear ·
not-applicable). Data effects and state effects are separate members (GR-6), so a `P-ready`
requirement is never reduced to a read.

**Predicates** are bounded: a `when` is a conjunction of atoms, each one of `{field, eq|ne|present}`,
`{operand, in: [scratchpads]}`, `{operand_in: [...]}`, `{device, eq}`. Cases are tried in order; the
default applies otherwise. There is no expression language.

**DRAM**: `class` none / read / write, `region_field`, `footprint` static / index-dependent,
`index_operand`, `bytes` and `scales` facts. The incomplete addressing rules of E8 / E9 stay
unresolved (`LOAD.3D` bytes; `row0` ≠ 0 or `col0` ≠ 0 on `LOAD.2D` / `STORE.2D`).

**Constraints** have a closed `kind` vocabulary (`multiple-of`, `le-device`, `operand-extent`,
`qualifier-destination`, `index-in-range`, `same-tile`, `same-scratchpad`, `exactly-one-present`,
`edge-legal`, `qualifier-store`, `described`). `described` constraints carry `checkable: false` and a
statement: they are documented facts, not executable checks.

Numerics are referenced (`§9`, E1, E5) and never represented; NPD-1 to NPD-6 are not touched.

## 4. Clause correspondence

Counts of facts by status per opcode (from the source at this revision):

| Opcode | Completeness | Established | Unresolved | Contradictory | Open items |
|---|---|---|---|---|---|
| `PUSH` | complete | 2 | 0 | 0 | — |
| `POP` | complete | 2 | 0 | 0 | — |
| `LOAD.2D` | partial | 9 | 6 | 0 | G-4 |
| `LOAD.3D` | partial | 6 | 3 | 0 | G-4 |
| `LOAD.IDX` | contradictory | 18 | 2 | 3 | Q-1, TS-1, TS-2, M-6 |
| `STORE.2D` | partial | 8 | 4 | 0 | G-4 |
| `STORE.IDX` | contradictory | 14 | 0 | 2 | M-1 |
| `MMA` | partial | 18 | 3 | 0 | TS-1, TS-3 |
| `MMA.T` | partial | 16 | 3 | 0 | TS-1, TS-3 |
| `MMA.MASKED` | partial | 23 | 3 | 0 | TS-1, TS-3 |
| `VROWMAX`, `VROWSUM` | partial | 8 | 3 | 0 | TS-2, TS-4 |
| `VSUB`, `VMUL`, `VADD`, `VMAX` | partial | 10 | 2 | 0 | TS-1, TS-2 |
| `VNEG` | partial | 7 | 1 | 0 | TS-1 |
| `VSCALE_ACC` | partial | 9 | 2 | 0 | TS-1, TS-2 |
| `VGATE` | partial | 8 | 4 | 0 | OD-1, TS-1, TS-2 |
| `VCVT` | partial | 13 | 3 | 0 | TS-1, TS-2 |
| `VCOPY` | partial | 10 | 2 | 0 | TS-1, TS-2 |
| `VMASK` | contradictory | 6 | 4 | 1 | OD-2, M-4, TS-1, TS-2 |
| `VEXP2` | partial | 9 | 2 | 0 | TS-1, TS-2 |
| `VEXP2.SUM` | partial | 11 | 5 | 0 | OD-3, TS-1, TS-2 |
| `VRCP`, `VLOG2`, `VSIGMOID` | partial | 5 | 2 | 0 | TS-1, TS-2 |
| `VFILL` | encoded-undocumented | 1 (no DRAM access, §1) | 6 | 0 | AT-7 |
| `VTOPK` | partial | 15 | 4 | 0 | TS-2, M-7 |
| `VCOUNT` | partial | 6 | 1 | 0 | TS-4 |
| `VSEL` | partial | 16 | 3 | 0 | TS-1, TS-2 |
| `SEND` | contradictory | 4 | 0 | 1 | M-2, M-5 |
| `RECV` | partial | 4 | 2 | 0 | TS-2, M-5 |
| `RECV.ANY` | contradictory | 3 | 3 | 1 | OD-4, M-3, M-5, TS-2 |
| `LOOP`, `ENDLOOP`, `FINISH`, `SET*` | complete | 1–3 | 0 | 0 | — |

Totals: 320 established, 86 unresolved, 8 contradictory, 69 not-applicable. Every established fact has
a clause basis (enforced by `cross_check`).

Finding: the dominant gaps are general rather than per-opcode. **TS-1** (when `P-ready` is cleared) and
**TS-2** (the valid-region attribute an instruction leaves, where the text defines no `rows_valid` /
`cols_valid`) together account for most unresolved facts. Two short errata would move most VEC
records to `complete`. They are listed as decisions, not drafted as text (§7).

## 5. Specification-table consistency (S1-D3)

The normative tables stay hand-written. `tests/test_s1c_spec_consistency.py` parses them and compares:

| Table | Result |
|---|---|
| §12 opcode table (names and numbers) | equal |
| §8.1 edge table | equal (17 edges) |
| §12 dtype codes, queue codes, scratchpad codes | equal |
| §4 allowed destinations per qualifier | equal to `qualifier_destinations.load` |
| §1 queue table against the summary derived from **established** per-opcode domains | no contradiction; the table is broader in exactly one pair: VEC reads STATE, which no established VEC operand domain supports (VGATE `acc` is OD-1) |
| §2.2 "written by / read by" against the same summary | same result |
| §5.3 rows for `VNEG` and `VFILL`; `VFILL` encoded-undocumented in prose and data | present, consistent |

A contradiction (an established domain the tables deny) fails the test. The one recorded broader pair
is held in the test, so any new difference fails too.

## 6. Versioning and export envelope (S1-D5, draft)

```
{ "format": "aix-isa-metadata",
  "schema_version": "0.1.0", "schema_status": "draft",
  "encoding_version": 1, "isa_version": "0.1.0", "specification_revision": "v0.1.0-E9",
  "sources": [ {"name": "isa_encoding.json", "sha256": …, "source_version": 1},
               {"name": "isa_semantics.json", "sha256": …, "source_version": 1} ],
  "encoding": {…}, "semantics": {…}, "derived": {"access_summary": {…}} }
```

| Identifier | Changes when |
|---|---|
| `encoding_version` | the binary stream format changes (never for metadata or semantic changes) |
| `isa_version` | the ISA version changes |
| `specification_revision` | an erratum changes the specification, including architectural semantics recorded in the metadata |
| `schema_version` | the *shape* of the export changes |
| `sources[].sha256` | any byte of a source changes; identifies exactly what was exported |

Schema compatibility policy:

| Change | 1.x and later | 0.x (draft, now) |
|---|---|---|
| major | breaking: remove or rename a member, change a member's meaning or type, narrow a vocabulary | — |
| minor | additive: a new optional member or vocabulary value; readers of the same major and an older minor reject by default and may opt in to reading it, ignoring unknown members | **breaking**: any 0.x minor may change shape; readers accept only their own minor |
| patch | editorial: descriptions, no structural change; always accepted | same |

An architectural semantic change (a fact moving from `unresolved` to `established`, a new domain) is a
**specification revision**, recorded in `specification_revision` and the source hash. It is not a schema
change. Serialization is deterministic: sorted keys, ASCII escapes, indent 1, no NaN, one trailing
newline. `read_export` rejects malformed JSON, duplicate keys, the wrong format, unsupported versions and
any schema violation. The schema is **not frozen**.

## 7. Decisions requested at this review

| # | Decision | Recommendation |
|---|---|---|
| S1-D7 | Should the Python decoder reject truncated streams, queue/opcode mismatches, set reserved bits and unused flags? Each is a behaviour change of the comparison authority and needs its own erratum | yes, as one erratum before S1-e, so the native codec is specified rather than bug-compatible |
| S1-D8 | Accept `isa_encoding.json` as authoritative within its scope, and amend the provenance sentence of the specification ("the normative encoding is `encoding.py`") when the branch merges | yes |
| S1-D9 | Draft errata for TS-1 (P-ready clearing) and TS-2 (valid-region effect of VEC instructions) | yes; they resolve most unresolved facts |
| S1-D10 | Owner rulings on M-1 to M-6 and Q-1. Per S1-D1, these contradictions **block releasing the affected records as normative**; they do not block the rest | rule on M-1 (STORE.IDX) and Q-1 (LOAD.IDX → ACC) first: both affect DMA lowering |
| S1-D11 | Schema review: vocabulary, `described` constraints, the place of `derived` in the export | review before 1.0 |
