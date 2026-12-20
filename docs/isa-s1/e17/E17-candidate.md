# E17 candidate: zero-offset `LOAD.2D` / `STORE.2D` addressing (G-4 step 1)

**Status:** reviewed candidate `C` (`bafc726`), revision 2. EV-1E17 to EV-4E17 all met (`validation/README.md`); the sequencing deviation is accepted by the owner for this case only. **Accepted and applied: `integration-record.md`.** The revision 1 review (`441b425`) returned gate no; the revision 2 delta review (`88738ef`) returned gate yes (§8). **Not integrated, and not to be integrated before owner acceptance.**
Base: main `38c25e54dd966a5b16fd3072c020a301db2d2483` (v0.1.0-E16 with M1). Branch `isa-s1/e17-candidate`.

**Authority:** owner direction G4-O1, the D-4 and D-5 dispositions, and items 4 to 6 of the same message. The decision
package is `docs/isa-s1/g4/G4-decision-package.md` (`isa-s1/implementation` `64d2999`), Step 1.

**Unchanged:**
- encoding (version 1, `isa_encoding.json` `aab12627…`), `ISA_VERSION` 0.1.0, schema 0.2.0 (`830dc46b…`), and the SV and
  C views;
- every grant: PZ-1 stays in force, provisional and bounded (§5);
- G-4 for every form outside the subset; `LOAD.3D` is excluded.

## 1. Changes (`apply_e17.py`, run once with `python3 -I`; input SHA-256s pinned)

| # | Where | Change |
|---|---|---|
| ES17-1 | spec, new §6.7 | the subset (item 1; revision 2: qualifier and operand **pairs**, and `stride[0] ≥ cols_valid · e` for every `STORE.2D`), the element address `base + i·stride[0] + j·e` (item 2), the accessed bytes (item 3), what is not stated (item 4) and the limit on claims (item 5) |
| ES17-2 | spec §5.1, §5.2 | the G-4 notes point to §6.7 for the subset only. §5.1 says E17 states nothing for `LOAD.3D` |
| ES17-3 | spec §8.6.4 | one sentence: E17 defines the accessed bytes of the subset; for every other form, and for `LOAD.3D`, the paragraph is unchanged |
| ES17-4 | spec header, §16 | revision line v0.1.0-E17; "E17 defines v0.1.0-E17. New errata start at E18."; the E17 row |
| EM17-1 | `isa_semantics.json` | `specification_revision` v0.1.0-E17; new XP-6; G-4 note; described constraint `zero-offset-addressing` on `LOAD.2D` and `STORE.2D`; a fail-closed case in `dram.bytes` and the tile operand's `extent` of each; XP-6 declared in both records' `open` |
| ET17-1 | tests | revision pin; SCR-5 re-pinned exactly; numbering pin `E18`; two new tests |

The script also checks, before writing:
- the cross_check rules that the new nodes could violate (basis, open, declared items);
- a data-only replica of every changed or new assertion, which passes;
- that the E14 span hash is unchanged.

## 2. Owner limits, clause by clause

