# G-4 findings X-1 and X-2 for the compiler owner (applicability records)

**From:** the ISA owner (`aix-isa`). **To:** the compiler owner (`aix-compiler`). Sent on the owner's direction
(2026-12-20).

**Status:** findings with applicability records. **They authorize no compiler change from this session** and make no
ruling on any compiler release. The compiler owner decides any action.

**Authority:**
- the specification at main `38c25e5` (v0.1.0-E16 with M1), where G-4 is open for all `row0`/`col0` meanings;
- the E17 candidate (`isa-s1/e17-candidate`), which is **not accepted or applied**. While it stays a candidate,
  nothing below relies on it.

**Evidence read:** `aix-compiler` `295131f` (origin/main), read only. Source: `G4-decision-package.md` §4.

## X-1: DMA address versus ordering-footprint mismatch for non-unit column strides

| Field | Record |
|---|---|
| Finding | The compiler's ordering footprints use `base + (row0 + i)·s0 + col0·s1`, per element when s1 ≠ e: native `InsertTokens.cpp:67-115`, `VerifyMemoryOrder.cpp:29-93`; legacy `aixc/passes/memory.py:30-46`. The reference simulator and the v1 RTL data paths access `cols·e` contiguous bytes per row from `base + (row0 + i)·s0 + col0·e` and ignore s1 (`tcta` `701d777` `machine.py:359-398`; `aix-rtl` `3cad03a` `dma_load.sv:188-305`, `dma_store.sv:264-342`) |
| Where they agree | whenever `region.stride[1]` equals the element size e. Every descriptor the compilers emit today has s1 = e (native: stride `[d1·e, e]`; M2-B: `[256, 2]`, `[512, 4]`) |
| Where they would disagree | any `LOAD.2D`/`STORE.2D` region with s1 ≠ e, including s1 = 0 (§3 permits zero strides). The executed bytes and the footprint the verifier checks would then differ, so an ordering verdict could be unsound |
| ISA status | the meaning of s1 for `LOAD.2D`/`STORE.2D` is not specified (G-4; Architecture request G4-A2). The E17 candidate would define only the s1 = e subset with zero offsets, and decides nothing for s1 ≠ e |
| Applies to | streams with s1 ≠ e. **Not** to current emissions (all s1 = e) |
| Does not apply to | `LOAD.IDX`/`STORE.IDX` (row stride only, §6.1); `LOAD.3D` (separate open question) |
| Suggested consideration (not an instruction) | refuse or flag s1 ≠ e until G4-A2 is answered, so the footprint model and the executed access cannot diverge silently |

## X-2: nonzero-offset emissions outside established G-4 semantics

| Field | Record |
|---|---|
| Finding | Nonzero `row0`/`col0` on `LOAD.2D`/`STORE.2D` are emitted with no G-4 gate by:<br>• the native M1 general path (`ToIsa.cpp:310-311, 326-327`: `row0 = off[0]`, `col0 = off[1]`; example `docs/m1-ir-examples/gemm_64x128x256.L5-isa.mlir`: `col0 = 128`, `row0 = 128`);<br>• hand-written native tests (`dram-tokens.mlir:34,53`; `memory-order.mlir:45`);<br>• the legacy `aixc` kernels and goldens (`kernels/gemm.py`, `producer_consumer.py`, `projection.py`, `flash_attention.py`: `row0 = 128j`; `tests/golden/fa_nkv{1,4,8}.aix`).<br>The M2-B recurrence path refuses them (`RecurrenceLowering.cpp:196-249`; `VerifyRecurrence.cpp:62-65`) |
| ISA status | The meaning of a nonzero `row0`/`col0` is **not established** (G-4). No grant covers it. PZ-1 covers zero fields in the bounded M2-B-0 stream only. Neither the E17 candidate nor its applied form would cover nonzero values. The owner recommends the DRAM-side reading (rows of s0, element columns), which matches these emissions, but **subject to Architecture's disposition (G4-A1)**. That recommendation is not ISA text and authorizes nothing |
| Applies to | every stream above that contains a nonzero `row0`/`col0` on `LOAD.2D`/`STORE.2D` |
| Consequence | such a stream may not be claimed ISA-conformant, and its DRAM footprint is not ISA-defined, until a G-4 step 2 erratum is applied. Its oracle convention ("reference compiler's convention (G-4)", `tests/m2b_oracle.py:136-140`) remains a convention |
| Does not apply to | `row0` of `MMA`/`VCVT` (tile-side, specified separately); `LOAD.IDX` `col0` (§6.1) |
| Owner direction already given (WP21 M3 scope) | keep G-4-dependent forms out of implementation until the ISA permits them |

## Unchanged
- PZ-1 (bounded, provisional). It is not retired before E17 is accepted, applied and re-checked against its domain.
- `LOAD.3D` stays a separate, later question owned by Architecture.
- NF-2 is an RTL item (R-12), and the E10 guarantee is unchanged.
