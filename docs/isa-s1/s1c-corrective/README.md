# S1-c corrective revision against E9: preregistration, dispositions and validation budget

**Status. Preregistered candidate; not validated; not accepted.**
- **Branch.** `isa-s1/s1c-corrective-e9`, based on the E9 S1-c candidate `64b5e7dc` (owner authorization, this round).
- **Basis.** v0.1.0-E9 only. E10 to E13, E-S1D9, E-RR and the provisional compiler authorizations (PA-1, PA-2,
  PA-3, PA-5, PZ-1) are **not** inputs: no fact cites them, and none is weakened or strengthened because of them.
- **Not touched.** The encoding (`isa_encoding.json`), the codec, the decoder and the generated SV/C views.
- **What runs, and when.** Nothing of the package or its tests has been executed for this revision (§8). The
  authorized validation (§7) runs only after the non-author review of this preregistration.

| Pin | Value |
|---|---|
| Base | `64b5e7dc3d90422b34edbf47ed4cb977540f7be4` (S1-c draft; E9 specification) |
| Review that this answers | `isa-s1/implementation` `6cbcb37`: `docs/isa-s1/s1c-review/review-record.md` (SHA-256 `8fa663f8…6def`), RVF-1 to RVF-35 |
| Owner decision | not accepted with waivers; SRV-3 and SRV-6 stay failed; E9 reproduction (142 passed, `make check-gen` passed) retained |

**Candidate sources (SHA-256, before VB-1):**

| File | SHA-256 |
|---|---|
| `python/aix_isa/data/isa_semantics.json` | `2dd11467…62d7d0` |
| `python/aix_isa/data/metadata.schema.json` | `60f686c7…10e505` |
| `python/aix_isa/semantics.py` | `2581ac85…a84a3` |
| `tests/test_s1c_semantics.py` | `99d2500e…c629ae` |
| `tests/test_s1c_spec_consistency.py` | `5d701aca…b51a4dd` |
| unchanged: `isa_encoding.json`, `aix_isa_pkg.sv`, `aix_isa.h` | `1db05dbf…96c3`, `31bbb21b…f7b0`, `d11e6bb7…28fc` |
| `generated/draft/aix_isa_metadata.json` | still the E9 export `e186642c…190a`. It is stale until VB-1 regenerates it |

**Exact edits.** The data and schema edits are the two scripts in this directory: `apply_corrections.py` and
`apply_schema_changes.py`. Each edit asserts the value it replaces. `applied-edits.tsv` lists all 187 data edits by
correction, with their paths. Code and test edits are the commit diff.

## 1. Principles applied (owner direction)

| # | Rule |
|---|---|
| CP-1 | Absence never implies permission, in any record, a `complete` record included. This is stated to consumers in the exported `semantics.description` |
| CP-2 | No legality, fault attribution, data effect or numerical guarantee is stated unless an E9 clause states it |
| CP-3 | **Fail closed.** Where E9 does not state a fact, it is `unresolved` with an open item that exists. Where the schema cannot express an E9 requirement, the predicate form is `unresolved` with an explicit `XP-` item, and the clause text goes into a `described` constraint |
| CP-4 | No predicate-language expansion. No new atom kind, constraint kind or quantity. No competing codec |
| CP-5 | Schema compatibility changes are versioned (0.1.0 → 0.2.0) and reviewed before use (§3) |

**New identifiers.** All were checked against every branch of the eight repositories; none is in use.
- `OQ-1` to `OQ-5`: open items at E9 raised by the review.
- `XP-1`: a requirement the schema cannot express.
- `SCR-n`: corrections.

`M-9` was avoided because it already appears in the `isa-s1/implementation` records.

## 2. Disposition of every review finding

Key: **C** corrected in this revision · **R** recorded as a limitation (no artifact change) · **D** deferred
(out of S1-c scope; the owner and destination are named).