| Owner limit | Where it is met |
|---|---|
| `row0 = col0 = 0` | §6.7 item 1, first bullet; evaluated on executed values, loop-variant fields included |
| Established dense instruction and dtype forms only | item 1, second bullet (revision 2). Only pairs that need no conversion, or whose dequantization §4 and §9 state, are in the subset. `LOAD.2D`: `bf16` → INP/WGT, `f32` → VEC/STATE, `i32` → VEC, `f8.t` → INP/WGT. `STORE.2D`: `f32` from ACC or from a 2-D VEC tile of FP32 elements, and `i32` from a 2-D VEC tile of INT32 elements. Pairs whose conversion is not stated are listed outside the subset in item 4: `LOAD.2D` `f32` → INP/WGT, `STORE.2D` `bf16`, and mismatched element types. E17 addresses only 2-D VEC tiles and does not decide whether `LOAD.2D`/`STORE.2D` accept row tiles (TS-4) |
| `stride[1]` = element size | item 1, third bullet; e is defined from the §4 DRAM layout |
| In-bounds extents | item 1, fourth bullet (1 ≤ extent ≤ `shape`) and fifth bullet (within the tile shape) |
| Existing valid-region and tile-shape requirements | item 2: "no valid-region or other tile-state effect"; §2.1, §6.2 and TS-2 are unchanged. The `LOAD.2D` `dst` `valid_region` fact keeps G-4 |
| The owner's address relation | item 2, verbatim: `address(i, j) = base + i · stride[0] + j · e` |
| Accessed-byte set for E8 | item 3 and the §8.6.4 sentence |
| A defined subset, not illegality of other strides | preamble ("a defined subset, not a partition") and item 4 |
| No wide, zero-extent, conversion, block-scaled or partial-tile form established | item 1 (`wide = 0`, extents ≥ 1, conversion-free pairs or the stated `f8.t` dequantization) and item 2 ("unconverted" or "dequantized as §4 and §9 state"; "Beyond this … no conversion or rounding and no valid-region or other tile-state effect"). Block-scaled is excluded in item 4. For partial extents see EQ-2 |
| D-4: access beyond `region.shape` unspecified; no fault, no permission, no footprint | item 4 ("stays unspecified … adds no fault, grants no permission and supplies no footprint … no superset … follows from `region.shape`") |
| D-5: block-scaled with nonzero `col0` unspecified | item 4 |
| No conformance claim for unresolved forms | item 5 |
| `LOAD.3D` excluded | item 4, §5.1 note, §8.6.4 sentence; the metadata leaves `LOAD.3D` untouched (pinned by test) |

**One condition added beyond the owner's list (EQ-4):** `STORE.2D` needs `stride[0] ≥ cols_valid · e`, for every
`rows_valid` (revision 2). Overlapping store rows would make the written bytes order-dependent, and zero strides in a
store are a named open form (§8.6.4). The condition narrows the subset and decides nothing outside it.

## 3. Schema 0.2.0 expressiveness and CP-3

| Condition or statement | Expressible as a schema 0.2.0 atom or value? | Treatment |
|---|---|---|
| `row0 = 0`, `col0 = 0`, `wide = 0` | **yes**: field atoms | the `when` of the case |
| Qualifier is dense (by `region.dtype`) | yes for the dtype: one case with `ne` atoms on `region.dtype` for the three block-scaled codes. The pairing with the tile's element type is not expressible: no atom reads a VEC tile's element type | not used: the case fails closed anyway |
| Tile operand in an allowed scratchpad | the domain facts and `qualifier-destination` / `qualifier-store` already carry it (established) | unchanged |
| `region.stride[1] = e` | **no**: no atom reads descriptor strides | in the described constraint; XP-6 |
| `rows_valid ≤ region.shape[0]`, `cols_valid ≤ region.shape[1]` | **no**: field atoms test equality and inequality, not ≤, and no atom reads `shape`. `index-in-range` is a constraint kind, not a predicate | XP-6 |
| Extents within the tile shape | **no** as a predicate (`le-device` is a constraint kind, and a `device` atom tests equality only) | XP-6 |
| `STORE.2D` non-overlap (`stride[0] ≥ cols_valid · e`) | **no** | XP-6 |
| The address relation and the byte set | **no**: `dram_bytes_value` has only `valid-fields` and `index-rows`. Its "the block the fields bound" names no address | described constraint `zero-offset-addressing`, established, basis §6.7, §8.6.4, E17 |

**Conclusion.**
- An established `dram.bytes` or `extent` case would broaden the record: it would hold for every zero-offset instance,
  including those with `stride[1] ≠ e` or out-of-bounds extents.
- So the case `row0 = 0 ∧ col0 = 0` (∧ `wide = false` for the store) is **unresolved, open [XP-6, G-4]**. XP-6 covers the
  subset; G-4 still governs zero-offset forms outside it. This follows the XP-5 / OQ-2 precedent.
- The fact-level status stays unresolved G-4, and no `default` is added.

## 4. Compatibility (evidence only; nothing run)

