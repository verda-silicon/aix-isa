# G-4 decision package: `row0` / `col0` of `LOAD.2D` and `STORE.2D`

**Status:** static assessment and proposed wording for the ISA owner's review (WP21 item 2). **Nothing here is
applied.** No erratum, metadata, encoding or grant changes. PZ-1 stays as granted, provisional and bounded to its stream.

**Authority:** the specification at main `38c25e5` (v0.1.0-E16; spec blob `8511158d…`, unchanged by M1). Implementation
readings below are **evidence of current interpretation only**. They grant no permission, and agreement among them does
not settle the ISA. The ISA itself does not make its implementations normative.

**Inputs read** (read only; nothing built or run):
- `tcta` `701d777`: `sim/tcta/machine.py`, the reference simulator;
- `aix-rtl` `3cad03a`: `rtl/dma_load.sv`, `rtl/dma_store.sv`, `test/e8/hbm.py` (the same files at `origin/main` `097d5db`);
- `aix-compiler` `36df4ae`: `mlir/`, `aixc/`, `tests/` (the same code at `origin/main` `295131f`);
- `aix-arch` `366a43e4`.

---

## 1. What the specification says today

| Topic | Text (main `38c25e5`) | Status |
|---|---|---|
| Fields | §12: `LOAD.2D`/`LOAD.3D` (opcodes 2/3) and `STORE.2D` (5) carry `row0` in field C [63:48] and `col0` in field D [47:32], 16 bits each. Both may be loop-variant (extension-word field ids `col0` = 2, `row0` = 3) | **established** (encoding) |
| Meaning | §5.1: "Their addressing meaning is not specified in v0.1 (open item G-4; §8.6.4); E9 records only that they exist." §5.2 says the same for `STORE.2D` | **open (G-4, E9 AT-8)** |
| Region | §3: `region := {base, dtype, shape [d0, d1, d2], stride [s0, s1, s2] (bytes)}`. "`LOAD.2D` / `STORE.2D` use `d0 × d1`". Strides may be zero (broadcast) | established, but no element-address formula is written for `LOAD.2D`/`STORE.2D` |
| Block | §5.1 `LOAD.2D`: "Copy a `[rows_valid, cols_valid]` block from DRAM into `dst`, converting per `q`." §5.2 `STORE.2D`: "Write a tile to DRAM" | established; *where* in DRAM the block lies is not stated |
| Partial tiles | §6.2: "`rows_valid`/`cols_valid` bound the DRAM access; elements outside are not read and are undefined in the destination" | established |
| Accessed bytes | §8.6.4 (E8): the data elements read or written, "bounded by the valid region (§6.2)", plus scale and padding bytes. It "does not complete the addressing rules of the instruction forms whose rules §3 and §5 leave open (… accesses beyond `region.shape`)" | established as a rule; **which** bytes depends on G-4 |
| Faults | §10: no address-range fault for `LOAD.2D`/`STORE.2D`. `IDX_RANGE` applies to `LOAD.IDX`/`STORE.IDX` only; `PAGE_FAULT` to translation | established: no bounds fault |
| Tile addressing | §1 D2: "Tile is the unit of addressing … no byte addressing of scratchpads" | established |

**Two in-ISA precedents point in opposite directions.**
- **Tile side:** `row0` of `MMA` (§5.4 addendum) and of `VCVT` (§5.3) offsets the destination **tile**, by rows of a
  taller STATE/ACC tile. The valid rows grow to cover the union.
- **Source side:** `col0` of `LOAD.IDX` (§6.1) offsets the **source** row: `dst.row[i][0:cols_valid] =
  row[col0 : col0 + cols_valid]`. The tile is written from column 0.

So the text supports neither reading for `LOAD.2D`/`STORE.2D` on its own. That is the substance of G-4.

## 2. Forms covered by this package, and forms excluded