| RVF | Sev. | Disp. | Correction |
|---|---|---|---|
| 1 | sig. | C | **SCR-1.** The schema makes `status` required on every case (`$defs.case` and the new member case definitions). The 10 status-less cases now state `established`, and the 7 without a basis cite one (§5.4, §6.5, §5.3/§6.3). `semantics.py` no longer defaults a missing status to established (`_effects`, `_domain`). `cross_check` rejects any conditional alternative without a status |
| 2 | **block.** | C | **SCR-2.** The 11 written extents (VSUB, VMUL, VADD, VMAX `src`; VSCALE_ACC `acc`; VEXP2, VEXP2.SUM, VRCP, VLOG2, VSIGMOID `t`; VCOPY `dst`) become `unresolved` TS-2 |
| 3 | **block.** | C | **SCR-3.** The three `BAD_SHAPE` attributions become `fault: null`, and `BAD_SHAPE` leaves `LOAD.IDX.faults`. `STORE.IDX idx` kind-row now cites §5.1, the index semantics §5.2 refers to. `cross_check` requires every attributed fault to be in the record's `faults`. RVF-3b: `qualifier-*` and `edge-legal` add §10 to their basis. The fault table names the codes; §4 and §8.1 name the illegal forms |
| 4 | **block.** | C | **SCR-4.** `LOAD.IDX dram.scales` default `in-row` → `per-qualifier`, basis §4, §6.1, Appendix A. The M-6 cases are unchanged |
| 5 | sig. | C | **SCR-5.** LOAD.2D `dst.extent` and `valid_region`, and STORE.2D `src.extent`, become `unresolved` G-4 with no zero default. So do `dram.bytes` of both. E9 does not say that zero is neutral |
| 6 | sig. | C | **SCR-6.** The MMA `row0 ≠ 0` cases become `unresolved` **XP-1**: `row0 ∈ {0, T_M, …}` is not expressible, because `multiple-of` takes an integer. The §5.4 addendum is recorded verbatim as a `described` constraint (`row0-addendum`, `fault: null`). The MMA.MASKED `row0` cases become `unresolved` **OQ-5**: §5.4 says "As MMA", and the addendum names MMA only |
| 7 | sig. | C | **SCR-7.** SETBASE gets a `contradictory` `described` constraint (OQ-1: `imm64` §5.7 against `s32 imm` §12 with 32-bit registers §5, §7). The record becomes `contradictory` |
| 8 | sig. | C | **SCR-8.** All 31 VEC-capable operands with an established domain and no kind requirement get a `kind-2d` requirement, `unresolved` TS-4, `fault: null`. It is conditional on `operand in [VEC]` where the domain is wider. The TS-4 note states that this records an open kind and implies neither kind. Operands whose domain is itself open carry their domain item |
| 9 | sig. | C | **SCR-9.** `$defs.access_summary` and `semantics.access_summary` are labelled as what they are: a union over established alternatives of established domains by data effect. That is a may-summary compared with the §1 and §2.2 permission tables, **not an ordering classification** and not a per-instance access set. The derivation is unchanged, and the summary is identical to the E9 export (§6). Case evaluation is stated as first-match in `$defs.case` |
| 10 | sig. | C | **SCR-10.** Closed vocabularies in the schema: `effect_value`, `extent_value` (each term defined), `p_ready_value`, `region_rule`, `dram_bytes_value` and `dram_scales_value`, each with its own fact and case definitions. Schema 0.2.0 |
| 11 | sig. | R | **Encoding-layout evidence.** The MG-5 second decoder compares only `tref`, `u8`, `u16`, `u32`, `reg` and `f32` fields, and the codec does not read the layout members. **Recorded limit: the layout members of `isa_encoding.json` are corroborated by the codec only for those kinds. S1-D8 (encoding JSON authoritative) is not supported for the `s16`, `s32`, `flag`, `qual:*`, `queue` and `desc` kinds, the qualifier field or extension entry contents.** No test extension: one that decoded the remaining layouts would be the competing codec the owner excluded. `isa_encoding.json` is unchanged, so its hash and the views stay identical |
| 12 | minor | D | `source.py` structural-validation gaps are S1-b; to S1-D7 (decoder and source tightening, before S1-e). `read_export` now catches the exception types those gaps raise (SCR-30) |
| 13 | minor | R | The snapshot holds **28** entries, not 26. Lost list aliasing (`_LD2D`, `_BIN`) is unobservable by equality and recorded. The package text on the record branch is not edited |
| 14 | minor | D | Negative-corpus assertions check the exception type only. S1-b; to S1-D7 |
| 15 | minor | C | **SCR-15.** 16 `p_ready` facts of operands whose established domain includes ACC change from `not-applicable` to `unresolved` TS-1, `applies_when` ACC. E9 does not state whether a read leaves P-ready unchanged |
| 16 | minor | C | **SCR-16.** VEXP2.SUM `dst` and RECV.ANY `dst` `p_ready` become `unresolved` OD-3 / OD-4 |
| 17 | minor | C | **SCR-17.** VMASK `acc` effect `read-write` → `write` (§5.3 "Write −inf into acc per mask"). The domain stays OD-2, so the summary is unchanged |
| 18 | minor | C | **SCR-18.** `$defs.atom` states the evaluation point: the value the instruction executes with, which for a loop-variant field is the effective value at dispatch. A static reader treats every alternative as possible. Scratchpad atoms are static |
| 19 | minor | C | **SCR-19.** `region.dtype` is documented in `$defs.atom` as a descriptor-table value, not an instruction field |
| 20 | minor | C | **SCR-20.** The device namespace is documented: `acc_mode` is the accumulation format of §9 and E5. `k-max-fixed48` cites E5 as well as E6 |
| 21 | minor | C | **SCR-21.** GR-1 takes the §2.1 wording ("… undefined after the instruction"). **GR-6 is removed** from `general_rules`, because §2.1 and §6.3 do not state it. Its content stays in `description` as a modelling convention, explicitly not an ISA statement. The identifier GR-6 is retired and not reused |
| 22 | minor | C | **SCR-22.** LOOP depth: "Nesting depth at least 2", as §5.7 says |
| 23 | minor | C | **SCR-23.** VCVT `inplace-same-tile` becomes `unresolved` **OQ-2** (in-place qualifier with `dst ≠ src` not stated) |
| 24 | minor | C | **SCR-24.** VFILL `dram` becomes `unresolved` AT-7. The VFILL test now covers the whole record |
| 25 | edit. | C | **SCR-25.** 31 `dram: none` bases "§1, §5" → §8.6.4, the clause that defines DRAM accesses (for `LOAD.*` / `STORE.*`). Interpretive but specific; the reviewer named it as the closest clause |
| 26 | minor | C | **SCR-26.** TS-2, TS-3, TS-4 and OD-1 to OD-4 carry the note "Defined by this metadata (S1-c); no E9 record defines it". The TS-2 note no longer says the LOAD.3D attribute is stated |
| 27 | minor | C | **SCR-27.** M-7 becomes a `contradiction`, as the E9 decision record lists it. VTOPK `src.domain` becomes `contradictory` M-7, and the record `contradictory` |
| 28 | minor | C | **SCR-28.** Clause references, never values: `numerics` on VEXP2, VRCP, VLOG2, VSIGMOID (§5.3, §9), VEXP2.SUM (+E1), VROWSUM (E1), LOAD.* (§4, §9), STORE.* (§4), VCVT (§5.3, §6.3). **VROWMAX gets `element_semantics`, basis E6: the `+0 > −0` tie rule, an E9 omission** (owner MQ-4). `element_semantics` is limited to exact, clause-backed selection or copy rules (owner MQ-1). No approximation or accuracy figure enters. NPD-1 to NPD-6 stay as references in free text (they are profile decisions; SCP-5) |
| 29 | minor | C | **SCR-29.** `ISA_VERSION` in `semantics.py` is read from `isa_encoding.json`. A new spec-consistency test binds `specification_revision` to the specification's last "Specification revision" line. The versioning policy is stated in §4: newer-minor reading tolerates unknown members, **not** unknown enum values. The package-level `aix_isa.ISA_VERSION` (`__init__.py`) is left unchanged, because it feeds the generated views |
| 30 | minor | C | **SCR-30.** `read_export` validates the `encoding` member with `validate_encoding_source`, mapping any exception to `MetadataError` |
| 31 | edit. | C | **SCR-31.** The `check_version` docstring cites this record §4, which exists |
| 32 | edit. | R | The ambiguous "`README.md` ledger" reference is in the S1-c review package on the record branch. The ledger is `docs/isa-s1/README.md` §"Execution ledger" there. Not edited (that package is preserved) |
| 33 | edit. | C | **SCR-33.** The redundant second comprehension in `cross_check` is removed |
| 34 | minor | C | **SCR-34.** 23 read extents (`operand-valid` with no clause stating what is read) become `unresolved` **OQ-4**. The only read extents kept established are those a clause states: VROWMAX `src` ("over valid cols", §5.3) and the LOAD.IDX / STORE.IDX index entries and rows (§6.1) |
| 35 | minor | C | **SCR-35.** `completeness` is defined in the schema ("complete" means no unresolved or contradictory fact among those recorded, not fully specified). LOOP gets two `unresolved` `described` constraints, OQ-3 (`step = 0`; static `n = 0`), and becomes `partial` |