| Consumer | Reading of the subset | Assessment |
|---|---|---|
| Reference simulator (`tcta` `701d777`, `machine.py:359-398`; store `:438-463`) | `base + (row0 + i)·s0 + col0·e`, `cols·e` contiguous bytes | equal on the subset (row0 = col0 = 0, s1 = e). `f8.t` reads `cols` bytes (e = 1) |
| v1 RTL (`aix-rtl` `3cad03a`, `dma_load.sv:188-305`, `dma_store.sv:264-342`) | same formula; s1 unused | same element addresses on the subset. The store is exact (byte enables). **The load fetches whole 16-byte beats**, up to 15 bytes past the last element of a row whose length is not a multiple of 16. The extra bytes are discarded, but they form a physical read superset that could raise `PAGE_FAULT` at a page edge. This is an RTL matter, not an ISA statement. The PZ-1 rows (256 and 512 bytes) are exact |
| RTL E8 monitor (`test/e8/hbm.py:257-289`) | same formula | equal |
| Native compiler ordering (`InsertTokens`, `VerifyMemoryOrder`, `aix-compiler` `295131f`) | `base + (row0 + i)·s0 + col0·s1`, per row when s1 = e | equal on the subset |
| Legacy `aixc` `passes/memory.py` | same | equal |
| Native M2-B recurrence path | emits only zero fields, s1 = e, in-bounds (§5) | inside the subset |
| Encoding, schema, views | — | unchanged (EV-4E17) |

No conflict with any implementation was found on the subset. This is not a conformance statement for any of them.

## 5. PZ-1 coverage against the proposed text

The PZ-1 domain is the grant's. Its stream is defined in `application/pinned-authorization-record.md` §2, and its descriptor plan is `aix-compiler` `a127fbd5` §6 as applied in §4 there: per-block descriptors with base = tensor base + 32768·j, shape `[128, 128]`, `bf16`, stride `[256, 2]`, zero fields; one descriptor each for Q and O. The text: "For `LOAD.2D` and `STORE.2D` with `row0 = 0` and `col0 = 0`, the fields introduce no address offset:
the instruction accesses exactly the elements the named `region` descriptor and `rows_valid`/`cols_valid` select, as if
the fields were absent", within the bounded M2-B-0 stream (`application/pinned-authorization-record.md` §2, §4).

The emitter checked against that domain is `aix-compiler` `295131f`, a descendant of `a127fbd5`: `RecurrenceLowering.cpp:60-125` (tiles, qualifiers) and
`:305-344` (regions, `LoadOp`/`StoreOp` with 0, 0). Static n ∈ {1, 2, 4, 8}, OEC-1; no loop-variant fields.

| Instance | Tile (shape) | q, e | Region `base`; shape; stride | rows × cols | `row0`, `col0`, `wide` | Each §6.7 item 1 condition | Covered |
|---|---|---|---|---|---|---|---|
| Q: `LOAD.2D` | INP slot 0 ([64, 128]) | `bf16`, 2 (INP allowed) | 0; [64, 128]; [256, 2] | 64 × 128 | 0, 0, — | zero ✓, listed pair (`bf16` → INP) ✓, s1 = 2 ✓, 64 ≤ 64 and 128 ≤ 128 ✓, within tile ✓ | **yes** |
| K_j: `LOAD.2D`, j < n | WGT slots 0/1 ([128, 128]) | `bf16`, 2 (WGT allowed) | 16384 + 32768·j; [128, 128]; [256, 2] | 128 × 128 | 0, 0, — | all ✓ | **yes** |
| V_j: `LOAD.2D`, j < n | WGT slots 2/3 ([128, 128]) | `bf16`, 2 | vB + 32768·j, with vB = alignUp(16384 + 128·n·256, 4096); [128, 128]; [256, 2] | 128 × 128 | 0, 0, — | all ✓ | **yes** |
| O: `STORE.2D` | ACC slot 1 ([64, 128]) | `f32` from ACC (FP32), 4 | oB (4096-aligned); [64, 128]; [512, 4] | 64 × 128 | 0, 0, 0 | all ✓; rows do not overlap: 512 ≥ 128·4 | **yes** |

PZ-1's statement and the §6.7 statement coincide on these instances. §6.7 item 2's address relation is "exactly the
elements the descriptor and the fields select", with the select rule made explicit. §6.7 item 3 is at least as specific
as PZ-1, which states no byte set.

