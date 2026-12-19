# Metadata migration plan: specification revision v0.1.0-E9 to v0.1.0-E13

**Status. Plan for review; nothing implemented.** The ISA owner selected option 2 of `../application/application-record.md`
§5: the metadata is migrated separately, after S1-c acceptance. **Implementation is conditional on S1-c acceptance**
and on the owner's approval of this plan and of the validation budget in §7. No file under `python/`, `generated/`,
`tests/` or `spec/` was changed to prepare it, and nothing was executed for it.

- **From.** `python/aix_isa/data/isa_semantics.json` at SHA-256 `505fca52…3ed062`, `specification_revision:
  "v0.1.0-E9"`, schema `0.1.0` at SHA-256 `385eb618…4899` (`64b5e7d`; unchanged at `a5ba351`).
- **To.** The same records describing v0.1.0-E13 (E10 `6371210`, E11 `fd9dd86`, E12 `ec0aca6`, E13 `d82792a`), as
  accepted in this round.
- **Not in scope.** E-S1D9 and E-RR, which are not applied. Proposals, the pinned authorizations (PA-1, PA-2, PA-3,
  PA-5, PZ-1) and profile requirements (NC-7, NC-8, reduction association, SFU behaviour on arbitrary binary32
  inputs) are not specification text, so **none of them can be a metadata basis** (SC-6). The encoding, `isa_encoding.json`,
  the codec, the decoder and the generated SV/C views do not change.

## 1. Rules the plan follows

| # | Rule | Source |
|---|---|---|
| MR-1 | A fact moves to `established` only with an applied clause as its basis (`§n`, `E10` to `E13`). The basis pattern of the schema already admits them | SC-6; schema `$defs.basis` |
| MR-2 | **Encoded-field predicates** (atoms over instruction fields, operand scratchpads, or a device parameter compared with a constant) are used where the clause conditions on them | SC-2 |
| MR-3 | **Runtime-state conditions** (a valid region, a quantity derived from it, a stream property, the intent of a program) are never written as predicates. Where an applied clause depends on one, the record carries a `described` constraint (`checkable: false`) citing the clause, or a `note` | SCP-3, SC-10 |
| MR-4 | **No new capability.** No atom kind, status, enum member, constraint kind or quantity is added. Where the schema cannot say something, the plan records a limitation (§5) for S1-D11 | owner direction |
| MR-5 | Numerical realization is referenced by clause and never represented: no threshold, metric, ulp count or tolerance enters the data | SCP-5, SC-9 |
| MR-6 | Data effect, metadata (state) effect and ordering classification stay three facts. `effect` keeps its E9 meaning (a data effect over the domain; see §8) | SCP-2, E13 |
| MR-7 | A fact that the applied errata leave open stays `unresolved` with an open item that exists | SC-1, SRV-4 |

## 2. Predicate classes

| Class | Expressible with the 0.1.0 vocabulary? | Facts in this migration |
|---|---|---|
| **A. Encoded field** (`field eq/ne/present`, `operand in`, `operand_in`) | **yes** | `VFILL` `rows_valid = 0`, `cols_valid = 0` (E12, out of domain); `VFILL` `dst` scratchpad (E12); `MMA` `accumulate`, `wide`, `row0` (existing); `VEXP2` fused `vec` present (existing) |
| **B. Device parameter against a constant** (`device eq`) | yes, for an equality with a constant | none new (existing `acc_mode = fixed48`) |
| **C. Field against a device parameter** (`le-device` constraint) | **yes, as a constraint**, not as an atom | `VFILL` `rows_valid ≤ T_M`; `cols_valid ≤ T_N` (ACC) or `≤ T_V` (VEC) (E12, illegal beyond) |
| **D. Device parameter against a device parameter** | **no** | `MMA.T` scope `T_K = T_N` (E11 item 1) |
| **E. Per-slot device property** | **no** (slot kind is fixed per slot by the device descriptor, GR-2; no atom maps a slot index to its kind) | `VFILL` into a VEC row tile (E12, out of domain) |
| **F. Runtime valid region, or a quantity derived from it** | **no**, by rule (SCP-3) | `MMA` family N = 0 (E11); M = 0 (E11 exclusion); a `LOAD.*` that sets an empty valid region (E13) |
| **G. Stream property** | **no**, and not per instruction (GR-8) | cross-queue tile write-write conflict (E13 obligation 5) |
| **H. Program intent** | **no** | `VFILL` "meant as INT32 elements" (E12, out of domain) |