| Form | In this package |
|---|---|
| `LOAD.2D` and `STORE.2D`, dense qualifiers `bf16`, `f32`, `i32`, `f8.t` | **yes** |
| The same with block-scaled qualifiers (`f8.b32`, `f4.b32`, `f4.r16`) and `col0 ≠ 0` | assessed; proposed to stay unspecified (§6 D-5) |
| `STORE.2D` with `wide = 1` | assessed; proposed `col0` relation stated (§6 D-6) |
| **`LOAD.3D`** | **excluded.** Its third dimension (s2, d2) is a separate open rule (§8.6.4 names it). See §7 |
| `LOAD.IDX` / `STORE.IDX` `col0` | not G-4; already specified (§6.1) |
| `row0` of `MMA`, `MMA.MASKED`, `VCVT` | not G-4; tile-side, specified by the §5.4 addendum and §5.3 (`row0 ≠ 0` legality for MMA stays as E11 and E16 leave it) |

## 3. Established and unresolved meanings, per form

### 3.1 `LOAD.2D` / `STORE.2D` with `row0 = 0` and `col0 = 0` (the PZ-1 case)

| Property | Established by the ISA | Granted (PZ-1, bounded stream only) | Unresolved |
|---|---|---|---|
| Coordinate space | — | the fields add no offset | whether they would offset DRAM or the tile is irrelevant at zero only if both readings give the same access, which they do: tile from (0, 0), DRAM from `base` |
| Base relation | the block starts at `base` only by implication of §5.1 ("a block from DRAM") | "access exactly the elements the region descriptor and `rows_valid`/`cols_valid` select" | no element-address formula is written |
| Tile vs memory index | tile element (i, j), i < rows_valid, j < cols_valid (§6.2) | — | — |
| Row stride, extent | s0 between rows (by the `LOAD.IDX` precedent and §3); extent `rows_valid` × `cols_valid` (§6.2) | — | the column step: s1 or the element size (§4.2 below) |
| Byte footprint | §8.6.4 rule, once the elements are known | — | follows the column-step question |
| Boundary | none stated; no fault | — | `rows_valid > d0` or `cols_valid > d1` (accesses beyond `region.shape`, §8.6.4) |
| Alignment | none stated | — | — |
| E8 relation | §8.6.4 applies to whatever bytes are accessed | — | — |

### 3.2 `LOAD.2D` / `STORE.2D` with `row0 ≠ 0` or `col0 ≠ 0` (general)

| Property | Established | Unresolved (the G-4 decision) |
|---|---|---|
| Coordinate space | nothing | **D-1:** DRAM/source side (an element offset into the region) or tile side (an offset into the destination or source tile, as `MMA`/`VCVT` `row0`) |
| Units | 16-bit unsigned fields | **D-2:** rows and element columns (DRAM side), or tile rows and columns, or bytes |
| Base relation | nothing | under DRAM side: block origin `base + row0·s0 + col0·(column step)` |
| Tile vs memory index | nothing | under DRAM side the tile is accessed from (0, 0). Under tile side the tile window is `[row0, row0 + rows_valid) × [col0, col0 + cols_valid)` and the valid-region effect would need a union rule |
| Row stride and extent | s0 (as 3.1) | **D-3:** the column step (s1 or the element size) |
| Byte footprint | §8.6.4 rule | follows D-1 to D-3 |
| Boundary | no fault | **D-4:** `row0 + rows_valid > d0` or `col0 + cols_valid > d1`: not specified, illegal, or permitted |
| Alignment | none | block-scaled `col0` (D-5) |
| Valid region of `dst` (`LOAD.2D`) | §6.2: elements outside are undefined | under DRAM side, `(rows_valid, cols_valid)` replaces it, as for `row0 = 0`. Under tile side, a union or a new rule is needed |
| E8 relation | §8.6.4 | until decided, the accessed bytes of these forms are not defined. No footprint bound derived from `region.shape` is sound, because accesses beyond `region.shape` are themselves open (§8.6.4) |

## 4. Current compiler and RTL interpretations (evidence, not authority)

### 4.1 Summary