**Count:** 30 corrected, 3 recorded (RVF-11, RVF-13, RVF-32), 2 deferred to S1-D7 (RVF-12, RVF-14). The blocking
findings RVF-2, RVF-3 and RVF-4 are all corrected.

## 3. Schema compatibility review (0.1.0 → 0.2.0)

| Change | Compatibility | Why it is needed |
|---|---|---|
| `case.status` required | **breaking**: a 0.1.0 export with a status-less case is invalid under 0.2.0 | RVF-1 |
| closed vocabularies: new `*_value`, `*_fact` and `*_case` definitions for `effect`, `extent`, `valid_region`, `p_ready`, `dram.bytes` and `dram.scales` | **breaking**: an unknown value is now rejected | RVF-10 |
| descriptions (`case`, `atom`, `completeness`, `fault`, `access_summary`, `derived`) | none (documentation) | RVF-9, RVF-18 to RVF-20, RVF-35, RVF-3 |

Under the 0.x rule both breaking changes require a minor bump, so the schema moves to **0.2.0**
(`x-schema-version` and `SCHEMA_VERSION`). A 0.2.0 reader rejects 0.1.0 exports, and a 0.1.0 reader rejects 0.2.0
exports.
- **What is not changed:** the export envelope members, the predicate atoms, the constraint kinds and the
  requirement attributes. The validator keyword set is not extended; the new definitions use only supported
  keywords.