Classes D to H are recorded as `described` facts, notes or general rules (MR-3). None is approximated by a class A
predicate.

## 3. Changed facts, by erratum

Paths are JSON paths in `isa_semantics.json`. "New" means the member does not exist at E9.

### 3.1 E10: SFU semantics, signed zero, NaN

| # | Path | E9 | E13 (proposed) | Class |
|---|---|---|---|---|
| MG-E10-1 | `instructions.{VEXP2, VRCP, VLOG2, VSIGMOID}.numerics` (new) | absent | `{basis: ["§9", "§9.1", "E10"], note: "Accuracy (A2, reference R1), the VEXP2 cutoff and the special values are given by §9 and §9.1 and are not represented as data. In the fused forms of VEXP2 the rounding of the subtraction is not specified (E10)."}` (`VLOG2` and `VSIGMOID` omit §9.1: no row names them) | reference only (MR-5) |
| MG-E10-2 | `instructions.VEXP2.SUM.numerics` (new) | absent | `{basis: ["§9", "§9.1", "E10"], note: "… The values the fused row sum adds and the rounding of the fused subtraction are not specified (E10 defers them)."}` | reference only |
| MG-E10-3 | `instructions.VMAX.element_semantics` (new) | absent | `established`, basis `["§5.3", "E10"]`, statement, following the §5.3 row: "Elementwise max(src, vec[r]) or max(src, imm). If either operand is a NaN the result is a NaN (§9 NaN results; N1). Otherwise the larger operand, ordered as for VROWMAX; +0 and −0 give +0, two −0 give −0 (Z1)." | exact selection rule (see MQ-1) |
| MG-E10-4 | `instructions.VROWMAX.element_semantics` (new) | absent | `established`, basis `["§5.3", "E6", "E10"]`, statement following the E13 §5.3 row: "Per-row max over the valid columns. For non-NaN elements the largest element, −∞ below and +∞ above every finite value; +0 and −0 give +0 (E6); a row of −0 only gives −0. If any element is a NaN the result is a NaN (§9 NaN results; N1)." The E9 row said only "Per-row max over valid cols"; the +0 tie was then in E6 and had no metadata fact at E9 (MQ-4) | exact selection rule |
| MG-E10-5 | `instructions.{VEXP2, VRCP, VLOG2, VSIGMOID, VEXP2.SUM}.basis` | `["§5.3"]` | `["§5.3", "§9", "E10"]` | basis |
| MG-E10-6 | `open_items` | no M-8 entry | **no change**. M-8 is resolved by E10 but never had a metadata entry; nothing cites it | none |

Not changed by E10: `VEXP2` `vec` operand (role "fused subtrahend") and `VEXP2.SUM` `dst` (OD-3 stays open until
E-S1D9). No signed-zero, NaN or cutoff value appears in any predicate.

### 3.2 E11: `MMA` with no output columns (runtime N = 0)

| # | Path | E9 | E13 (proposed) | Class |
|---|---|---|---|---|
| MG-E11-1 | `instructions.{MMA, MMA.T, MMA.MASKED}.constraints[]` (new entry `n-zero-zero-work`) | absent | `{kind: "described", checkable: false, fault: null, status: "established", basis: ["§5.4", "E11"], statement: "Where the same instruction with N ≥ 1 is legal and established, N = 0 (no columns in the valid region of b; for MMA.T, no rows, and only when T_K = T_N) is legal zero work: no element of acc is written, and its data, valid region and P-ready are unchanged. Ordering classification is that of the N ≥ 1 form. Nothing is established for MMA.MASKED, row0 ≠ 0, wide = 1, M = 0 or partial-tile operands beyond this case."}` | F, D (described) |
| MG-E11-2 | `instructions.{MMA, MMA.T, MMA.MASKED}.operands[acc].state.valid_region.note` (new) | absent | "The row0 ≠ 0 case does not apply when N = 0: the valid region is unchanged (E11). N is runtime-derived and is not a predicate (SC-10)." | F (note) |
| MG-E11-3 | `…operands[acc].extent.note` (new) | absent | "When N = 0 no element is written (E11)." | F (note) |
| MG-E11-4 | `…operands[acc].state.p_ready` | `unresolved`, TS-1 | **unchanged** (TS-1 stays open until E-S1D9). The N = 0 preservation lives in MG-E11-1 only | — |
| MG-E11-5 | `…operands[acc].effect` | `write`, `read-write` when `accumulate` | **unchanged**: this is the ordering classification E11 item 2 and E13 confirm (see MG-E13-3) | A (existing) |
| MG-E11-6 | `general_rules` GR-1 | "Elements outside the valid region … are undefined after the instruction that wrote it." basis `§2.1` | the same, followed by: "An MMA with no output columns writes no element and leaves them unchanged (§5.4, E11)." Basis `["§2.1", "E11"]` | rule |
| MG-E11-7 | `constraints.k-nonzero` (E6) | `established` | **unchanged**. E11 requires K ≥ 1 for N = 0 too | — |

