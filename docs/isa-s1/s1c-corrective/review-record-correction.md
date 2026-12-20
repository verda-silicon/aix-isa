# Non-author review of the S1-c corrective revision against E9 (preregistered candidate `deacba0`)

## 1. Header

**Independence.** This review was carried out by a separate agent instance. It wrote none of S1-b, S1-c, the review
record of `6cbcb37`, or the corrective revision. It asked the authors nothing and edited nothing in the worktree or in
the repository. Limitation: the reviewer is of the same model family as the author. This is not human sign-off and not
independent-toolchain verification.

**Pins (all verified).**

| Item | Value | How verified |
|---|---|---|
| Candidate | `isa-s1/s1c-corrective-e9` = `origin/isa-s1/s1c-corrective-e9` = `deacba08810667a9b6cd26f9b78948ca77d14e9c` | `git rev-parse` |
| Base | `64b5e7dc3d90422b34edbf47ed4cb977540f7be4` | `git rev-parse` |
| Specification | `spec/aix-isa-v0.1.md` SHA-256 `20d0e3ed…77c6`, identical at `64b5e7d`, at `6783f6a` and in the worktree; `git diff 64b5e7d deacba0 -- spec` is empty | `shasum`, `git diff` |
| Review answered | `isa-s1/implementation:docs/isa-s1/s1c-review/review-record.md` SHA-256 `8fa663f84ec854582a375d839746eee42a6a264cb9abf28c358f4195ebc06def` (matches README `8fa663f8…6def`; identical at `6cbcb37`) | `shasum` |
| Candidate hashes | `isa_semantics.json` `2dd11467…62d7d0`, `metadata.schema.json` `60f686c7…10e505`, `semantics.py` `2581ac85…af84a3`, `test_s1c_semantics.py` `99d2500e…c629ae`, `test_s1c_spec_consistency.py` `5d701aca…b51a4dd` | all match README table |
| Unchanged files | `isa_encoding.json` `1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3`; `generated/aix_isa_pkg.sv` `31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0`; `generated/aix_isa.h` `d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc`; draft export still `e186642cfb56f49146ba2b7a864317d5fe48a18e22d61e4ea6de196a5133190a` (stale until VB-1) | `shasum`; `git diff --stat 64b5e7d deacba0 -- spec generated python/aix_isa/data/isa_encoding.json` empty |

**Basis.** v0.1.0-E9 only (the spec text above, including its §16 errata E1–E9). The E9 decision record
(`6783f6a:docs/review/E9-decision-record.md`) was used to check M-7. No E10–E13, PA-*, PZ-1, E-S1D9 or E-RR text was
used. A grep of every added line of the diff finds those names only in the README's own exclusion statements.

**Method.** Static reading, plus read-only `python3 -I` scripts that load the JSON files directly and import nothing
from `aix_isa`. Helper scripts are in this directory under `tools/`.
- `tools/check.py`: my own JSON-Schema-subset validator, a cross-check replica, status and completeness counts, an
  access-summary replica compared with the E9 export, and a replica of every data-dependent test assertion.
- `tools/count.py`: a static test count by AST.
- `tools/newest.py`: lists new or changed established facts.

**Replay of the authoring scripts.** I copied the `64b5e7d` versions of `isa_semantics.json` and
`metadata.schema.json` into `replay/`, and ran copies of `apply_corrections.py` and `apply_schema_changes.py` there.
Both outputs and the edit log are **byte-identical** to the committed `isa_semantics.json`, `metadata.schema.json` and
`applied-edits.tsv`. So every data and schema change in the diff is one of the script's asserted edits: there is no
unlogged edit.

Not run: `make`, `pytest`, `python -m aix_isa`, or any import of `aix_isa`.

---

## 2. Results by task

### Task 1: dispositions RVF-1 to RVF-35

Counts claimed in README §2 were verified against `applied-edits.tsv` and the data:
- SCR-2: 11 edits.
- SCR-5: 5.
- SCR-8: 31.
- SCR-15: 16.
- SCR-25: 31.
- SCR-34: 23.
- 187 edit lines in all.
- C 30, R 3, D 2.