| Implementation | Space | Address of element (i, j), dense dtype, element size e | Checks involving the fields | Valid region | Ref |
|---|---|---|---|---|---|
| Reference simulator (`tcta` `701d777`) | DRAM only; tile from (0, 0) | `base + (row0 + i)·s0 + (col0 + j)·e`; **s1 ignored**; reads `cols·e` contiguous bytes | none (`BAD_SHAPE` only for rows/cols beyond the tile) | `(rows_valid, cols_valid)`, replaced | `machine.py:359-398` |
| v1 RTL (`aix-rtl` `3cad03a`) | DRAM only | same; s1, s2, d2 decoded but unused | none (`BAD_SHAPE` for tile and row-buffer limits) | `(rows_valid, cols_valid)`, replaced | `dma_load.sv:188-198, 267, 284-305`; `dma_store.sv:264-342` |
| RTL E8 trace monitor | DRAM only | same formula; nonzero values flagged "per the v1 RTL / simulator reading (G-4 unresolved)" | bound = whole region extent | — | `test/e8/hbm.py:257-289` |
| Native MLIR compiler, M1 general path (`36df4ae`) | DRAM only: subview offsets into the root buffer region; tile view must start at a tile origin | emits `row0 = off[0]`, `col0 = off[1]`, region stride `[d1·e, e]` | "view outside its buffer"; **no G-4 gate** | not inspected | `ToIsa.cpp:310-311, 326-327` |
| Native, ordering (`InsertTokens`, `VerifyMemoryOrder`) | DRAM | `base + (row0 + i)·s0 + col0·s1` (per element if s1 ≠ e) | unknown footprint treated as overlapping | — | `InsertTokens.cpp:67-115`; `VerifyMemoryOrder.cpp:29-93` |
| Native, M2-B recurrence path | emits `row0 = col0 = 0` and uses per-block descriptors | — | **refuses** nonzero values ("not authorized, G-4") | — | `RecurrenceLowering.cpp:196-249`; `VerifyRecurrence.cpp:62-65` |
| Legacy Python `aixc` | DRAM: "rows × cols of src at (row0, col0)" | ordering: `base + (row0 + i)·s0 + col0·s1` | **no G-4 gate**; emits `row0 = 128j` (FA goldens), GEMM tile offsets | — | `ir.py:160-168`; `passes/memory.py:30-46` |
| Oracle, `test_m2b_s5_prep` | DRAM, "reference compiler's convention (G-4)" | `col0·e` | — | — | `tests/m2b_oracle.py:136-140`; `test_m2b_s5_prep.py:72-78` |
| Architecture (`aix-arch` `366a43e4`) | no contract text | — | records XOM-13 (G-4 open) and XOM-38 (PZ-1 bounded) | — | `docs/158:44,49` |

### 4.2 Where the implementations agree

- Both fields index the **DRAM side only**. `row0` counts rows of stride s0, and `col0` counts elements. The tile is
  accessed from (0, 0).
- With zero fields the address is `base + i·s0 + j·e`, which is consistent with PZ-1.
- `LOAD.2D` replaces the valid region of `dst` with `(rows_valid, cols_valid)`. There is no union.
- No implementation checks the fields or `region.shape`, and none faults on them.
- `STORE.2D` `wide` changes only the column limit (4·T_N); `col0` is independent of it.

### 4.3 Where they disagree

| # | Disagreement | Consequence |
|---|---|---|
| X-1 | **Column step.** The simulator and RTL data paths use the element size and ignore s1. The compilers' ordering footprints use s1, per element when s1 ≠ e | identical only when s1 = e, which is all that any compiler emits today. For s1 ≠ e (including s1 = 0, the broadcast §3 permits) the hardware and the compiler's footprint disagree |
| X-2 | **Gating.** The native M1 path, the legacy compiler and hand-written native tests emit nonzero fields (for example `docs/m1-ir-examples/gemm_64x128x256.L5-isa.mlir`: `col0 = 128`, `row0 = 128`). The M2-B path refuses them | the M1 and legacy emissions depend on the unratified DRAM-side reading. They are outside PZ-1 and outside any ISA grant. This is recorded for the compiler owner; it is not a ruling on their releases |
| X-3 | **f4 formats.** The simulator asserts `col0 = 0` for `f4.r16`; the RTL accepts any `col0` | block-scaled `col0 ≠ 0` has no common reading |
| X-4 | **`LOAD.3D`.** The simulator and RTL execute it as `LOAD.2D` (s2, d2 unused; the simulator comment "folded into row0/col0 by the assembler" is not implemented in `asm.py`). The legacy compiler uses the whole region as its footprint | see §7 |