The `MMA.MASKED` entry is included because E11 item 1 names it in scope, with the same condition. It establishes
nothing that the `MMA.MASKED` record does not already establish (MQ-2).

### 3.3 E12: bounded `VFILL`

| # | Path | E9 | E13 (proposed) | Class |
|---|---|---|---|---|
| MG-E12-1 | `instructions.VFILL.completeness` | `encoded-undocumented` | `partial` (row tile, INT32 and zero-extent forms stay unspecified) | — |
| MG-E12-2 | `…VFILL.basis` | `["§12", "E9"]` | `["§5.3", "§12", "E12"]` | basis |
| MG-E12-3 | `…operands[dst].domain` | `unresolved`, AT-7 | `established`, basis `["E12"]`, `scratchpads: ["ACC", "VEC"]`, note: "VEC: a 2-D tile only; a row tile is outside the domain (E12). The slot kind is a per-slot device property (GR-2) and is not expressed as a predicate." | A + E (note) |
| MG-E12-4 | `…operands[dst].effect` | `unresolved` | `established`, basis `["E12"]`, default `write` | A |
| MG-E12-5 | `…operands[dst].extent` | `unresolved` | `established`, basis `["E12"]`, default `valid-fields`. Cases: `when [{field: rows_valid, eq: 0}]` and `when [{field: cols_valid, eq: 0}]`, each `unresolved`, open AT-7 | A |
| MG-E12-6 | `…operands[dst].slots` | `unresolved` | `established`, basis `["E12"]`, default 1 | A |
| MG-E12-7 | `…operands[dst].state.valid_region` | `unresolved` | `established`, basis `["E12", "§2.1"]`, default `{rule: "replace", from: "fields"}`; the same two zero-extent cases `unresolved`, AT-7 | A |
| MG-E12-8 | `…operands[dst].state.p_ready` | `unresolved` | `established`, basis `["E12"]`, default `clear`, `applies_when: [{operand_in: ["ACC"]}]` | A |
| MG-E12-9 | `…VFILL.element_semantics` (new) | absent | `established`, basis `["E12"]`, statement: "Every written element receives the 32-bit pattern of imm unchanged, as an FP32 element; no conversion or rounding; the sign of zero and NaN payloads are kept." | exact (MQ-1) |
| MG-E12-10 | `…VFILL.constraints[]` (new) | none | `rows-le-tm`: `le-device`, field `rows_valid`, param `T_M`, `fault: null`. `cols-le-tn`: `le-device`, field `cols_valid`, param `T_N`, `when [{operand: dst, in: [ACC]}]`, `fault: null`. `cols-le-tv`: the same with param `T_V`, `when [{operand: dst, in: [VEC]}]`. Each `established`, basis `["E12"]` | C |
| MG-E12-11 | `…VFILL.constraints[]` (new) `outside-domain` | none | `described`, `checkable: false`, `fault: null`, `established`, basis `["E12"]`: "A VFILL into a VEC row tile, or one meant as INT32 elements, is outside the domain: neither legal nor illegal, and not specified. Neither an illegal nor an out-of-domain VFILL is conformant; no fault is assigned and hardware need not detect it." | E, H |
| MG-E12-12 | `…VFILL.faults` | `[]` | `[]` (no fault code, E12 *Handling*) | — |
| MG-E12-13 | `open_items.AT-7` | title "VFILL: operand domain, immediate representation, written extent, valid-region and P-ready effects", clauses `["§5.3", "§12", "E9"]` | title "VFILL outside the E12 domain: VEC row tile, INT32 elements, zero extent", clauses `["§5.3", "E12"]` (MQ-3) | — |
| MG-E12-14 | `…VFILL.open` | `["AT-7"]` | `["AT-7"]` | — |