| RVF | Disp. | Verdict | Evidence / remark |
|---|---|---|---|
| 1 | C | correct, complete | `$defs.case.required = [when, status]`. The 10 cases have a status; the 7 bases (§6.5, §5.4, §5.3/§6.3) are supported by §6.5 ("`VSCALE_ACC` and `STORE.2D` accept `wide`"), §5.4 `acc (+)=` and §6.3 "same storage". `cross_check` gains the rule at `semantics.py:132-133`; the defaults are removed at `:213` and `:227`. My validator: the E9 source has 10 errors against 0.2.0, the candidate 0 |
| 2 | C | correct | 11 extents → `{status: unresolved, open: [TS-2]}`; TS-2 is declared in each record |
| 3 | C | correct | LOAD.IDX/STORE.IDX `idx.requires[0].fault = null`; `LOAD.IDX.faults` without BAD_SHAPE; VCVT `row0-taller-destination.fault = null`; the only remaining BAD_SHAPE attributions are MMA* K (E6). RVF-3b: §10 added to 7 constraints; the review also named E6 for BAD_QUALIFIER, which is not added (CRV-19, editorial) |
| 4 | C | correct | `per-qualifier` with basis §4, §6.1, Appendix A matches f8.t (scale in descriptor, App. A), f4.r16 (scales in the 384-B entry, App. A, consistent with §6.1) and unscaled qualifiers (no scale bytes, per `dram_scales_value` description). M-6 cases unchanged |
| 5 | C | correct | LOAD.2D dst extent/valid_region, STORE.2D src extent, and both `dram.bytes` → G-4, with no default and no cases. Not an over-correction: §5.1/§5.2 leave row0/col0 unspecified at every value, and a destination offset would move the valid region |
| 6 | C | correct | MMA cases → XP-1 and MMA.MASKED → OQ-5. The `row0-addendum` constraint matches §5.4 line 184 verbatim (modulo backticks), with `fault: null` and `checkable: false` |
| 7 | C | correct | OQ-1 (contradiction): §5.7 `imm64` against §12 `s32 imm` and the 32-bit registers of §5 (line 135) and §7. Record → contradictory. See CRV-13 for a related, unraised observation on SETSCALE/SETMASK |
| 8 | C | correct (conservative) | 31 `kind-2d` requirements, unresolved TS-4 and conditional on `operand in [VEC]` where the domain is wider; my replica finds no VEC-capable established-domain operand without one. The TS-4 premise is arguable for `vec … per-row` operands (CRV-12) |
| 9 | C | correct | `$defs.access_summary.description`, the `derived` description and the `access_summary` docstring say "union … may-summary … not an ordering classification". The derivation is unchanged, and the summary is identical to E9 (Task 6) |
| 10 | C | correct, but the closure is partial | Six member vocabularies are closed. `domain`, `slots`, `element_semantics`, `fault_classes`, `qualifier_destinations` and `constraint.cases` still use the generic `fact`/`case`, whose `default` is the open `value` (CRV-12). The README §3 claim is limited to the six members and is accurate |
| 11 | R | acceptable as a record; incomplete | The limitation is stated in README §2 only. It omits that the descriptor layout is checked on corpus case 0 only (`test_s1b_source.py:86-98`) (CRV-10) |
| 12 | D | acceptable deferral; the destination is mis-scoped | S1-D7 is defined as "tighten the Python decoder's acceptance of malformed streams" (`isa-s1/implementation:docs/isa-s1/README.md:57`). `source.py` validation is outside that text (CRV-9). `read_export` does catch the exception types (`semantics.py:318-321`) |
| 13 | R | correct | 28 entries; aliasing recorded |
| 14 | D | acceptable; same scope remark as RVF-12 | CRV-9 |
| 15 | C | correct data; item text not updated | 16 read operands → TS-1 `applies_when: [operand_in ACC]`. The TS-1 title and note still speak only of clearing by a later write (CRV-4). The same misuse remains for `valid_region` (CRV-2) |
| 16 | C | correct | VEXP2.SUM dst → OD-3; RECV.ANY dst → OD-4 |
| 17 | C | correct | VMASK acc `write`; the domain is OD-2, so the summary is unchanged |
| 18 | C | correct | The `$defs.atom` description defines the evaluation point (the effective value at dispatch, §12 line 534, §5.7). CRV-18 is editorial on the tile-reference claim |
| 19 | C | correct | `region.dtype` is documented as a descriptor value |
| 20 | C | correct | `acc_mode` is named in §9 itself (`acc_mode="f32"` / `"fixed48"`) and in E5; `k-max-fixed48` basis is E5, E6 |
| 21 | C | correct | GR-1 is the §2.1 wording verbatim. GR-6 is removed; its content is in `description`, labelled "Modelling convention (not an ISA statement)". GR-7 and GR-8 are not renumbered |
| 22 | C | correct | "Nesting depth at least 2" |
| 23 | C | correct | `inplace-same-tile` → unresolved OQ-2; basis removed |
| 24 | C | correct | VFILL dram → unresolved AT-7; `class: "none"` remains because the schema requires it. The consumer rule "assert nothing, whatever values they hold" covers it |
| 25 | C | acceptable, interpretive | §8.6.4 defines accessed bytes for LOAD.*/STORE.* only. "none" for the other 31 records rests on the converse reading (CRV-14) |
| 26 | C | partly | Self-definition notes are added. The LOAD.3D inconsistency is removed, but the TS-2 note still claims that the attribute is stated for "VCVT in place (§6.3)", which it is not (CRV-3) |
| 27 | C | correct | M-7 → contradiction, as `E9-decision-record.md:45-55` lists it ("Each appears … as `contradictory` or `unresolved`, never as an established fact"). VTOPK src domain → contradictory. Not an over-correction, given that record |
| 28 | C | correct; one note overstates | Numerics references only, no values. VROWMAX `element_semantics` (E6, §16 line 569: "`VROWMAX` uses the `+0 > −0` tie rule") is exact. The STORE note overstates §4 (CRV-5). The "E9 omission" wording is ambiguous (CRV-17) |
| 29 | C | correct | `ISA_VERSION` comes from the source (`semantics.py:28`); the new spec-binding test; the policy is stated |
| 30 | C | correct; one policy side effect | CRV-11 |
| 31 | C | correct | The docstring cites README §4, which exists on the branch |
| 32 | R | correct | |
| 33 | C | correct | The two comprehensions are equivalent (the second was a subset) |
| 34 | C | correct | 23 read extents → OQ-4. Kept established: VROWMAX src ("over valid cols", §5.3 line 162), the LOAD.IDX/STORE.IDX index entries (§6.1) and VNEG (E9). VROWSUM ("Per-row sum.") is correctly not kept |
| 35 | C | correct | `completeness` is defined; LOOP has OQ-3 constraints and is now partial. The predicates are imprecise (CRV-8) |

