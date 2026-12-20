# E15 (E-S1D9): clause-to-metadata correspondence and the local schema blocker

**Status: the E15 lane is STOPPED at a local blocker (schema limitation).** Nothing was applied. No file under
`spec/`, `python/`, `tests/` or `generated/` changed. Nothing was executed. No validation budget was spent, so no
execution was preregistered or run.

This record is the evidence the owner asked to be preserved.

## 1. Basis

| Item | Pin |
|---|---|
| Authorization | project owner, 2026-12-20: "Authorize preparation, review, validation and conditional integration of E15 … If an accepted semantic condition cannot be represented accurately in the existing metadata schema, report that as a local blocker rather than approximating it … If an unexpected semantic change, failed validation or schema limitation appears, stop the E15 lane and preserve the evidence." |
| Base | main `153e077` (v0.1.0-E14) |
| Wording | `../application/S1D9-final-wording.md` §1 (accepted), plus ES-1 to ES-3 (`isa-s1/followups-after-e14` `docs/isa-s1/followups/e-s1d9-proposal-after-e14.md` §2) |
| Schema | `python/aix_isa/data/metadata.schema.json`, `x-schema-version` 0.2.0, at `153e077` |
| Metadata | `python/aix_isa/data/isa_semantics.json` at `153e077` (blob `b5cf1136…`) |

## 2. What schema 0.2.0 can express (read from the schema)

| Schema element | Content | Consequence |
|---|---|---|
| `p_ready_value` | **closed enum `set`, `clear`, `not-applicable`** (SC-8, SCR-10). `not-applicable` means "the operand has no P-ready attribute" | **there is no value for "unchanged"** |
| `operand.state` | requires both `valid_region` and `p_ready` on every operand | every operand must carry a `p_ready` fact with a status |
| `status` | `unresolved` means "the specification leaves it open"; only `established` may be relied on | an operand the text now settles may not be left `unresolved` without misstating the specification |
| `atom` | field, register, operand scratchpad and device atoms only; "**No atom refers to a valid region or to a quantity derived from one**" | no case can depend on N, on a tile being full, or on a per-row vector |
| `region_rule` | `replace` (from fields), `preserve`, `union-rows` (at row0) | there is no rule "copy from operand" and no rule "(rows of src, 1)" |
| constraint kind `described` | established prose with a basis | the precedent for runtime-dependent clauses (`MMA` `n-zero-zero-work`, E11; SC-10) |

## 3. Clause-to-metadata correspondence

Legend:
- **R:** representable accurately in 0.2.0.
- **R-d:** representable accurately only as a `described` constraint. The operand fact stays `unresolved` because the
  general case is still open, as the text itself says (TS-2).
- **NR:** not representable without approximation.

### 3.1 `P-ready` state and clearing (§6.3 additions, rules 1 to 7)

| Clause | Operands (metadata at `153e077`) | Required fact | Class |
|---|---|---|---|
| Rule 1: in-place `VCVT` sets `P-ready` at completion | `VCVT dst`, case `inplace = true` | `set`, already established (§6.3); basis + E15 | R (no change in value) |
| Rule 2: every other ACC destination write clears `P-ready` at completion, any extent, any queue | 18 operands, each with `applies_when` `operand_in` ACC: `LOAD.IDX dst`, `MMA.MASKED acc`, `VADD src`, `VCOPY dst`, `VCVT dst` (case: `dst` in ACC, not in place), `VEXP2 t`, `VEXP2.SUM t`, `VGATE acc`, `VLOG2 t`, `VMASK acc`, `VMAX src`, `VMUL src`, `VNEG src`, `VRCP t`, `VSCALE_ACC acc` (wide included: each slot is named), `VSEL dst`, `VSIGMOID t`, `VSUB src` | `clear`, established (the `VFILL dst` precedent, E12) | **R** |
| Rule 2 for `MMA acc` and `MMA.T acc`, with exception A-K1 (E11 N = 0 leaves `P-ready` unchanged) | `MMA acc`, `MMA.T acc` | `clear` when N ≥ 1, **unchanged** when N = 0. N comes from the valid region of `b` at run time | **NR (LB-2)**: no atom can test N (SC-10), and no value says "unchanged". An unconditional established `clear` would be false at N = 0. `unresolved` would misstate a settled text |
| Rule 3: an operand named only as a source does not change `P-ready` | 16 operands: `MMA a`, `MMA.MASKED a`, `MMA.MASKED mask`, `MMA.T a`, `SEND src`, `STORE.2D src`, `STORE.IDX src`, `VCOPY src`, `VCVT src` (not in place), `VGATE vec`, `VROWMAX src`, `VROWSUM src`, `VSEL a`, `VSEL b`, `VSEL mask`, `VTOPK src` | **unchanged**, established | **NR (LB-1)**: no `unchanged` value. `not-applicable` would claim that these ACC operands have no attribute. `unresolved` (the current TS-1) would claim that the text is still open for reads, which TS-1's own note limits to "no clause states that a read leaves P-ready unchanged" |
| Rules 4 and 5: faults; nothing set or cleared; unspecified after the fault until reset (ES-1); after reset §10.3 (c) | not per instruction (GR-8 style) | a general rule | R (general rule) |
| Rule 6: metadata-only writes clear | `LOAD.IDX dst` (ACC) | covered by rule 2 `clear` | R |
| Rule 7 and "what a program can rely on" | general | a general rule, with ES-2 citing §10.3 (c) | R (general rule) |
| GR-4 / GR-5 (existing §6.3 rules) | — | unchanged | R |

### 3.2 Valid-region semantics (§2.1 closure, items 1 to 4; TS-2)