The INP, WGT and STATE illegality follows from the domain: `scratchpads` lists ACC and VEC only. Absence of INP is
not read as permission (SCP-1) but as exclusion, because the domain is `established`. Encoding note: the
`le-device` precedent with `fault: null` is `LOAD.IDX` `nrows-le-tm` (§6.1). `cross_check` does not validate `param`
names; the names are those of §2.2.

**Effect on `derived.access_summary`.** The VEC queue already writes ACC and VEC at E9, so establishing the `VFILL`
domain changes no summary row. `KNOWN_TABLE_BROADER` in `test_s1c_spec_consistency.py` is expected to be unchanged.

### 3.4 E13: write-write ordering and classification by reference

| # | Path | E9 | E13 (proposed) | Class |
|---|---|---|---|---|
| MG-E13-1 | `general_rules` GR-9 (new) | absent | `established`, basis `["§8.2", "E13"]`: "Two writes of the same tile by different queues must be ordered by happens-before (§8.2 obligation 5). After an unordered conflict the tile's elements, valid region and P-ready are unspecified, and a later ordered write specifies only what it writes and sets. Not represented per instruction (GR-8)." | G |
| MG-E13-2 | `general_rules` GR-10 (new) | absent | `established`, basis `["§8.2", "E13"]`: "For ordering (§8.2, §8.4) an instruction writes a tile it has as a destination operand and reads a tile it has as a source operand, by reference, whether or not any element is accessed: a LOAD.* that sets an empty valid region writes dst; an MMA with no output columns writes acc. This classification makes no form legal." | F (rule) |
| MG-E13-3 (**withdrawn**, MQ-5, §8) | `general_rules` GR-6 | "A data effect (read / write of tile elements) and a state effect (valid region, P-ready) are distinct; neither implies the other." basis `["§2.1", "§6.3"]` | "An operand's `effect` is its ordering classification by reference (E13). The elements actually read or written (data effect) are given by its `extent`, and its valid-region and P-ready effects (state effect) by `state`. The three are distinct; none implies another." Basis `["§2.1", "§6.3", "§8.2", "E13"]` (MQ-5) | rule |
| MG-E13-4 | operand `effect` facts | as E9 | **unchanged**. Every `write` / `read-write` at E9 is already the reference classification E13 states | — |
| MG-E13-5 | `fault_classes` | 13 entries | **unchanged**. E13's diagnostic is not a fault code (§8.4) | — |

### 3.5 Envelope and counts

| # | Item | E9 | E13 (proposed) |
|---|---|---|---|
| MG-V-1 | `isa_semantics.json` `specification_revision` | `v0.1.0-E9` | `v0.1.0-E13` |
| MG-V-2 | export `specification_revision` (from the source) | `v0.1.0-E9` | `v0.1.0-E13` |
| MG-V-3 | `schema_version` | `0.1.0` | **`0.1.0`, unchanged**: no vocabulary change (SC-5). The schema file is not edited |
| MG-V-4 | `isa_version`, `encoding_version` | `0.1.0`, 1 | unchanged |
| MG-V-5 | status counts (SC-6: 320 / 86 / 8 / 69) | as recorded | recounted after implementation and recorded. Not predicted here, because they depend on the S1-c review findings that are folded in |
| MG-V-6 | `generated/draft/aix_isa_metadata.json` | `e1866…190a` | regenerated once by `export-metadata` (§7). The SV/C views stay byte-identical |

## 4. Test changes the migration needs (each for review; none weakens a check)

Three existing assertions are pinned to E9 by value. Each is retargeted to E13 with at least the same strength, and
listed old against new so the reviewer can confirm that nothing is weakened.

| # | Test | E9 assertion | Proposed E13 assertion |
|---|---|---|---|
| TC-1 | `test_s1c_semantics.py::test_envelope_identifies_every_version_and_the_exact_sources` | `specification_revision == "v0.1.0-E9"` | `== "v0.1.0-E13"` |
| TC-2 | `test_s1c_semantics.py::test_nothing_about_vfill_is_established` | completeness is `encoded-undocumented`; no operand fact established | renamed `test_vfill_facts_are_exactly_those_of_e12`: completeness `partial`; the established set is exactly MG-E12-3 to MG-E12-11; the zero-extent cases are `unresolved` with AT-7; `faults == []`; no `INP`, `WGT` or `STATE` in the domain |
| TC-3 | `test_s1c_spec_consistency.py::test_vfill_is_marked_encoded_undocumented_in_both_places` (fails at `a5ba351`, kept failing until migration) | "encoded-undocumented" in §5.3 and in the record | renamed `test_vfill_is_specified_by_e12_in_both_places`: the §5.3 `VFILL` row carries "(E12)" and the "**`VFILL` (erratum E12).**" paragraph exists, **and** the record is `partial` with `E12` in its basis. It is still a two-place check, against the current specification |