New `unresolved` and `contradictory` facts:
- Every one cites an item that exists, and the item's kind matches the status. My replica shows that no contradictory
  fact cites a non-contradiction item, and the reverse.
- Every item is used by at least one fact, and every record's `open` is exactly the set of items it uses: no
  undeclared item and no declared-but-unused item.
- OQ-1 to OQ-5 and XP-1 are well-founded against E9.
- No collision with these identifiers on any branch of the aix-isa repository. The other seven repositories were not
  checked.

### Task 2: new established facts and statements

I enumerated every established fact that is new or changed against `64b5e7d` (`tools/newest.py`):

| New or changed established item | Check against E9 | Result |
|---|---|---|
| 10 case statuses (+7 bases) | §5.4, §6.5, §5.3/§6.3 | supported |
| MMA `row0-addendum` (described, §5.4) | §5.4 line 184 | verbatim |
| VROWMAX `element_semantics` "+0 > −0 tie: a tie between +0 and −0 gives +0" (E6) | §16 E6 | exact consequence; no NaN claim added. Correct not to extend it to VMAX |
| `k-max-fixed48` basis + E5 | E5 defines `acc_mode` | supported |
| `dram: none` basis §8.6.4 (31 records) | §8.6.4 | interpretive (CRV-14) |
| `edge-legal`/`qualifier-*` basis + §10 | §10 table: BAD_EDGE / BAD_QUALIFIER (decode) | supported |
| LOAD.IDX `scales` default `per-qualifier` | §4, §6.1, App. A | supported |
| STORE.IDX `idx` kind-row basis + §5.1 | §5.2 "same index semantics as LOAD.IDX"; §5.1 "i32 row tile" | supported |
| GR-1 wording | §2.1 line 64 | verbatim |
| Numerics references: SFU (§5.3, §9) | §5.3 line 175, §9 line 415 | supported. On VRCP/VLOG2/VSIGMOID the note's "VEXP2 rules" is out of place (editorial, in CRV-5) |
| Numerics: VEXP2.SUM (§5.3, §9, E1); VROWSUM (E1) | E1 names `VROWSUM` / `VEXP2.SUM` | supported |
| Numerics: LOAD.* (§4, §9) | §4 rules, §9 "Dequant" | supported |
| Numerics: STORE.* (§4) "Conversion on store, quantization included, is given by §4" | §4 gives only the f4.r16 egress quantization (RNE, per-16-channel scale) and the supported qualifiers; no ACC/VEC FP32 → BF16 store rounding is stated | overstated (CRV-5) |
| Numerics: VCVT (§5.3, §6.3) | §6.3 "BF16 rounding of each FP32 element" | supported as a reference |
| Open-item notes (TS-2, TS-4, M-7, OQ-*, XP-1) | see Task 1 | TS-2 note inaccurate (CRV-3); TS-1 not updated (CRV-4) |
| `description` consumer rules (1)–(3) | owner direction CP-1 | correct, but `not-applicable` is undefined (CRV-2) |
| `extent_value` term definitions (new) | §6.1 | `index-rows` does not describe the LOAD.IDX dst extent (CRV-6) |
| Atom description | §5.7, §12 | correct; editorial CRV-18 |