**Coverage verdict, preliminary.** Every instance of the authorized domain is in the subset. The remaining gap is
procedural, not semantic: **PZ-1 is not retired.** It retires only after E17 is accepted by the owner, applied to main,
and this table has been re-checked against the applied text and the compiler revision then pinned. The alignment
question (EQ-1) does not affect coverage: every stream base is a multiple of 4096, and the strides are multiples of e.

## 6. Questions for the reviewer and the owner

| # | Question | Author's position |
|---|---|---|
| EQ-1 | Alignment of `base` and `stride[0]`: the subset neither requires nor removes any requirement (item 4) | keep. Adding an alignment condition would narrow the subset without an ISA basis. Every PZ-1 instance is aligned anyway |
| EQ-2 | Partial extents (1 ≤ extent < tile shape): item 2 gives their **addressing** and item 3 their bytes, but no tile-state effect. Is that within "do not establish … partial-tile forms"? **Owner ruling requested for both instructions** | yes. For `LOAD.2D`, §6.2 already establishes that the valid fields bound the DRAM access. For `STORE.2D` the basis is §8.6.4 (E8): accessed bytes "bounded by the valid region (§6.2)" for every `LOAD.*` and `STORE.*`. SCR-5 also treated the `STORE.2D` `src` extent as blocked only by G-4; OQ-4 and OQ-6 on the read extent and valid region of `src` are unchanged. E17 adds only which bytes. If the owner reads the limit as excluding partial extents, the subset can be narrowed to full extents before execution. That would still cover PZ-1, since all its instances are full |
| EQ-3 | `f8.t` in `LOAD.2D`: its conversion `x × s → BF16` is established in §4 and §9 (dequant RNE), and its scale is in the descriptor (no DRAM scale byte) | include |
| EQ-4 | The added `STORE.2D` condition `stride[0] ≥ cols_valid · e` (§2; revision 2 drops the `rows_valid = 1` alternative, so a single-row store with `stride[0] = 0` is outside the subset, consistent with the open zero-stride store form) | include |
| EQ-5 | VEC operands limited to 2-D tiles. E17 does not decide whether `LOAD.2D`/`STORE.2D` accept either kind (TS-4); the item 1 legality sentence covers this. The documented `LOAD.2D … i32` load of index row tiles (§5.3) is outside the subset | include |
| EQ-6 | Pairs excluded in revision 2 because §4 states no conversion or rounding for them: `LOAD.2D` `f32` → INP/WGT ("f32→bf16 convert", rounding unstated) and `STORE.2D` `bf16` from FP32 (rounding unstated), plus mismatched element types | exclude (fail-safe). The owner may admit them for addressing only in a later step. PZ-1 is covered either way |

## 7. Preregistration (one execution each; dependency order; stop on the first failure)

| # | Command (repository root; own `bash` invocation; exit captured; log outside the repository) | On | Met when | Stop on |
|---|---|---|---|---|
| EV-1E17 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | `C` (this record with its review) | exit 0. Only `generated/draft/aix_isa_metadata.json` changes, from `b54553b7…698f` to **`eff41f487318a4e036f1422adbd69b8f6bfcb7add97a99ee69786f72c0040b50`** (revision 2). The output is committed as `C+1` | anything else |
| EV-2E17 | `PYTHONPATH=python python3 -m pytest -q` | `C+1` | exit 0, **`173 passed`**, no other result class (171 at main + 2 new) | anything else |
| EV-3E17 | `make check-gen` (plain, as preregistered) | `C+1` | exit 0 | anything else |
| EV-4E17 | `bash docs/isa-s1/e17/ev4e17.sh <C, literal>` | `C+1` | 48 PASS, 0 FAIL, `EV-4E17: PASS`, exit 0 | anything else |

After the four checks the candidate is **submitted for owner acceptance**. No merge to main before it. Nothing runs a
simulator or the RTL. There is no remote CI, and every push carries `[skip ci]`.

## 8. Reviews

### 8.1 Revision 1 (`441b425`): non-author static review, gate no

