# Metadata migration plan: specification revision v0.1.0-E9 to v0.1.0-E13

**Status. Revision 2: direction accepted by the owner, execution not authorized; nothing implemented.** The ISA owner
selected option 2 of `../application/application-record.md` §5. Revision 1 is the text at `2d5b367`.
- **Later (this text unchanged otherwise).** The corrective S1-c submission was accepted and this revision was
  authorized for execution; the execution, its departures and its results are in `e13-execution/README.md`.
- **Precondition.** Implementation is conditional on acceptance of the corrective S1-c submission
  (`isa-s1/s1c-corrective-e9`) and on a separate authorization of the budget in §7.
- **What was changed or run.** No file under `python/`, `generated/`, `tests/` or `spec/` was changed to prepare this
  plan, and nothing was executed for it.

- **From (revision 2).** The **corrected E9 baseline** of `isa-s1/s1c-corrective-e9`, once accepted. The preregistered
  candidate is `b549a50` (revision 2; revision 1 was `deacba0`):
  - `isa_semantics.json` `3339a6aa…09f276`, still `specification_revision: "v0.1.0-E9"`;
  - schema **0.2.0** `b8b841a5…163942`;
  - 162 tests expected.

  Revision 2 adds OQ-6 (valid region of read-only operands) and XP-2 (VCVT `row0`). The migration leaves both
  unchanged, because no erratum E10 to E13 settles them.

  If that candidate changes before acceptance, the facts of §3 are re-derived against the accepted one. Revision 1
  started from the uncorrected `64b5e7d` source (`505fca52…3ed062`, schema 0.1.0), which is no longer a valid base.
- **To.** The same records describing v0.1.0-E13 (E10 `6371210`, E11 `fd9dd86`, E12 `ec0aca6`, E13 `d82792a`), as
  accepted in this round.
- **Not in scope.** E-S1D9 and E-RR, which are not applied. Proposals, the pinned authorizations (PA-1, PA-2, PA-3,
  PA-5, PZ-1) and profile requirements (NC-7, NC-8, reduction association, SFU behaviour on arbitrary binary32
  inputs) are not specification text, so **none of them can be a metadata basis** (SC-6). The encoding, `isa_encoding.json`,
  the codec, the decoder and the generated SV/C views do not change.

## 0. Revision 2: what changed and why (owner answers MQ-1 to MQ-5; corrected baseline)