### Task 3: schema 0.1.0 → 0.2.0

- **Versioning.** `x-schema-version` and `SCHEMA_VERSION` are both `0.2.0`, which is correct for two breaking changes
  under the 0.x rule. The version test was moved in the same direction.
- **Predicate language not expanded.** The replay shows the only schema edits are those of
  `apply_schema_changes.py`. The `atom` anyOf alternatives, the `when`, constraint `kind` enum, `quantity` and
  requirement `attribute` are unchanged apart from descriptions. The new `*_value` / `*_case` / `*_fact` definitions
  only narrow existing members.
- **Every datum validates.** My own validator, written from JSON Schema semantics and not from `schema_validate`,
  gives 0 errors for `isa_semantics.json` against `$defs.semantics`. The 64b5e7d source gives 10 errors, the
  status-less cases, which confirms the breaking change.
- **Keyword support.** Keywords used in the schema: `$defs $id $ref $schema additionalProperties anyOf const
  description enum items minItems minimum pattern properties required title type x-schema-version`. All are in
  `SUPPORTED_KEYWORDS` (`semantics.py:48-49`).
- **No sibling keywords next to `$ref`.** `schema_validate` ignores siblings of `$ref`, and none are present, so no
  constraint is silently dropped.
- **Enum handling.** The enum-only definitions (for example `effect_value`) carry no `type`. That is fine: the enum
  check is type-exact (`:79`).
- Serialization changed from a literal `§` to `\u00a7` (CRV-15, editorial; semantically identical).

### Task 4: `semantics.py`

- **`cross_check` additions** (`:132-133`, `:179-182`): correct.
  - Every dict with `when` is a case, a requirement or a constraint. Requirements and constraints always carry
    `status` (schema-required), so the new rule has no false positives on the data. My replica gives 0 findings.
  - `c["fault"]` and `q["fault"]` are schema-required, so the attributed-fault check is safe.
- **Default-to-established removed** (`:213`, `:227`): `c["status"]` would raise KeyError only if `cross_check` and
  the schema were bypassed. `load_semantics_source` validates the schema first, then runs `cross_check`.
- **`read_export`** (`:318-321`): `validate_encoding_source` on the round-tripped encoding passes for a genuine
  export. It checks key sets, not order, and `sort_keys` reorders only dicts. The caught types cover every raise path
  I found in `source.py:81-133`: `bytes.fromhex` → ValueError, `.startswith` on a non-string → AttributeError,
  unhashable `in` → TypeError, missing keys → KeyError. Side effect: CRV-11.
- **`ISA_VERSION`** (`:28`): reads and validates the encoding source at import. `encoding.py:35-41` already does that
  at import, so there is no new failure mode and no circular import (`source` imports only the standard library).
  `aix_isa/__init__.py:15` still hard-codes `"0.1.0"`; this is disclosed.
- **Import-time hazards:** none found.
- **Pycache.** `python/aix_isa/__pycache__/semantics.cpython-311.pyc` and two `tests/__pycache__` files exist. They are
  consistent with the disclosed `py_compile`: no pytest-tagged pycs and no `.pytest_cache`. They are git-ignored and
  harmless.

### Task 5: tests

**(a) No weakening.** Every old assertion is kept or replaced by a stricter one:
- **VFILL.** The status subset now applies to the whole record, not to the operands only, plus an exact DRAM
  equality.
- **Contradictions.** Still exact list equality, updated to the data.
- **Addressing.** The old test asserted only that LOAD.3D bytes are unresolved and that the row0/col0 byte cases are
  unresolved. The new test asserts G-4 with no default and no cases for the bytes of all three instructions, plus the
  extents and valid regions.