Nothing was executed, so no budget was used. Revision 1 stays in git history.

| # | Finding | Severity | Revision 2 |
|---|---|---|---|
| ER17-1 | `STORE.2D` admitted qualifier and source pairs whose conversion §4 does not state (`i32` from FP32 ACC; `f32`/`bf16` from INT32 VEC), and item 2 cited §4 for them | **blocking** | pairs limited to conversion-free ones and `f8.t`; others listed in item 4; item 2 reworded ("unconverted" / "dequantized as §4 and §9 state"); constraint statements, §16 row, CA17-1 and §2 updated |
| ER17-2 | `LOAD.2D` `f32` → INP/WGT and `STORE.2D` `bf16` from FP32: conversion rounding unstated | minor | **excluded**; recorded as EQ-6 for the owner |
| ER17-3 | EQ-2's basis covered `LOAD.2D` only | minor | §8.6.4 and SCR-5 basis for `STORE.2D` recorded; owner ruling requested |
| ER17-4 | a single-row `STORE.2D` with `stride[0] = 0` was in the subset, although zero store strides are open | minor | the `rows_valid = 1` alternative dropped |
| ER17-5 | schema-expressiveness wording (§3 dense row; XP-6 "atoms test encoded fields and region.dtype only") | minor | reworded; conclusion unchanged |
| ER17-6 | the constraint statements' exclusion lists were shared and incomplete | minor | per-instruction lists |
| ER17-7 | the re-pinned SCR-5 tolerated added keys | minor | key-set and note pins added |
| ER17-8 | the RTL row overstated "equal" (load over-fetch within the final beat) | minor | row qualified |
| ER17-9 | EQ-5 wording implied the 2-D kind is decided | minor | reworded |
| ER17-10 | define the PZ-1 domain from the grant, not the emitter | none | §5 cites the grant and `a127fbd5` §6 |
| ER17-11 | after any fix, regenerate the apply outputs, prediction, pins and replica before execution | process | done: apply re-run from the `38c25e5` inputs; new blobs and prediction in §7 and `ev4e17.sh` |

Verified without finding in revision 1, and unchanged in kind by revision 2:
- the export-prediction method;
- the CP-3 treatment and first-match behaviour;
- `cross_check` acceptance;
- the 173 count;
- the PZ-1 numbers;
- the compatibility formulas.

### 8.2 Revision 2 (`88738ef`): non-author delta review, gate yes

The same non-author reviewer resumed with its revision 1 context. It ran nothing budgeted.

| # | Finding | Severity | Disposition |
|---|---|---|---|
| (a) | ER17-1 closed. Every listed pair is conversion-free or `f8.t`. Item 2, the constraint statements, item 4, CA17 and §16 are consistent | — | — |
| (b) | ER17-2 to ER17-11 handled as §8.1 claims | — | — |
| (c) | The new texts are sound: `f32` → VEC/STATE is conversion-free; `f32` from a `P-ready` ACC is unconverted with values as §6.3 leaves them; an unknown VEC element type falls under CA17-1 | — | — |
| (d) | The `ev4e17.sh` pins match `88738ef`; 47 + 1 checks | — | — |
| (e) | Export prediction recomputed independently: `eff41f48…0b50` | — | — |
| (f) | 173 expected (`def test_` 30 / 13). The changed and new test bodies, exec'd on the revision 2 data, pass | — | — |
| (g) | PZ-1 table correct; domain from the grant; `295131f` descends from `a127fbd5` | — | — |
| D-1 | The §16 E17 row says "`f32` from FP32 elements" without naming ACC/VEC as §6.7 item 1 does | minor | **not fixed**: the row is informative and §6.7 governs. Fixing it would change the reviewed spec bytes, the pins and the prediction. Recorded as a known minor for application |
| D-2 | The PZ-1 table's Q row said "dense and allowed" | minor | **fixed** (this record only; nothing regenerated) |
| D-3 | `apply_e17.py`'s docstring lists only part of revision 2; the rest is in the records | none | — |

**Gate: yes.** This commit is `C`, the reviewed candidate for EV-1E17 to EV-4E17.