- **Who is affected:** no known consumer reads the draft export, because the export is `draft`. Any consumer must
  move to 0.2.0.

## 4. Versioning policy (stated; RVF-29, RVF-31)

- `schema_version` (semver):
  - **0.x.** Any minor change is breaking and is never read across. A patch is editorial and is read.
  - **From 1.0.** An older minor is read. A newer minor is read only with `allow_newer_minor`. That option tolerates
    unknown **members** and rejects unknown **enum values**. A new enum value therefore needs a reader update.
- `specification_revision` names the specification revision the facts describe. It must equal the specification's
  last "Specification revision" line (new test), and it changes only through the S1-c route.
- `isa_version` and `encoding_version` come from `isa_encoding.json`.

## 5. Updated dispositions of SC-1 to SC-10 (replacing the earlier proposals)

| # | Updated disposition |
|---|---|
| SC-1 | Status vocabulary kept. **Enforced for cases** (required by the schema, checked by `cross_check`, no default). Consumer rules SCP-1 and SCP-4 stated in the export (`semantics.description`). `not-applicable` is used only where the attribute does not exist for the operand (RVF-15, RVF-16 corrected) |
| SC-2 | No expression language and no runtime-state predicates. The atom domains are defined: encoded field, or `region.dtype` (descriptor value); operand scratchpad (static); device property named by a clause (`acc_mode`, E5). So is the evaluation point (the effective value for loop-variant fields). Cases are first-match. The derived summary is a stated union. A requirement the atoms cannot express fails closed with an `XP-` item |
| SC-3 | `described` constraints are documentary and non-executable. A `described` constraint carries `fault: null` unless its cited clause names the fault, and its statement does not exceed its clause (VCVT, LOOP corrected) |
| SC-4 | **Reviewer's disagreement adopted.** `derived.access_summary` stays derived, labelled as a may-summary of established domains by data effect, compared with the §1 and §2.2 permission tables. It is not an ordering classification. Any ordering classification would be a separate, separately labelled fact, which is not part of this revision |
| SC-5 | Policy as §4. Schema 0.2.0 for the breaking changes of §3. `specification_revision` is bound to the specification by a test. `isa_version` comes from the source |
| SC-6 | **Counting rule stated:** status-bearing objects inside `instructions`, cases included. Corrected counts are §6. Facts outside `instructions` (8 → 7 general rules, 13 fault classes, 9 qualifier facts) are counted separately. The counts are a description of the candidate, not evidence of correspondence. Correspondence rests on the corrections of §2 and on the non-author review of this revision |
| SC-7 | **Absence never means permission, in any record.** `complete` is defined as "no unresolved or contradictory fact among those recorded". Known gaps in formerly complete records have open items (LOOP OQ-3, SETBASE OQ-1) |
| SC-8 | Vocabularies closed in the schema (`p_ready_value`: `set`, `clear`, `not-applicable`). No E9 fact uses `clear`. TS-1 stays open, including for reads (RVF-15) |
| SC-9 | No metric, accuracy or profile member exists. `element_semantics` holds only exact, clause-backed rules (VNEG E9, VROWMAX tie E6). The SFU, row-sum, dequantization, quantization and conversion records reference their clauses through `numerics` (basis and note) without values |
| SC-10 | N = 0 and any other valid-region-derived quantity are not predicates. The constraint vocabulary already carries one valid-region-derived extent (`operand-extent`, `quantity: K`, E6), and the `row0` / `col0` atoms depend on loop increments at runtime (SCR-18). Both are recorded for S1-D11. The schema is not extended |