- **Version policy.** The same rule, shifted to the 0.2 line, with one more case (an older minor).
- **Unchanged.** The envelope test (including `"v0.1.0-E9"` and `isa_version == "0.1.0"`), `test_tile_state_effects…`
  and the policy-terms test.
- **Nothing removed.** No test is removed, and no other test file is changed.

**(b) Count.** By AST:
- `test_s1c_semantics.py`: 36 → 55.
- `test_s1c_spec_consistency.py`: 9 → 10.
- Unchanged files: 97 (14 + 57 + 26, from the review).
- Total: 97 + 55 + 10 = **162**, which agrees with README §6, including the per-row breakdown (+1, +6, +3, +9, +1).

**(c) Predicted outcome against the committed data, assuming VB-1 regenerates the draft first.** I predict all 162
pass.
- **Data-dependent assertions.** I re-implemented every data-dependent assertion in `tools/check.py`, and all are
  true:
  - VFILL, contradictions, addressing and tile-state;
  - status on cases, the summary label and the consumer rules;
  - the exact established-extent set (5 entries) and the BAD_SHAPE set (6 entries);
  - LOAD.IDX scales, the kind requirement, MMA row0 and the complete set.
- **Mutation targets.** Each mutation target exists and fails for the intended reason:
  - `bad_encoding_member` is caught only by the new `validate_encoding_source` call, because the schema's `encoding`
    does not check `format`;
  - `constraint_fault_not_in_record`: VCVT `faults == []`;
  - `requirement_fault_not_in_record`: STORE.IDX `operands[1]` is `idx`, and BAD_SHAPE is not in its faults.
- **Version policy.** Traced through `check_version`: all 7 cases give the expected result.
- **Specification revision.** The new regex finds `v0.1.0-E8` and `v0.1.0-E9` (lines 5 and 7); the last equals
  `specification_revision`.
- **Policy terms.** None appear in the semantics or encoding text.
- **Export currency.** `test_export_is_deterministic_and_the_committed_draft_is_current` passes only if VB-1 runs the
  checked-out package. That depends on the invocation (CRV-1).

### Task 6: spec consistency

My replica of `access_summary` on the candidate equals `derived.access_summary` of the E9 export
`e186642c…` exactly:
- the six queues;
- reads and writes;
- the scratchpad order.

So `KNOWN_TABLE_BROADER = {("VEC", "STATE", "read")}` and the "no contradiction" expectations of both table tests still
hold. VTOPK src (ACC) and VMASK acc changes do not alter the VEC row, because VROWMAX/VROWSUM/VCVT/VSEL etc. still read
ACC.

### Task 7: SC-1 to SC-10

See §4.

---

## 3. Findings

Severity scale: **blocking** (an unsupported or wrong established fact, or a defect that invalidates the
preregistered validation) · **significant** · **minor** · **editorial**.

**CRV-1 (significant; pre-run condition). The VB-1 invocation is not pinned.**
- **What is wrong:** README §7 VB-1 says `python -m aix_isa export-metadata`. The package lives under `python/`.
  - The Makefile supplies `PYTHONPATH := python` for `make test` and `make check-gen` only.
  - `pyproject.toml` supplies `pythonpath` for pytest only.
  - The local interpreter (`/Users/kevinli/miniconda3/bin/python`, 3.11.4) has no installed `aix_isa`.
- **Consequence:** run as written from the worktree root, VB-1 would fail with ModuleNotFoundError. Under "no retry"
  that would spend the budget. Run against some other importable `aix_isa`, it would export the wrong sources.
- **Fix:** preregister the exact command line before VB-1 (cwd = worktree root;
  `PYTHONPATH=python python3 -m aix_isa export-metadata`) and record `python3 --version`. This is a record amendment;
  no candidate artifact changes.

**CRV-2 (significant). `not-applicable` is undefined for consumers and used inconsistently.**
- **What is wrong:**
  - Consumer rule (1) (`isa_semantics.json` `description`) says what established, unresolved and contradictory facts
    mean, but not `not-applicable`. The `$defs.status` enum has no description.
  - SCR-15 moved P-ready of 16 ACC-capable **read** operands from `not-applicable` to TS-1, because the attribute exists.
  - `state.valid_region` of **30 read operands** stays `not-applicable` (`tools/check.py` output: `('vr',
    'not-applicable', 'read'): 30`). Every tile has a valid region (§2.1), so this is the RVF-15 misuse ("no effect")
    for the other attribute. It asserts a tile-state non-effect that no E9 clause states.