## 5. The exact remaining normative decisions

| # | Decision | Needs Architecture input? |
|---|---|---|
| **D-1** | Coordinate space of `row0`/`col0` for `LOAD.2D` and `STORE.2D`: DRAM side (block origin in the region) or tile side | **yes.** The ISA's own precedents conflict (§1), and `aix-arch` has no contract text. This is the architecture contract of the DMA instruction |
| **D-2** | Units: `row0` in rows of s0 and `col0` in elements (DRAM side) | follows D-1 |
| **D-3** | The column step of a 2-D region: s1, or the element size with s1 required to equal it | **yes.** §3 permits any stride, including zero, but both executing implementations ignore s1. It is a region-descriptor contract question that G-4 exposes, and it affects the zero-offset case too |
| **D-4** | Bounds: `row0 + rows_valid ≤ d0` and `col0 + cols_valid ≤ d1` required (illegal otherwise), or not specified | ISA owner. Recommended: **not specified** beyond them, with no fault, consistent with §10 and §8.6.4's open "accesses beyond `region.shape`" |
| **D-5** | Block-scaled qualifiers with `col0 ≠ 0` | ISA owner. Recommended: not specified in this step (X-3) |
| **D-6** | `STORE.2D` with `wide = 1`: `col0` offsets the DRAM block as for `wide = 0`; the tile is read from column 0 of the `[T_M, 4·T_N]` view | follows D-1 |
| **D-7** | §8.6.4 accessed bytes for the decided forms | none: they follow mechanically once D-1 to D-3 are fixed |

## 6. Minimal proposed clarification (wording draft; not applied)

The draft is in two independent steps, so that the bounded case does not wait for the general one.

### Step 1: zero offsets (would replace PZ-1; needs D-3 only for its column step)

> *`row0` and `col0` of `LOAD.2D` and `STORE.2D` (proposed step 1; an erratum number is assigned only if the owner authorizes application).* Let e be the element size of the region's
> dense qualifier (`bf16` 2, `f32` 4, `i32` 4, `f8.t` 1 bytes), and let `stride[1] = e`. With `row0 = 0` and `col0 = 0`,
> tile element (i, j) for i < `rows_valid` and j < `cols_valid` corresponds to the DRAM element at
> `base + i·stride[0] + j·e`. `LOAD.2D` writes those elements into `dst` and sets its valid region to
> `(rows_valid, cols_valid)`; `STORE.2D` writes them from `src`. These are the accessed bytes of §8.6.4. Not specified by
> this paragraph: any nonzero `row0` or `col0`; `stride[1] ≠ e`; block-scaled qualifiers; `rows_valid > shape[0]` or
> `cols_valid > shape[1]`; `LOAD.3D`.

If Architecture answers D-3 as "s1 is honoured", replace `j·e` with `j·stride[1]`, and the condition `stride[1] = e` is
dropped. The step must then carry an RTL and simulator non-conformance for s1 ≠ e, so the recommendation is to keep
the condition.

### Step 2: nonzero offsets (DRAM-side reading; only if Architecture confirms D-1)

> With the same conditions, for any `row0` and `col0`, tile element (i, j) corresponds to the DRAM element at
> `base + (row0 + i)·stride[0] + (col0 + j)·e`. `row0` counts rows and `col0` counts elements. The tile is accessed from
> element (0, 0); the fields do not offset it. The valid region of a `LOAD.2D` `dst` becomes `(rows_valid, cols_valid)`.
> For `STORE.2D` with `wide = 1` the same holds, with j < `cols_valid` ≤ 4·T_N over the `[T_M, 4·T_N]` view (§6.5). Not
> specified: `row0 + rows_valid > shape[0]`, `col0 + cols_valid > shape[1]`, `stride[1] ≠ e`, block-scaled qualifiers
> with `col0 ≠ 0`, and `LOAD.3D`.

**Metadata consequences (later, not now):**
- The `extent` facts of `LOAD.2D`/`STORE.2D` would get established cases for the decided forms, and the
  `valid_region` fact of `LOAD.2D` `dst` an established `(rows_valid, cols_valid)` for them.