New checks (additions only):

| # | New test | Purpose |
|---|---|---|
| TN-1 | the metadata `specification_revision` equals the last "Specification revision:" line of the spec | the drift this round found becomes a test failure. At `a5ba351` it would fail, correctly |
| TN-2 | no predicate atom anywhere names a valid-region or runtime quantity (`N`, `M`, `valid`, `region`), and the E11 fact is a `described` constraint on the three MMA records | SCP-3, SC-10 guard |
| TN-3 | no `numerics` note or `element_semantics` statement contains a numerical threshold, accuracy figure or ulp count. The only numerals allowed are clause references (`§9.1`, `E10`) and the signed zeros and infinities that the exact rules name (`+0`, `−0`, `±∞`). The test is a fixed pattern check over those strings | SCP-5, SC-9 guard |
| TN-4 | GR-9 and GR-10 exist with basis E13, and GR-1 cites E11 | E11, E13 rules present |

Expected result after implementation, if the tests are written as listed: **146 tests collected, 146 passed**: 142
existing (3 retargeted, none removed) plus TN-1 to TN-4. Any other count, or any failure, is reported as found and not
corrected inside the same budget.

## 5. Limitations recorded, not solved (for S1-D11)

| # | Limitation | Where it bites | What the migration does |
|---|---|---|---|
| ML-1 | No predicate over runtime valid regions (by rule) | E11 N = 0, M = 0; E13 empty-region `LOAD` | `described` constraint, notes, GR-10 |
| ML-2 | No comparison between two device parameters | `MMA.T` scope `T_K = T_N` | inside the `described` text |
| ML-3 | No per-slot device property (slot kind) | `VFILL` row-tile exclusion | domain `note` plus a `described` constraint |
| ML-4 | **The schema cannot tell "illegal" from "outside the domain".** Both have `fault: null`, and E12 distinguishes them | `VFILL`: beyond-tile extents (illegal, `le-device`) against zero extent (outside, `unresolved` case) | the distinction is carried by status (`established` constraint against `unresolved` case) and by the `described` text. No new member is added |
| ML-5 | A case cannot carry an exception keyed on runtime state | `MMA` `row0 ≠ 0` union case when N = 0 | fact-level `note` (MG-E11-2) |
| ML-6 | `operand-extent` constraints use `quantity: K`, which is valid-region-derived, although SCP-3 only restricts predicate atoms | existing `k-nonzero`, `k-max-fixed48` | none. Reported for S1-D11 and the SRV-7 reading |
| ML-7 | The `access_summary` label (SC-4) and the SCP-4 consumer rule (SC-1) are schema-description changes | export header | data-level GR-6 and GR-10 now. Schema-description text at the next schema revision only (MQ-5) |

## 6. Open questions for the reviewer and the owner

| # | Question | Recommendation |
|---|---|---|
| MQ-1 | Do Z1, N1 and the `VFILL` bit-exact rule belong in `element_semantics` (as the E9 `VNEG` record does), or only as a `numerics` clause reference? | `element_semantics`: they are exact selection or copy rules with no tolerance or threshold, so SCP-5 is not engaged. The SFU accuracy, cutoff and §9.1 values stay references (MG-E10-1) |
| MQ-2 | Put the E11 fact on `MMA.MASKED`, whose N ≥ 1 masked semantics are only partly established? | yes, with the clause's own condition, so the record does not look silent on a form E11 names |
| MQ-3 | Narrow AT-7 in place, or close it and open a new identifier for the residue? | narrow in place: `aix-arch` `docs/156` XOM-16 and the S1-c records cite AT-7 |
| MQ-4 | The `VROWMAX` +0 tie (E6) had no fact at E9, although E6 is in the E9 baseline | include it in MG-E10-4 with basis E6, and record it as a correction of an E9 omission, not as an E10 change, unless the S1-c review dispositions it otherwise |
| MQ-5 | Redefine `effect` as the ordering classification (MG-E13-3), or keep GR-6 and add a separate field? | **Revised after the S1-c review (SC-4 disagree, RVF-9):** do **not** redefine `effect`. The reviewer shows that `effect` and `access_summary` are computed as data effects over domains. MG-E13-3 is therefore withdrawn as proposed. GR-6 stays, and GR-10 alone states the E13 reference classification and that it coincides with `effect` for every N ≥ 1 form. Whether to add a separate classification field is for S1-D11 |

