# E17 candidate: zero-offset `LOAD.2D` / `STORE.2D` addressing (G-4 step 1)

**Status:** candidate, before non-author review. **Not integrated, and not to be integrated before owner acceptance.**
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
| ES17-1 | spec, new §6.7 | the subset (item 1), the element address `base + i·stride[0] + j·e` (item 2), the accessed bytes (item 3), what is not stated (item 4) and the limit on claims (item 5) |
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
| Established dense instruction and dtype forms only | item 1, second bullet: `bf16`, `f32`, `i32`, plus `f8.t` for `LOAD.2D` only, each in a scratchpad §4 allows. `STORE.2D` is limited to the §4 store list without `f4.r16`. VEC is 2-D tiles only (row-tile kind TS-4 is not decided) |
| `stride[1]` = element size | item 1, third bullet; e is defined from the §4 DRAM layout |
| In-bounds extents | item 1, fourth bullet (1 ≤ extent ≤ `shape`) and fifth bullet (within the tile shape) |
| Existing valid-region and tile-shape requirements | item 2: "no valid-region or other tile-state effect"; §2.1, §6.2 and TS-2 are unchanged. The `LOAD.2D` `dst` `valid_region` fact keeps G-4 |
| The owner's address relation | item 2, verbatim: `address(i, j) = base + i · stride[0] + j · e` |
| Accessed-byte set for E8 | item 3 and the §8.6.4 sentence |
| A defined subset, not illegality of other strides | preamble ("a defined subset, not a partition") and item 4 |
| No wide, zero-extent, conversion, block-scaled or partial-tile form established | item 1 (`wide = 0`, extents ≥ 1) and item 2 ("states no conversion or rounding and no valid-region or other tile-state effect"). Block-scaled is excluded in item 4. For partial extents see EQ-2 |
| D-4: access beyond `region.shape` unspecified; no fault, no permission, no footprint | item 4 ("stays unspecified … adds no fault, grants no permission and supplies no footprint … no superset … follows from `region.shape`") |
| D-5: block-scaled with nonzero `col0` unspecified | item 4 |
| No conformance claim for unresolved forms | item 5 |
| `LOAD.3D` excluded | item 4, §5.1 note, §8.6.4 sentence; the metadata leaves `LOAD.3D` untouched (pinned by test) |

**One condition added beyond the owner's list (EQ-4):** `STORE.2D` needs `rows_valid = 1` or
`stride[0] ≥ cols_valid · e`. Overlapping store rows would make the written bytes order-dependent, and zero strides in a
store are a named open form (§8.6.4). The condition narrows the subset and decides nothing outside it.

## 3. Schema 0.2.0 expressiveness and CP-3

| Condition or statement | Expressible as a schema 0.2.0 atom or value? | Treatment |
|---|---|---|
| `row0 = 0`, `col0 = 0`, `wide = 0` | **yes**: field atoms | the `when` of the case |
| Qualifier is dense (by `region.dtype`) | partly: `region.dtype` `eq` takes one code per atom, so a disjunction needs one case per dtype | not used: the case fails closed anyway |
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
| Reference simulator (`tcta` `701d777`, `machine.py:359-398`) | `base + (row0 + i)·s0 + col0·e`, `cols·e` contiguous bytes | equal on the subset (row0 = col0 = 0, s1 = e). `f8.t` reads `cols` bytes (e = 1) |
| v1 RTL (`aix-rtl` `3cad03a`, `dma_load.sv:188-305`, `dma_store.sv:264-342`) | same formula; s1 unused | equal on the subset |
| RTL E8 monitor (`test/e8/hbm.py:257-289`) | same formula | equal |
| Native compiler ordering (`InsertTokens`, `VerifyMemoryOrder`, `aix-compiler` `295131f`) | `base + (row0 + i)·s0 + col0·s1`, per row when s1 = e | equal on the subset |
| Legacy `aixc` `passes/memory.py` | same | equal |
| Native M2-B recurrence path | emits only zero fields, s1 = e, in-bounds (§5) | inside the subset |
| Encoding, schema, views | — | unchanged (EV-4E17) |

No conflict with any implementation was found on the subset. This is not a conformance statement for any of them.

## 5. PZ-1 coverage against the proposed text