- G-4's title would be narrowed, and the `LOAD.3D` facts would keep G-4.
- No schema change appears to be needed, but this is not yet checked against schema 0.2.0's expressiveness for
  field-conditioned extents. That check belongs to a later CP-3 assessment.

## 7. `LOAD.3D` is a separate question

`LOAD.3D` is "As `LOAD.2D` with a third stride (head/page dimension)" (§5.1). §3 says it uses all three dimensions.
§8.6.4 names "the third dimension of `LOAD.3D`" as open. Nothing states:
- how d2/s2 combine with the 2-D block;
- which tile rows the third index fills;
- whether `row0`/`col0` index the 3-D region's first two dimensions.

Both executing implementations ignore s2 and d2 entirely (X-4). **This package proposes nothing for `LOAD.3D`.** Steps 1
and 2 exclude it explicitly, and its metadata facts would keep G-4. A separate decision is needed, and it should be
taken with Architecture: paged-KV and head-gather semantics are a DMA contract, not a clarification.

## 8. PZ-1 (bounded) versus general nonzero offsets

| | PZ-1 (now) | Step 1 | Step 2 |
|---|---|---|---|
| Scope | the bounded M2-B-0 stream only; provisional ISA authorization; not ISA text | every program; ISA text | every program; ISA text |
| Forms | `row0 = col0 = 0` | `row0 = col0 = 0`, dense, `stride[1] = e` | nonzero offsets, dense, `stride[1] = e` |
| Depends on D-1 | no (both readings coincide at zero) | no | **yes** |
| Depends on D-3 | implicitly (its stream uses stride `[256, 2]`, s1 = e) | yes | yes |
| Implementation impact | none | none found (§4.2) | none for the simulator and RTL. The compiler's ordering footprints already use this formula when s1 = e |
| Retires | — | PZ-1 (after a coverage check against its stream: per-block descriptors with stride `[256, 2]`, bf16, zero fields) | LM-0b-style offsets would become expressible. No grant is implied before application |

**Step 1 can proceed without Architecture's D-1 answer.** If the owner prefers, it can proceed under the condition
`stride[1] = e` without waiting for D-3 either, because that condition excludes the disputed forms.

## 9. Downstream compatibility

| Consumer | Step 1 | Step 2 (DRAM side) | If D-1 were tile side instead |
|---|---|---|---|
| Reference simulator, RTL | consistent | consistent (dense, s1 = e); `f4.r16` difference excluded | **both non-conformant** for every nonzero field |
| Native compiler, M2-B path | consistent; PZ-1 citation can move to ISA text | gains permission it does not currently use | unaffected (emits zeros) |
| Native compiler, M1 path; legacy compiler and goldens (`row0 = 128j`, GEMM offsets) | unchanged: still outside ISA text | their emissions become conformant where in bounds and s1 = e | **all non-conformant**, and the goldens' oracle convention would be wrong |
| Ordering verifiers (native, legacy, RTL E8 monitor) | consistent | consistent for s1 = e. For s1 ≠ e they would be conservative supersets, or incorrect, depending on D-3 | footprints wrong |
| Encoding, `ISA_VERSION`, schema | unchanged | unchanged | unchanged |

**Observation for the compiler owner, informational and not an instruction.** The native M1 path and the legacy
compiler emit nonzero `row0`/`col0` today without a G-4 gate. Those streams rely on a reading that no ISA text or grant
covers. Under WP21 the owner keeps G-4-dependent forms out of implementation until the ISA permits them.

## 10. Requests

| # | To | Request |
|---|---|---|
| G4-A1 | Architecture | **D-1:** is the architectural contract of `row0`/`col0` on `LOAD.2D`/`STORE.2D` a DRAM-side block origin (rows of s0, element columns), or a tile-side offset? |
| G4-A2 | Architecture | **D-3:** is s1 of a 2-D region part of the DMA contract (non-unit or zero column stride), or must s1 equal the element size for `LOAD.2D`/`STORE.2D`? |
| G4-O1 | ISA owner | Whether to prepare Step 1 as an E17 candidate now (independent of G4-A1); D-4 and D-5 dispositions |
| G4-O2 | ISA owner | Whether Step 2 is prepared after G4-A1 |
| — | — | `LOAD.3D`: a separate later package, with Architecture (§7) |