## 7. Implementation sequence and exact validation budget (for approval)

**Preconditions.** (a) S1-c accepted by the owner (not met: see §8); (b) this plan approved, with answers to MQ-1 to MQ-5; (c) the S1-c
review findings that touch these records are dispositioned.

**Sequence (on `isa-s1/implementation`, or a branch the owner names; never main).**
1. Commit MIG-1: `isa_semantics.json` edits of §3 only.
2. Commit MIG-2: the test changes of §4 (TC-1 to TC-3, TN-1 to TN-4), each in its own hunk.
3. Exactly one `python -m aix_isa export-metadata`, writing `generated/draft/aix_isa_metadata.json`. Commit MIG-3:
   the regenerated draft only.
4. Validation (below). Then a record commit with the logs. Push with `[skip ci]`. Stop for acceptance.

MIG-1 and MIG-2 are not individually validated. The validation applies to the state after MIG-3.

**Budget: four executions in total, none repeated.**

| # | Execution | Expected | Recorded |
|---|---|---|---|
| VB-1 | `python -m aix_isa export-metadata` (one run, step 3) | writes only `generated/draft/aix_isa_metadata.json` | `git status` after the run |
| VB-2 | `make test` (one run) | 146 passed | full log |
| VB-3 | `make check-gen` (one run) | exit 0 | full log |
| VB-4 | SHA-256 of `isa_encoding.json`, `aix_isa_pkg.sv`, `aix_isa.h`, and `git diff main --` of the two views | `1db05dbf…96c3`, `31bbb21…f7b0`, `d11e6bb…28fc`; empty diff | hash list |

**Failure handling.** A failure is recorded as found. There is no retry, no in-budget correction, and no edit to a
test to make it pass. A corrective round needs a new owner authorization naming its own budget. If VB-1 changes any
file other than the draft export, or VB-4 shows any change to the encoding or the views, work stops and the
discrepancy is reported.

**Not part of the migration:** a schema vocabulary change, any codec or decoder change, `ISA_VERSION` or
`encoding_version` changes, E-S1D9, E-RR, merge to main, remote CI.

## 8. Dependence on the S1-c review (`../s1c-review/review-record.md`)

The review was completed after this plan was first drafted. It does not pass (SRV-3 and SRV-6 fail), so precondition (a)
is not met. The findings that bear on this plan:

| Finding | Effect on this plan |
|---|---|
| RVF-2 (eleven extent facts beyond §5.3; TS-2) | at E13, the E10 §5.3 SFU row says "applied to each element of the valid region of `t`". That would give `VEXP2`, `VRCP`, `VLOG2` and `VSIGMOID` an E10 basis for `operand-valid`. The others (`VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC`, `VEXP2.SUM`, `VCOPY`) gain nothing from E10 to E13 and stay findings against E9. Re-basing is added to the migration only if the owner dispositions RVF-2 that way |
| RVF-1 (cases without a status default to established) | every case this plan adds carries an explicit status (MG-E12-5, MG-E12-7). The defect itself is S1-c's |
| RVF-9, SC-4 | MG-E13-3 is withdrawn (MQ-5) |
| RVF-10 (`effect`, `extent`, `p_ready` are free strings) | this plan uses only strings already in the data (`write`, `valid-fields`, `clear`, `replace`). It adds no vocabulary |
| SC-5 (nothing binds `specification_revision` to the specification) | TN-1 is that binding |
| SC-9 (`element_semantics` and `note` can carry numerics) | MQ-1 remains a question. TN-3 limits what those strings may contain |
| RVF-3, RVF-4, RVF-5, RVF-6 | not touched by E10 to E13. Corrected, if at all, by a separate S1-c revision against E9, never inside this migration |

**Expected test count.** "146 passed" (VB-2) assumes the migration is applied to the S1-c candidate as it stands. If a
corrective S1-c revision lands first, the expected count is restated in that revision's record before the budget is
spent.