The PZ-1 domain: "For `LOAD.2D` and `STORE.2D` with `row0 = 0` and `col0 = 0`, the fields introduce no address offset:
the instruction accesses exactly the elements the named `region` descriptor and `rows_valid`/`cols_valid` select, as if
the fields were absent", within the bounded M2-B-0 stream (`application/pinned-authorization-record.md` §2, §4).

The stream's instances are read from `aix-compiler` `295131f`: `RecurrenceLowering.cpp:60-125` (tiles, qualifiers) and
`:305-344` (regions, `LoadOp`/`StoreOp` with 0, 0). Static n ∈ {1, 2, 4, 8}, OEC-1; no loop-variant fields.

| Instance | Tile (shape) | q, e | Region `base`; shape; stride | rows × cols | `row0`, `col0`, `wide` | Each §6.7 item 1 condition | Covered |
|---|---|---|---|---|---|---|---|
| Q: `LOAD.2D` | INP slot 0 ([64, 128]) | `bf16`, 2 (INP allowed) | 0; [64, 128]; [256, 2] | 64 × 128 | 0, 0, — | zero ✓, dense and allowed ✓, s1 = 2 ✓, 64 ≤ 64 and 128 ≤ 128 ✓, within tile ✓ | **yes** |
| K_j: `LOAD.2D`, j < n | WGT slots 0/1 ([128, 128]) | `bf16`, 2 (WGT allowed) | 16384 + 32768·j; [128, 128]; [256, 2] | 128 × 128 | 0, 0, — | all ✓ | **yes** |
| V_j: `LOAD.2D`, j < n | WGT slots 2/3 ([128, 128]) | `bf16`, 2 | vB + 32768·j, with vB = alignUp(16384 + 128·n·256, 4096); [128, 128]; [256, 2] | 128 × 128 | 0, 0, — | all ✓ | **yes** |
| O: `STORE.2D` | ACC slot 1 ([64, 128]) | `f32`, 4 (store list) | oB (4096-aligned); [64, 128]; [512, 4] | 64 × 128 | 0, 0, 0 | all ✓; rows do not overlap: 512 ≥ 128·4 | **yes** |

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
| EQ-2 | Partial extents (1 ≤ extent < tile shape): item 2 gives their **addressing** and item 3 their bytes, but no tile-state effect. Is that within "do not establish … partial-tile forms"? | yes. §6.2 already establishes that the valid fields bound the DRAM access, and E17 adds only which bytes. If the owner reads the limit as excluding partial extents, the subset can be narrowed to full extents before execution. That would still cover PZ-1, since all its instances are full |
| EQ-3 | `f8.t` in `LOAD.2D`: its conversion `x × s → BF16` is established in §4 and §9 (dequant RNE), and its scale is in the descriptor (no DRAM scale byte) | include |
| EQ-4 | The added `STORE.2D` non-overlap condition (§2) | include |
| EQ-5 | VEC operands limited to 2-D tiles; row tiles stay outside (TS-4) | include |

## 7. Preregistration (one execution each; dependency order; stop on the first failure)

| # | Command (repository root; own `bash` invocation; exit captured; log outside the repository) | On | Met when | Stop on |
|---|---|---|---|---|
| EV-1E17 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | `C` (this record with its review) | exit 0. Only `generated/draft/aix_isa_metadata.json` changes, from `b54553b7…698f` to **`f3f346ea793e6d716f284ee2ac13a6ae29b6dee696bc6d82eec96d55041be73e`**. The output is committed as `C+1` | anything else |
| EV-2E17 | `PYTHONPATH=python python3 -m pytest -q` | `C+1` | exit 0, **`173 passed`**, no other result class (171 at main + 2 new) | anything else |
| EV-3E17 | `make check-gen` (plain, as preregistered) | `C+1` | exit 0 | anything else |
| EV-4E17 | `bash docs/isa-s1/e17/ev4e17.sh <C, literal>` | `C+1` | 48 PASS, 0 FAIL, `EV-4E17: PASS`, exit 0 | anything else |

After the four checks the candidate is **submitted for owner acceptance**. No merge to main before it. Nothing runs a
simulator or the RTL. There is no remote CI, and every push carries `[skip ci]`.

## 8. Review

(to be recorded: non-author review of the semantic delta, metadata applicability and compatibility; gate)
