# PZ-1 retirement check against applied E17

**Result: PZ-1 is retired.** Every previously authorized instance is covered by the applied text of §6.7 (E17).
G-4 is **not** retired as a whole.

## 1. Pins

| Object | Pin |
|---|---|
| Applied ISA | main **`881e4aa872aee87838d69818c0a6b3073129fa0f`** (v0.1.0-E17), spec blob `dd488b85305da7abc9ddc84f44a94c800aa04c18`, SHA-256 `c839f68d…b4e9c8`; §6.7 |
| Grant | PZ-1, `application/pinned-authorization-record.md` §4 (bounded M2-B-0 stream, §2). Descriptor plan `aix-compiler` `a127fbd5` `docs/m2b-a0-record.md` §6 |
| Compiler revision checked | `aix-compiler` `origin/main` **`9361ef378742`** (the then-current revision, read only), `mlir/lib/Transforms/RecurrenceLowering.cpp`. Since `295131f` (the revision used for the candidate's table) that file and `Recurrence.cpp` changed only in reporting strings: PA citations now point to E16 and E10. Emission, region construction and the D3/D6 checks are unchanged |

## 2. The authorized domain, and how it is bounded

The grant fixes the stream:
- one function, one head, one 64-row Q tile, d = 128, `f32` output;
- K and V blocks of 128 rows, n ∈ {1, 2, 4, 8}, static;
- full tiles; `row0 = col0 = wide = 0` everywhere.

Plan `a127fbd5` §6 fixes the K and V descriptors (base = tensor base + 32768·j, shape [128, 128], `bf16`, stride
[256, 2]) and gives Q and O one descriptor each.

The Q and O descriptors are fixed by the compiler's own limits on what it accepts. On every input the lowering
accepts:

| Limit (`9361ef3`) | Consequence |
|---|---|
| `RecurrenceLowering.cpp` D3: "a load reads the whole Q or one block of K or V"; "a K or V block starts at row 128 j …, column 0"; "a K or V block is a unit-stride [128, 128] view"; "the store writes the whole O, at an explicit DRAM base" | Q view = the whole `[64, 128]` `bf16` argument; O view = the whole `[64, 128]` `f32` result; K/V views = `[128, 128]` blocks at row 128·j |
| D6: "LOAD.2D with row0 = col0 = 0 only"; "STORE.2D with row0 = col0 = 0 only"; "at most 2 + 2n descriptors" | the fields are always zero |
| `region()`: e = 2 for `bf16` and 4 for `f32`; `stride = [dimSize(1)·e, e]`; `shape = {rows, cols}` of the view; base = root base + `off0·stride[0]` + `off1·e` | s1 = e, and the shape equals the extents |
| `LoadOp`/`StoreOp` are created with `(0, 0, rows, cols)` of the view | extents = shape, so they are in bounds |
| tiles: Q in INP slot 0 `[64, 128]`; K/V in WGT slots 0 to 3 `[128, 128]`; O in ACC slot 1 `[64, 128]` | extents within the tile shape |

## 3. Coverage against applied §6.7 item 1

| Instance | Pair (§6.7) | `stride[1] = e` | 1 ≤ extent ≤ `shape` | ≤ tile shape | Store row condition | Covered |
|---|---|---|---|---|---|---|
| Q: `LOAD.2D`, `[64, 128]` from base 0, stride [256, 2] | `bf16` → INP ✓ | 2 = 2 ✓ | 64 ≤ 64, 128 ≤ 128 ✓ | INP [64, 128] ✓ | — | **yes** |
| K_j: `LOAD.2D`, j < n, `[128, 128]` from kB + 32768·j, stride [256, 2] | `bf16` → WGT ✓ | ✓ | ✓ | WGT [128, 128] ✓ | — | **yes** |
| V_j: `LOAD.2D`, j < n, `[128, 128]` from vB + 32768·j, stride [256, 2] | `bf16` → WGT ✓ | ✓ | ✓ | ✓ | — | **yes** |
| O: `STORE.2D`, `[64, 128]` at oB, stride [512, 4], `wide = 0` | `f32` from ACC (FP32) ✓ | 4 = 4 ✓ | ✓ | ACC [64, 128] ✓ | 512 ≥ 128·4 ✓ | **yes** |

- **No loop-variant fields:** the stream is static (OEC-1).
- **Alignment:** every base is a multiple of 4096. §6.7 imposes no alignment requirement in any case.
- **What §6.7 states for these instances** (items 2 and 3):
  - the address relation `base + i·stride[0] + j·e`, which is PZ-1's "no offset … exactly the elements the
    descriptor and the fields select", with the select rule made explicit;
  - the exact accessed-byte set, which PZ-1 did not state.
- **Conclusion:** PZ-1 grants nothing on this domain that §6.7 does not state.

## 4. Disposition

- **PZ-1 retired**, effective main `881e4aa`. The ISA basis for zero-offset `LOAD.2D`/`STORE.2D` in the stream is now
  §6.7 (E17).
- **No residual dependency.** A later compiler revision that changes descriptor construction is governed by §6.7's
  membership rule (CA17-1), not by PZ-1.
- **Unchanged:**
  - G-4 for every form outside §6.7: nonzero offsets, non-unit column strides, D-4, D-5, `wide` store, `LOAD.3D`;
  - Step 2, which stays gated on G4-A1 and G4-A2;
  - XP-6 fail-closed metadata.