- **Consequence:**
  - The updated SC-1 claim, "`not-applicable` is used only where the attribute does not exist for the operand", is
    untrue for those 30 facts.
  - The vocabulary also has two encodings of the idea: the status `not-applicable` and the P-ready **value**
    `not-applicable` (VCVT dst default).
- **Severity:** not blocking. No established fact and no derived view is affected.
- **Fix:** either define the status in the consumer rules and schema (for example "the instruction does not name this
  attribute for the operand; asserts nothing"), or fail closed as for P-ready. If a data change is wanted, it must be
  made **before** the budget is spent.

**CRV-3 (minor). TS-2 note still inaccurate (RVF-26 recurrence).**
- **Location:** `open_items.TS-2.note`.
- **What is wrong:** the note says the valid-region attribute is stated for "VCVT in place (§6.3)". §6.3 states the
  P-ready attribute and the destruction of the FP32 values, not the valid region. The data keeps
  `VCVT.dst.state.valid_region` unresolved TS-2, so note and data disagree.

**CRV-4 (minor). TS-1 is now used for reads but still describes only clearing by a write.**
- **What is wrong:** TS-1's title ("When the P-ready attribute of an ACC tile is cleared") and note ("no clause states
  that a later write clears it") were not extended to the 16 read operands of SCR-15. SC-8 says "TS-1 stays open,
  including for reads", but the item does not say so.

**CRV-5 (minor). STORE numerics note overstates §4.**
- **Location:** STORE.2D and STORE.IDX `numerics.note`.
- **What is wrong:** "Conversion on store, quantization included, is given by §4." §4 gives the store qualifiers and
  the f4.r16 egress quantization (RNE). It does not state how an FP32 ACC/VEC value is converted to `bf16` on store.
  Suggested wording: "…the qualifiers and the f4.r16 quantization are given by §4; nothing more is represented."
- **Editorial, same correction:** the SFU note on VRCP, VLOG2 and VSIGMOID mentions "the VEXP2 rules".

**CRV-6 (minor). The `index-rows` definition does not fit the LOAD.IDX destination.**
- **Location:** `$defs.extent_value.description`, applied to `LOAD.IDX.dst.extent`.
- **What is wrong:** the definition says "the rows selected by the index operand (§6.1)". That describes DRAM rows
  (it fits `dram.bytes`). §6.1 writes dst rows `0..nrows-1`, columns `[0, cols_valid)`, zero-fills skipped rows, and
  leaves rows `nrows..T_M-1` undefined. The new definition makes the existing established dst fact imprecise.

**CRV-7 (minor). VCVT `row0` case is established beyond §5.3's scope.**
- **Location:** `VCVT.dst.extent.cases[0]`.
- **What is wrong:** `row0 ≠ 0 → rows-at-row0` is established for every destination. §5.3 gives `row0` only for "a
  taller STATE/ACC tile" and states nothing for INP/WGT, or for the in-place form, where dst = src is an ACC tile.
- **Consequence:** this is the pattern SCR-6 failed closed for MMA. The fact predates this revision (SRV-3 row 57
  judged it OK); this reviewer disagrees with that judgement and recommends conditioning or fail-closed. It does not
  affect the summary.

**CRV-8 (minor). LOOP OQ-3 predicates do not name the form.**
- **Location:** `LOOP.constraints` `step-zero` and `static-count-zero`.
- **What is wrong:** they use `step eq 0` and `n eq 0`. `step` exists only in the register form and `n` only in the
  static form (`isa_encoding.json` `field_specs.LOOP` opt `loop_r`/`loop_n`), and an atom on an absent field has no
  stated meaning.
- **Fix:** add `{"field": "r", "present": true}` or `false`. The constraints are documentary and unresolved, so the
  impact is low.

**CRV-9 (minor). RVF-12 and RVF-14 are deferred to an item whose recorded scope does not cover them.**
- **What is wrong:** S1-D7 is "tighten the Python decoder's acceptance of malformed streams before S1-e"
  (`isa-s1/implementation:docs/isa-s1/README.md:57`). README §2 widens it to "decoder and source tightening" without
  recording that change where S1-D7 is defined.
- **Fix:** record the scope or name a destination.

**CRV-10 (minor). The RVF-11 recorded limitation is incomplete and not consumer-visible.**
- **What is wrong:** it omits that the descriptor layout is checked on corpus case 0 only (`test_s1b_source.py:86-98`).
  The limit is stated only in README §2. The encoding source's own `description` ("Normative within its scope") is
  unchanged, which is necessary to keep the hash.
- **Fix:** carry the limit into the S1-D8 decision record.

**CRV-11 (minor). The strict `encoding` validation contradicts the newer-minor policy.**
- **What is wrong:** `read_export` validates `encoding` with `validate_encoding_source`, whose `_keys` rejects unknown
  members. Under `allow_newer_minor` (from 1.0), an export whose encoding member gained a key would be rejected, but
  README §4 says unknown members are tolerated.
- **Also:** the envelope `isa_version` / `encoding_version` are not checked against the embedded encoding member.
- **Impact:** none at 0.x; it should be stated or fixed before 1.0.

**CRV-12 (minor). Partial closure and unstated limits.**
1. `element_semantics` is the generic `fact` with a free `statement`. The MQ-1 restriction (exact, clause-backed
   selection or copy rules only) appears in README §2 and §5 only: not in the schema, the export or a test.
2. `domain`, `slots` and generic `case.default` remain the open `value`.
3. The TS-4 premise ("operand text does not name a kind") is arguable for `vec ∈ VEC per-row` (§5.3), read with §2.2
   ("A 2-D VEC tile … holds per-row vectors"). Fail-closed is conservative and acceptable, but the note's premise
   should be qualified.

**CRV-13 (minor; outside the RVF set). SETSCALE and SETMASK immediates.**
- **What is wrong:** §12's table gives `SETSCALE` / `SETBASE` / `SETMASK` an `s32 imm`. §12's prose says "Immediates
  are IEEE binary32", and SETSCALE carries a softmax scale (§5.7).
- **Consequence:** this may be a further prose/encoding question. SETSCALE and SETMASK stay `complete`, which is
  correct under the new definition because neither records the immediate. It is recorded for the owner, not as a
  defect of this revision.

**CRV-14 (minor). The §8.6.4 basis for `dram: none` is interpretive.**
- **What is wrong:** §8.6.4 says that a LOAD.*/STORE.* instance accesses DRAM bytes. It does not say that other
  instructions access none. §3 (DRAM operands are region descriptors) is the complementary clause and could be added.
  The README discloses the interpretation.
- **Pre-existing, context:** SEND/RECV/RECV.ANY `dram: none` (§5.5, §8.6.6), while §5.5 says that v1 emulates the link
  through DRAM. Their note explains it.

**CRV-15 (editorial). The schema script's docstring describes the format wrongly.**
- **What is wrong:** `apply_schema_changes.py` says serialization "keeps the file's format (… ASCII escapes …)". The
  0.1.0 file contained a literal UTF-8 `§`, and the 0.2.0 file escapes it (`\u00a7`). Semantically identical.

**CRV-16 (editorial). VB-4 expected values are not preregistered in full.**
- **What is wrong:** VB-4 expects "the values of §6", but §6 lists no hashes. The README header gives only truncated
  prefixes.
- **Fix:** preregister the full values given in §1 of this record.

**CRV-17 (editorial). "E9 omission" wording.**
- **Location:** README RVF-28, `applied-edits.tsv` and the script log.
- **What is wrong:** "an E9 omission" can be read as an omission of the E9 specification. E6 is part of the E9 text
  (§16). It is an omission of the E9-basis S1-c metadata, which is the owner's MQ-4 meaning.

**CRV-18 (editorial). The atom description's tile-reference claim has no cited basis.**
- **What is wrong:** "the scratchpad code of a tile reference, which no loop increment changes" follows from §5.7's
  list of variant fields (tile slot). But §12 encodes kind 0 ("add to the field") with tile-reference field ids, and
  the meaning of that combination is unstated.
- **Fix:** cite §5.7 for the claim.

**CRV-19 (editorial). RVF-3b names §10 only.**
- **What is wrong:** the review named "§10 and E6" for BAD_QUALIFIER. Only §10 was added. Adequate, but not as the
  review suggested.

**Counts:** blocking 0 · significant 2 (CRV-1, CRV-2) · minor 12 (CRV-3 to CRV-14) · editorial 5 (CRV-15 to CRV-19).

---

## 4. Verdicts on the updated SC-1 to SC-10 (README §5)

| # | Verdict | Reason |
|---|---|---|
| SC-1 | **AMEND** | Enforcement for cases is verified (schema, `cross_check`, no default). However, "`not-applicable` is used only where the attribute does not exist" is untrue for 30 read-operand `valid_region` facts, and the consumer rules do not define `not-applicable` (CRV-2) |
| SC-2 | **AGREE** | The atom domains, the evaluation point, first-match and the stated union are verified in `$defs.atom`, `$defs.case` and `$defs.access_summary`. XP-1 fails closed. Editorial CRV-18 |
| SC-3 | **AGREE** | Every `described` constraint is checked. Only `valid-bounds-match` carries a fault (VALID_MISMATCH), and §8.4 names it. The VCVT and LOOP statements are corrected; the LOOP predicate precision is CRV-8 |
| SC-4 | **AGREE** | The label matches the derivation; no ordering classification is introduced |
| SC-5 | **AMEND** (minor) | The policy, 0.2.0, the spec-binding test and the source `isa_version` are verified. The strict encoding validation contradicts "tolerates unknown members" for the newer-minor path, and the envelope/encoding version consistency is unchecked (CRV-11) |
| SC-6 | **AGREE** | Counts reproduced exactly: 286 / 172 / 10 / 51. Outside `instructions`: 7 general rules, 13 fault classes (12 established + 1 contradictory) and 9 qualifier facts. The completeness classes are 6 / 26 / 7 / 1 with the named members |
| SC-7 | **AGREE** | Consumer rule (2) and the `completeness` description state it for every record. LOOP (OQ-3) and SETBASE (OQ-1) are no longer complete. The SETSCALE/SETMASK observation is CRV-13 |
| SC-8 | **AMEND** (minor) | `p_ready_value` is closed and `clear` is unused (verified). TS-1 does not yet say that it covers reads (CRV-4) |
| SC-9 | **AMEND** (minor) | No metric, accuracy or profile member exists. Clause references are added. The STORE note overstates §4 (CRV-5), and the MQ-1 limit on `element_semantics` is not stated consumer-side (CRV-12) |
| SC-10 | **AGREE** | No valid-region-derived predicate is added. The K constraint and the runtime-dependent row0/col0 atoms are recorded for S1-D11 |

---

## 5. Gate decision (README §7)

**Yes: the preregistered validation may proceed, on one pre-run condition.** No blocking defect was found:
- every new or changed established fact is supported by E9;
- the three blocking review findings are corrected;
- the schema validates the data;
- the code changes are correct;
- no test is weakened;
- the static count is 162;
- the derived summary equals the E9 export.

**Pre-run condition (CRV-1).** Before VB-1, amend the preregistration with:
- the exact VB-1 command line, cwd and interpreter (`PYTHONPATH=python python3 -m aix_isa export-metadata` from the
  worktree root);
- the full VB-4 hashes (CRV-16).

Neither changes a candidate artifact.

**Predicted results.**
- VB-1 writes only `generated/draft/aix_isa_metadata.json`.
- VB-2: 162 passed.
- VB-3: exit 0.
- VB-4: hashes as in §1 and an empty diff.

**Owner's choice on CRV-2 to CRV-14.** None of them blocks. If the owner wants any of them corrected **in the data**
(CRV-2, CRV-3, CRV-4, CRV-5, CRV-6, CRV-7 and CRV-8 would change `isa_semantics.json` or the schema), the corrections
must be made, preregistered and re-reviewed **before** the budget is spent. A later data change would make the
validated candidate differ from the accepted one. Otherwise they can be recorded as accepted limitations or carried
into the E13 migration plan.

---

## 6. What I did not check

- **Execution.** Nothing was executed. Pass predictions rest on static reading and replicas; pytest collection was not
  observed, so plugins, conftest effects (none exist) and the environment's pytest and numpy versions are not
  verified.
- **Unchanged files.** The S1-b test files (`test_s1b_*`, `test_encoding/model/generate`) were not re-read beyond
  confirming that they are unchanged and do not import `semantics`. Their 97 items come from the earlier review.
- **Other repositories.** Identifier collisions were checked only across the branches of aix-isa, not the other seven
  repositories.
- **Generated views.** Verified by hash only; their content was not re-derived.
- **Previously reviewed facts.** Established facts that this revision did not touch were not re-reviewed, except where
  noted (CRV-7, CRV-13, CRV-14). I rely on SRV-3 of the earlier review for them.
- **Interpretation.** Clause judgements are my reading of the E9 text, in particular CRV-2, CRV-6, CRV-7 and CRV-14.
- **Helper files.** For read-only analysis I created these, all in this directory:
  - `tools/` (scripts, and `git show` extracts of the `64b5e7d` sources and tests);
  - `replay/` (the replay of the authoring scripts on `64b5e7d` copies).

  Nothing was written to the worktree or to the repository.