## 6. Expected results (preregistered)

**Tests: 162 collected, 162 passed.** That is the 142 of `64b5e7d`, of which 4 tests are retargeted and none removed,
plus 20 new items:

| Change | Items | Strength |
|---|---|---|
| `test_version_policy_for_the_draft_reader`: parameters move to the 0.2 line, plus an older-minor rejection case | 6 → 7 (+1) | same rule, one more case |
| `test_malformed_exports_are_rejected`: + open effect / extent / P-ready / DRAM vocabulary, case without status, invalid `encoding` member | 10 → 16 (+6) | additions |
| `test_cross_check_rejects_inconsistent_sources`: + case without status, constraint fault not in record, requirement fault not in record | 9 → 12 (+3) | additions |
| `test_nothing_about_vfill_is_established` | 1 | **strengthened**: the whole record, DRAM included |
| `test_contradictions_are_explicit_and_exactly_the_recorded_ones` | 1 | exact lists updated: + M-7, OQ-1; + SETBASE, VTOPK |
| `test_incomplete_addressing_is_preserved` | 1 | **strengthened**: bytes and extents of LOAD.2D, LOAD.3D and STORE.2D `unresolved` G-4 with no default |
| new in `test_s1c_semantics.py` | +9 | status on every case; summary label; consumer rules; no extent beyond its clause; no fault without a clause; LOAD.IDX scales; kind requirement on every VEC-capable operand; MMA `row0` not established by predicate; records with unspecified cases not complete |
| new in `test_s1c_spec_consistency.py` | +1 | `specification_revision` equals the specification's revision |