| # | Change | Reason |
|---|---|---|
| R2-1 | Base is the corrected E9 baseline, not `64b5e7d` | the owner did not accept S1-c with waivers; the corrective revision fixes RVF-1 to RVF-35 first |
| R2-2 | **Integration step INT-1** before MIG-1. After the corrective submission is accepted, `isa-s1/s1c-corrective-e9` is merged into the branch that holds the E13 specification. That branch changed no file under `python/`, `tests/` or `generated/` since `64b5e7d`, so no conflict is expected; any conflict stops the work. **The merged state is not validated.** By design it fails the two checks that bind the metadata to the specification: `test_specification_revision_matches_the_specification` and the VFILL two-place check, because the specification is E13 and the metadata E9 | the E13 specification and the corrected metadata live on different branches |
| R2-3 | MG-E10-1, MG-E10-2: the baseline already carries `numerics` references (§5.3, §9; E1 for the row sums). The migration **adds** §9.1 and E10 to their basis and the deferral sentence to the note | SCR-28 |
| R2-4 | MG-E10-4: the baseline already carries the `VROWMAX` E6 tie (MQ-4, an E9 omission corrected with basis E6). The migration **extends** the statement with the E10 ordering, the row-of-−0 rule and N1, with basis `["§5.3", "E6", "E10"]` | MQ-4 answer |
| R2-5 | **MG-E10-7 (new).** The `t` extent of `VEXP2`, `VRCP`, `VLOG2` and `VSIGMOID` moves from TS-2 (baseline SCR-2) to `established` `operand-valid`, with basis `["§5.3", "E10"]`. Ground: the E10 §5.3 row says "applied to each element of the valid region of `t`". `VEXP2.SUM` `t` stays TS-2, because its fused semantics are deferred | RVF-2 interplay; fail closed for fused forms |
| R2-6 | MG-E11-1 on `MMA.MASKED`: a conditional `described` fact only. The statement makes explicit that it establishes no `MMA.MASKED`, partial-tile or other unresolved form | MQ-2 answer |
| R2-7 | MG-E11-2: the baseline has no established `row0 ≠ 0` case (XP-1, OQ-5), so the note becomes "When N = 0 the valid region is unchanged (E11)". ML-5 is moot | SCR-6 |
| R2-8 | MG-E11-6: the baseline GR-1 has the §2.1 wording. The migration appends the E11 exception to that wording | SCR-21 |
| R2-9 | **MG-E12-3 corrected.** The VEC 2-D-only rule **is** expressible: a `kind-2d` requirement, `established`, basis E12, `when [{operand: dst, in: [VEC]}]`, `fault: null`. The precedent is `MMA.MASKED` `mask`. It also satisfies the baseline check that every VEC-capable operand has a kind requirement. The domain note is dropped. ML-3 is withdrawn. ML-4 (illegal against out-of-domain) remains, so the row-tile case stays in MG-E12-11's `described` text | revision 1 wrongly called it inexpressible |
| R2-10 | **MG-E12-15 (new).** `VFILL.dram` moves from `unresolved` AT-7 (baseline SCR-24) to `established` `none`, with basis `["E12"]` ("it accesses no DRAM byte") | SCR-24 |
| R2-11 | MG-E12-13: AT-7 narrowed in place. Its note keeps the E9 title and clauses for traceability: "Until v0.1.0-E12: 'VFILL: operand domain, immediate representation, written extent, valid-region and P-ready effects' (§5.3, §12, E9)" | MQ-3 answer |
| R2-12 | MG-E13-2 (GR-10) **reworded**: it states the E13 reference-based classification as a separate rule. It **does not** claim that it coincides with `effect`. MG-E13-3 stays withdrawn; GR-6 is no longer in the baseline (SCR-21). MG-E13-4 no longer claims that every `effect` equals the classification | MQ-5 answer: no universal correspondence without evidence |
| R2-13 | MG-V-3: schema **0.2.0** (the corrected baseline's), unchanged by the migration. Every value the migration adds is in the closed vocabularies: `write`, `valid-fields`, `clear`, `replace` | SCR-10 |
| R2-14 | §4: the baseline already has TN-1, as `test_specification_revision_matches_the_specification`. Retargets are TC-1 to TC-4; new tests are TN-2 to TN-4. The expected count is **165** | reconciliation |
| R2-15 | PZ-1 and PA-1, PA-2, PA-3, PA-5 remain provisional and bounded. They are **not** metadata facts, at any step | owner direction |

Where §1 to §8 below differ from this table, this table governs. The rows it changes are marked "(R2)".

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
| MG-E11-5 (R2) | `…operands[acc].effect` | `write`, `read-write` when `accumulate` | **unchanged**. It stays a data effect over the domain; the E11/E13 ordering classification is stated by GR-10 separately | A (existing) |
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
| MG-E13-2 (R2) | `general_rules` GR-10 (new) | absent | `established`, basis `["§8.2", "E13"]`: "For ordering (§8.2 obligations 1, 2 and 5, and §8.4) an instruction writes a tile that §5 gives it as a destination operand and reads a tile that §5 gives it as a source operand, by reference, whether or not any element is accessed: a LOAD.* whose execution sets the valid region of dst writes dst; an MMA with no output columns writes acc; an in-place operand is read and written. This classification is distinct from data effects and tile-state effects, and makes no form legal." No statement relates it to the `effect` facts | F (rule) |
| MG-E13-3 (**withdrawn**, MQ-5, §8) | `general_rules` GR-6 | "A data effect (read / write of tile elements) and a state effect (valid region, P-ready) are distinct; neither implies the other." basis `["§2.1", "§6.3"]` | "An operand's `effect` is its ordering classification by reference (E13). The elements actually read or written (data effect) are given by its `extent`, and its valid-region and P-ready effects (state effect) by `state`. The three are distinct; none implies another." Basis `["§2.1", "§6.3", "§8.2", "E13"]` (MQ-5) | rule |
| MG-E13-4 (R2) | operand `effect` facts | as the corrected baseline | **unchanged**. No claim is made that they equal the E13 classification | — |
| MG-E13-5 | `fault_classes` | 13 entries | **unchanged**. E13's diagnostic is not a fault code (§8.4) | — |

### 3.5 Envelope and counts

| # | Item | E9 | E13 (proposed) |
|---|---|---|---|
| MG-V-1 | `isa_semantics.json` `specification_revision` | `v0.1.0-E9` | `v0.1.0-E13` |
| MG-V-2 | export `specification_revision` (from the source) | `v0.1.0-E9` | `v0.1.0-E13` |
| MG-V-3 (R2) | `schema_version` | `0.2.0` (corrected baseline) | **`0.2.0`, unchanged**: no vocabulary change. The schema file is not edited |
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

**(R2)** TN-1 is already in the corrected baseline (`test_specification_revision_matches_the_specification`). It
starts passing once MIG-1 sets `v0.1.0-E13`. One more retarget is needed:

| # | Test (corrected baseline) | Baseline assertion | Proposed E13 assertion |
|---|---|---|---|
| TC-4 | `test_no_extent_is_established_beyond_its_clause` | the exact set of established extents (five entries) and the eleven TS-2 extents | the exact set gains `VFILL dst: valid-fields` (E12) and `VEXP2`, `VRCP`, `VLOG2`, `VSIGMOID` `t: operand-valid` (E10, R2-5). The TS-2 list loses those four and keeps the other seven. Still an exact-set check |

TC-2 in revision 2 also asserts the `kind-2d` requirement of R2-9 and the `dram` fact of R2-10.

Expected result after implementation, if the tests are written as listed: **165 tests collected, 165 passed**. That is
the 162 of the corrected baseline (TC-1 to TC-4 retargeted, none removed) plus TN-2 to TN-4. Any other count, or any
failure, is reported as found and not corrected inside the same budget. If the accepted corrective baseline differs
from 162, this figure is restated before the budget is spent.

## 5. Limitations recorded, not solved (for S1-D11)

| # | Limitation | Where it bites | What the migration does |
|---|---|---|---|
| ML-1 | No predicate over runtime valid regions (by rule) | E11 N = 0, M = 0; E13 empty-region `LOAD` | `described` constraint, notes, GR-10 |
| ML-2 | No comparison between two device parameters | `MMA.T` scope `T_K = T_N` | inside the `described` text |
| ML-3 (withdrawn, R2-9) | — | the `VFILL` row-tile rule is a `kind-2d` requirement | — |
| ML-4 | **The schema cannot tell "illegal" from "outside the domain".** Both have `fault: null`, and E12 distinguishes them | `VFILL`: beyond-tile extents (illegal, `le-device`) against zero extent (outside, `unresolved` case) | the distinction is carried by status (`established` constraint against `unresolved` case) and by the `described` text. No new member is added |
| ML-5 (moot, R2-7) | A case cannot carry an exception keyed on runtime state | no established `row0` case in the baseline | note only |
| ML-6 | `operand-extent` constraints use `quantity: K`, which is valid-region-derived, although SCP-3 only restricts predicate atoms | existing `k-nonzero`, `k-max-fixed48` | none. Reported for S1-D11 and the SRV-7 reading |
| ML-7 (resolved in the baseline) | The `access_summary` label (SC-4) and the consumer rules (SC-1) | export | made by the corrective baseline (schema 0.2.0 description, `semantics.description`); GR-10 is the separate E13 rule |

## 6. Open questions for the reviewer and the owner (revision 2: all answered; see §0 and `../s1c-review/owner-decision-and-corrective-route.md` §3)

| # | Question | Recommendation |
|---|---|---|
| MQ-1 | Do Z1, N1 and the `VFILL` bit-exact rule belong in `element_semantics` (as the E9 `VNEG` record does), or only as a `numerics` clause reference? | `element_semantics`: they are exact selection or copy rules with no tolerance or threshold, so SCP-5 is not engaged. The SFU accuracy, cutoff and §9.1 values stay references (MG-E10-1) |
| MQ-2 | Put the E11 fact on `MMA.MASKED`, whose N ≥ 1 masked semantics are only partly established? | yes, with the clause's own condition, so the record does not look silent on a form E11 names |
| MQ-3 | Narrow AT-7 in place, or close it and open a new identifier for the residue? | narrow in place: `aix-arch` `docs/156` XOM-16 and the S1-c records cite AT-7 |
| MQ-4 | The `VROWMAX` +0 tie (E6) had no fact at E9, although E6 is in the E9 baseline | include it in MG-E10-4 with basis E6, and record it as a correction of an E9 omission, not as an E10 change, unless the S1-c review dispositions it otherwise |
| MQ-5 | Redefine `effect` as the ordering classification (MG-E13-3), or keep GR-6 and add a separate field? | **Revised after the S1-c review (SC-4 disagree, RVF-9):** do **not** redefine `effect`. The reviewer shows that `effect` and `access_summary` are computed as data effects over domains. MG-E13-3 is therefore withdrawn as proposed. GR-10 alone states the E13 reference classification. **(R2, owner answer)** No correspondence with `effect` is asserted, and GR-6 is no longer in the corrected baseline. Whether to add a separate classification field is for S1-D11 |

## 7. Implementation sequence and exact validation budget (for approval)

**Preconditions (R2).** All four must hold:
- (a) the corrective S1-c submission is accepted by the owner. This is not met yet;
- (b) MQ-1 to MQ-5 are answered. This is met;
- (c) INT-1 (R2-2) is done;
- (d) the owner authorizes this budget. Accepting the direction does not authorize execution.

**Sequence (on `isa-s1/implementation`, or a branch the owner names; never main).**
0. INT-1 (R2-2): merge the accepted corrective branch. It is not validated on its own.
1. Commit MIG-1: `isa_semantics.json` edits of §3 only.
2. Commit MIG-2: the test changes of §4 (TC-1 to TC-4, TN-2 to TN-4), each in its own hunk.
3. Exactly one `python -m aix_isa export-metadata`, writing `generated/draft/aix_isa_metadata.json`. Commit MIG-3:
   the regenerated draft only.
4. Validation (below). Then a record commit with the logs. Push with `[skip ci]`. Stop for acceptance.

MIG-1 and MIG-2 are not individually validated. The validation applies to the state after MIG-3.

**Budget: four executions in total, none repeated.**

| # | Execution | Expected | Recorded |
|---|---|---|---|
| VB-1 | `python -m aix_isa export-metadata` (one run, step 3) | writes only `generated/draft/aix_isa_metadata.json` | `git status` after the run |
| VB-2 | `make test` (one run) | 165 passed (R2-14) | full log |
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

**Expected test count (R2).** The corrective revision now exists, so the figure is restated as 165 (R2-14).