| Clause | Operands | Class |
|---|---|---|
| Item 1: in-place VEC/SFU ops, `VSCALE_ACC` (`wide = 0`) and in-place `VCVT` preserve the valid region **where the operands named are full or per-row vectors** | the in-place operands | **R-d**: the condition is on valid regions (no atom). One `described` constraint per instruction, or one general rule; the operand fact stays `unresolved` TS-2 (other regions are unspecified) |
| Item 2: `VCOPY dst` takes the valid region of `src` (same condition) | `VCOPY dst` | R-d (there is also no "copy from operand" rule) |
| Item 3: row ops follow §6.6 | see §3.3 | R-d |
| Item 4: `MMA`/`MMA.T` with `row0 = 0`, `wide = 0` and full operands leave `acc` full | `MMA acc`, `MMA.T acc` | R-d; TS-3 and XP-1 stay for `row0 ≠ 0` |
| "Other valid regions remain unspecified (TS-2)" | all | TS-2 stays open and narrows; its note is updated |

### 3.3 Row-operation destinations and OD-3 (§6.6)

| Clause | Operands | Class |
|---|---|---|
| The `dst` of `VROWMAX`, `VROWSUM` and `VEXP2.SUM` is a 2-D VEC tile | `VROWMAX dst`, `VROWSUM dst` (domain VEC; `requires` kind-2d now TS-4) | R: `requires` kind-2d established |
| OD-3: `VEXP2.SUM dst` domain | `VEXP2.SUM dst` (domain `unresolved` OD-3) | R: domain VEC, kind-2d established; OD-3 closed |
| `VEXP2.SUM dst` is neither `t` nor `vec` | `VEXP2.SUM` | R-d (`described`; the `same-tile` kind asserts equality, not distinctness) |
| `dst` element `(r, 0)` per row r of `src`'s valid region; full `src` makes `dst` a per-row vector of `T_M` rows | the row-op `dst` valid region | R-d |
| The `vec` operand of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC` and `VEXP2` is a per-row vector with enough rows | the `vec` operands | R-d (a `described` requirement; no valid-region atom) |
| The `dst` `p_ready` of `VEXP2.SUM` (currently OD-3) | `VEXP2.SUM dst` | R: `not-applicable` (the domain is VEC only) |
| The values `VEXP2.SUM` writes | — | unchanged; deferred (E10, F-3) |

### 3.4 TS-1, TS-2 and the N = 0 exception

| Item | Status after E15 if applied | Class |
|---|---|---|
| TS-1 (when `P-ready` is cleared, and reads) | settled by rules 1 to 7. **It cannot be closed in the metadata:** 18 operands are R, but the 16 read operands (LB-1) and 2 `MMA`/`MMA.T` accumulators (LB-2) cannot be stated accurately | **blocked** |
| TS-2 | stays open; narrowed by items 1 to 4 and §6.6 (R-d) | R |
| E11 N = 0 (`n-zero-zero-work`, `described`) | unchanged as a data and valid-region statement. Its `P-ready` consequence (A-K1) is LB-2 | blocked for `P-ready` only |
| `MMA.T` index meaning (§5.4) | `element_semantics` / `described` | R |
| Not introduced: partial tiles, zero extents, addressing (G-4), `wide`, `row0`, T_K ≠ T_N, row-tile roles | stays open, unchanged | — |

## 4. The local blocker

- **LB-1.** Rule 3 needs an established "unchanged" `P-ready` value for 16 source operands. Schema 0.2.0's
  `p_ready_value` has none.
- **LB-2.** Rule 2 with A-K1 needs, for `MMA acc` and `MMA.T acc`, `clear` at N ≥ 1 and "unchanged" at N = 0. N is
  runtime-derived, and schema 0.2.0 deliberately has no atom for it (SC-10). It also has no "unchanged" value.

So the accepted condition cannot be represented accurately. As directed, it is not approximated. Release-record
RLE-11 ("the values needed (`clear`, `set`, `replace`, `preserve`) are in the closed vocabularies") was wrong for
`P-ready`: `preserve` exists only in `region_rule`. It is corrected here.

**Not done, and why:**
- **The spec without the metadata.** RLE-10 puts the metadata in the same change.
- **A partial metadata change** (rule 2 only). It would leave TS-1 marked open for reads after the text closes it.

## 5. Options for the owner (each a decision, none taken)

| # | Option | Cost |
|---|---|---|
| SB-1 | **Schema 0.3.0:** add `unchanged` to `p_ready_value`, and allow an established `p_ready` fact to defer to an established `described` constraint for a runtime-dependent case (e.g. `cases_described: [constraint id]`), so that `MMA`/`MMA.T` `acc` can state "`clear`; `unchanged` under `n-zero-zero-work`" | a schema version change, with its own review (RLE-11), then E15 on top of it |
| SB-2 | SB-1's `unchanged` value only (LB-1), with `MMA`/`MMA.T` `acc` `p_ready` in a new open item that is explicitly a **representation limit** rather than a specification gap. This needs a status meaning the schema does not define | also a schema change; weaker |
| SB-3 | Apply the E15 spec text with metadata changes only where they are R, and redefine TS-1 as "settled by §6.3 (E15); not representable in schema 0.2.0" | changes the meaning of an open item; the owner must accept the TS-1 redefinition |

**Recommended: SB-1.** It is the only option that represents the accepted semantics accurately.

## 6. Unaffected

- **Grants.** PA-1, PA-2 (incl. (c)) and PA-3 stay in force, provisional. Their lapse is E-S1D9's merge or rejection,
  and neither has happened. PZ-1 stays provisional (G-4). PA-4 is still declined. PA-5 is superseded by E10 (§5.3).
  Nothing is retired.
- **E14.** The §10.1 to §10.5 text is untouched.
- **The W-F1 unit** is a separate acceptance unit and is not blocked by this.