The count was obtained statically by parsing (§8), not by collection.

**Other expected outcomes:**
- `make check-gen` passes.
- The SHA-256 of `isa_encoding.json`, `aix_isa_pkg.sv` and `aix_isa.h` are unchanged, and `git diff 64b5e7d` of
  those three files is empty.
- `export-metadata` writes only `generated/draft/aix_isa_metadata.json`.
- `derived.access_summary` is identical to the E9 export: no queue gains or loses a scratchpad. The
  spec-consistency expectation `KNOWN_TABLE_BROADER` is unchanged.

**Status counts after correction** (rule as SC-6; E9: 320 / 86 / 8 / 69):

| established | unresolved | contradictory | not-applicable |
|---|---|---|---|
| 286 | 172 | 10 | 51 |

**Completeness after correction:** complete 6 (PUSH, POP, ENDLOOP, FINISH, SETSCALE, SETMASK); partial 26; contradictory
7 (LOAD.IDX, RECV.ANY, SEND, SETBASE, STORE.IDX, VMASK, VTOPK); encoded-undocumented 1 (VFILL).

## 7. Validation budget (owner authorization; at most one of each; after the review)

Order is fixed: the export must run first, because `test_export_is_deterministic_and_the_committed_draft_is_current`
compares the committed draft with a fresh export.

| # | Execution | Expected | Record |
|---|---|---|---|
| VB-1 | `python -m aix_isa export-metadata`, once | writes only the draft export; `git status` shows only that file changed | log, `git status`, new SHA-256 |
| VB-2 | `make test`, once | 162 passed | full log |
| VB-3 | `make check-gen`, once | exit 0 | full log |
| VB-4 | SHA-256 of `isa_encoding.json`, `aix_isa_pkg.sv`, `aix_isa.h`, and `git diff 64b5e7d --` of the three | the values of §6; empty diff | hash list |

**Rules.**
- No retry, and no change between the runs. The regenerated draft is committed as produced.
- A failure or any count other than 162 is recorded as the result. It is not corrected inside this budget.
- If VB-1 changes any other file, or VB-4 shows any change, the work stops and the discrepancy is reported.
- If the non-author review finds a blocking defect, the budget is not spent, and a revised preregistration is
  submitted instead.

## 8. Authoring aids used before the review (disclosed; none is evidence)

- **The two `apply_*.py` scripts.** They are data transformations of the two JSON sources. They import nothing from
  `aix_isa`.
- **A static lint**, an independent script outside the repository that imports nothing from `aix_isa`. It checked:
  - that every case has a status;
  - member vocabularies and member names;
  - that every established fact has a basis, and every unresolved or contradictory fact an open item;
  - that attributed faults are in the record's faults;
  - that open items are declared;
  - completeness;
  - forbidden policy terms;
  - a replica of the summary derivation, compared with the E9 export.

  It reported no finding.
- **`python -m py_compile`** on the three edited Python files (syntax only).
- **A static test count** by parsing the test files. The same counter gives the known 142 at `64b5e7d` when the S1-b
  files' data-driven parameters are taken from the review (57 + 26).

Not run: `make test`, `make check-gen`, `pytest`, `python -m aix_isa`, or any import of the package.

## 9. Not in this revision

- E10 to E13 facts; the E9-to-E13 migration (`isa-s1/implementation` `docs/isa-s1/migration/`), which is planned
  against this corrected baseline after its acceptance.
- PA and PZ grants, which are not metadata facts.
- E-S1D9 and E-RR.
- S1-b code changes (RVF-12, RVF-14 deferred).
- Schema expressiveness extensions (S1-D11).
- S1-d and S1-e.
- Merge to main; remote CI.
