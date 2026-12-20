# AIX — Tile ISA Specification v0.1.0

Status: **v0.1.0, frozen**. Date: 2026-12-06. Changes from here need a numbered erratum in §16.

Specification revision: **v0.1.0-E8** (2026-12-18): erratum E8 applied (§8.6, with consequent edits to §1, §5.6, §5.7, §8.1, §8.2, §8.4, §8.5, §10, §11.2). The text before E8 is the specification at commit `773075f`, which remains revision v0.1.0 and keeps its meaning. E8 changes no instruction, opcode, token edge or binary encoding; the encoding version (1) and `ISA_VERSION` (0.1.0) are unchanged. Binary compatibility does not imply an unchanged conformance status: a stream with an unordered DRAM conflict (§8.6.4) encodes and executes as before and is not conformant under v0.1.0-E8.

Specification revision: **v0.1.0-E9** (2026-12-18): erratum E9 (access-table reconciliation) applied on top of v0.1.0-E8. Revision v0.1.0-E8 is the specification at commit `6931515` and keeps its meaning. E9 changes no instruction, opcode, field, token edge or binary encoding; encoding version and `ISA_VERSION` are unchanged. This is the current revision.

Specification revision: **v0.1.0-E10** (2026-12-19): erratum E10 (SFU accuracy measurement, `VEXP2` cutoff, special values, maximum) applied on top of v0.1.0-E9 (§5.3, §9; new §9.1). Revision v0.1.0-E9 is the specification at commit `6783f6a` and keeps its meaning. E10 changes no instruction, opcode, field, token edge or binary encoding; encoding version and `ISA_VERSION` are unchanged.

Specification revision: **v0.1.0-E11** (2026-12-19): erratum E11 (`MMA` with no output columns, raised as K-3) applied on top of v0.1.0-E10 (§5.4; exceptions to §2.1 and to the §5.4 `row0` union for this form only). Revision v0.1.0-E10 is the specification at commit `6371210` and keeps its meaning. E11 changes no instruction, opcode, field, token edge, fault code or binary encoding.

Specification revision: **v0.1.0-E12** (2026-12-19): erratum E12 (bounded `VFILL` semantics) applied on top of v0.1.0-E11 (§5.3). Revision v0.1.0-E11 is the specification at commit `fd9dd86` and keeps its meaning. E12 changes no opcode, field, token edge, fault code or binary encoding.

Specification revision: **v0.1.0-E13** (2026-12-19): erratum E13 (ordering of conflicting cross-queue tile writes; tile access classification for ordering) applied on top of v0.1.0-E12 (§8.2, §8.4). Revision v0.1.0-E12 is the specification at commit `ec0aca6` and keeps its meaning. E13 changes no instruction, opcode, field, token edge, fault code or binary encoding.

Specification revision: **v0.1.0-E14** (2026-12-20): erratum E14 (fault latching, reset and the core recovery boundary; formerly E-RR) applied on top of v0.1.0-E13 (§10; new §10.1 to §10.5). Revision v0.1.0-E13 is the specification at commit `01f24a3` and keeps its meaning. E14 changes no instruction, opcode, field, token edge, fault code, status-word field or binary encoding.

Specification revision: **v0.1.0-E15** (2026-12-20): erratum E15 (informative correction of the accuracy statement of E5; §9 new informative bullet) applied on top of v0.1.0-E14. Revision v0.1.0-E14 is the specification at commit `153e077` and keeps its meaning. E15 changes no normative text, no numerical result, no instruction, opcode, field, token edge, fault code or binary encoding.

Specification revision: **v0.1.0-E16** (2026-12-20): erratum E16 (tile state: full tiles and per-row vectors, `P-ready` transitions, valid regions for full tiles and per-row vectors, per-row results, the `MMA.T` index meaning; formerly E-S1D9) applied on top of v0.1.0-E15 (§2.1, §5.4, §6.3; new §6.6; an editorial reference in §5.3). Revision v0.1.0-E15 is the specification at commit `d9b7f86` and keeps its meaning. E16 changes no instruction, opcode, field, token edge, fault code or binary encoding.

Specification revision: **v0.1.0-E17** (2026-12-20): erratum E17 (the addressing of a defined zero-offset subset of `LOAD.2D` and `STORE.2D`; G-4 step 1) applied on top of v0.1.0-E16 (new §6.7; references in §5.1, §5.2 and §8.6.4). Revision v0.1.0-E16 is the specification at commit `46b8cee` and keeps its meaning. E17 changes no instruction, opcode, field, token edge, fault code or binary encoding.

Provenance: AIX ISA v0.1.0 is the TCTA ISA v0.1.5 (Gate 1 frozen 2026-10-29) with errata E1–E7 applied, carried into the verda-silicon repositories under the AIX name. The TCTA version history (v0.1.1 `LOOP r, step`, the `VGATE` ACC operand and the `i32` store qualifier; v0.1.2 per-level loop increments, LOAD↔STORE edges, f32 gathers into ACC, the free-sync issue rule; v0.1.3 the ACC→WGT/INP move, `VCOPY`, the multiplicative mask mode, ACC-resident masks, row-offset writes into STATE/ACC; v0.1.4 the §11 descriptor after the cycle model; v0.1.5 config C as 4 cores × one 64×64 array, the arbiter policy, SFU lanes, the gather window) is summarised in §15; the phase reports it cites live in the TCTA repository. The normative encoding is `python/aix_isa/encoding.py` in aix-isa; the functional simulator is aix-sim; the v1 core is aix-rtl.
Owner: aix-isa. Consumers: aix-sim (functional simulator, cycle model), aix-compiler (tensorize + token insertion), aix-rtl, aix-runtime.

This document defines instruction semantics, scratchpad names, data types and the synchronization model. It does not define latency, bandwidth, bank counts, queue depths or encodings beyond what the compiler must know. Those belong to the microarchitecture and are runtime-discoverable parameters (§11).

---

## 0. Design decisions this version encodes

| # | Decision | Section |
|---|---|---|
| D1 | Decode-first machine; prefill supported, not optimized | §1 |
| D2 | Tile is the unit of addressing and of every dependency token; no byte addressing of scratchpads | §2, §3 |
| D3 | Five decoupled queues (LOAD, MMA, VEC, STORE, COMM); ordering only by explicit PUSH/POP tokens | §2, §8 |
| D4 | `LOAD.IDX` is row-granular (rows are multiples of 64 B); tile-granular gather is the degenerate case | §6.1 |
| D5 | Block-scaled formats (MXFP4, FP8 block, FP4 KV) are dequantized by the DMA on ingress, selected by a dtype qualifier on LOAD/STORE; scales are never a separate operand in v1 | §4, §6.1 |
| D6 | Index lists are VEC scratchpad tiles with their own tokens; the VEC→LOAD edge exists in the token graph | §5.3, §8.1 |
| D7 | MMA may take its A operand from ACC (P tile written in place by VEC) | §6.3 |
| D8 | Triangular solve is a VEC/MMA sequence; no TRSV instruction | §6.4 |
| D9 | Reserved for v2: `MMA.MX` (array-native block scales), scoreboard mode (tokens become assertions) | §13 |

---

## 1. Machine model

The accelerator is a decoupled access/execute tile processor. A kernel is a linear instruction stream, partitioned by the front end into five in-order queues that execute independently:

| Queue | Executes | Reads scratchpads | Writes scratchpads |
|---|---|---|---|
| LOAD | `LOAD.*` | VEC (index tiles only) | INP, WGT, VEC, STATE (`LOAD.2D`/`LOAD.3D`), ACC (`LOAD.IDX` only; E9) |
| MMA | `MMA.*` | INP, WGT, ACC, VEC (mask; E9), STATE | ACC, STATE |
| VEC | `V*`, SFU ops | ACC, VEC, STATE | ACC, VEC, STATE, INP, WGT (`VCVT` only; E9) |
| STORE | `STORE.*` | ACC, VEC | — |
| COMM | `SEND`, `RECV` | INP, WGT, VEC, ACC | INP, WGT, VEC |

The COMM row is defined by the ISA and not implemented by the v1 core (E6, E9). This table is the queue-level summary of the per-instruction operand domains of §5; those domains are the primary statement (E9).

Control instructions (`LOOP`, `ENDLOOP`, `FINISH`, `SET*`) are executed by the front end and affect all queues.

There is **no implicit ordering** between queues. A read of a tile written by another queue without an intervening token pair is a programming error; the functional simulator faults on it (§8.4), the RTL may return stale data.

Within one queue, instructions execute in program order and later instructions observe earlier ones. This includes DRAM (§8.6.4). An implementation may overlap instructions of one queue where that cannot be observed (§8.6.2). Order between instructions of different queues, DRAM accesses included, exists only where tokens establish it (§8.6.3).

---

## 2. Tiles and scratchpads

### 2.1 Tile

A tile is a 2-D array of elements, `[rows, cols]`, stored in one scratchpad at one tile index. Every instruction operand that names scratchpad data is a tile reference:

```
tref := (scratchpad, index)
```

Tile shapes are per scratchpad (§2.2). Partial tiles are expressed by `rows_valid`/`cols_valid` fields on the instruction, not by a different tile shape. Elements outside the valid region are undefined after the instruction (except for an `MMA` with no output columns, §5.4, erratum E11).

*Full tile; per-row vector (erratum E16).*
- A tile is **full** when its valid region is its whole tile shape (§2.2): `[T_M, T_K]` for INP, `[T_K, T_N]` for WGT, `[T_M, T_N]` for ACC (one slot), `[T_M, T_V]` for a 2-D VEC tile, and `[T_S, T_S]` for STATE.
- A **per-row vector of M rows** is a 2-D VEC tile whose valid region is `(M, 1)`. Element `(r, 0)` holds the value for row r.
- In §5.3, `vec[r]` denotes element `(r, 0)` of a per-row vector.

*Valid regions for full tiles and per-row vectors (erratum E16).* These rules hold where the operands named are full or are per-row vectors. Other valid regions remain unspecified (TS-2).
1. `VSUB`, `VMUL`, `VADD`, `VMAX`, `VNEG`, `VEXP2` (fused forms included), `VRCP`, `VLOG2`, `VSIGMOID`, `VSCALE_ACC` (`wide = 0`) and in-place `VCVT` leave the valid region of their in-place operand unchanged.
2. `VCOPY dst, src` sets the valid region of `dst` to that of `src`.
3. `VROWMAX`, `VROWSUM` and `VEXP2.SUM` follow §6.6.
4. `MMA` and `MMA.T` with `row0 = 0` and `wide = 0`, with `a` and `b` full (and `acc` full if `accumulate = 1`), leave `acc` full (`[T_M, T_N]`). For `MMA.T` this rule needs T_K = T_N (§5.4).

### 2.2 Scratchpads

| Name | Element type | Tile shape | Purpose | Written by | Read by |
|---|---|---|---|---|---|
| INP | BF16 | `[T_M, T_K]` | A operands: activations, P (if not in ACC), chunk inputs | LOAD, VEC, COMM | MMA, COMM |
| WGT | BF16 | `[T_K, T_N]` | B operands: weights, K, V | LOAD, VEC (`VCVT` only; E9), COMM | MMA, COMM |
| ACC | FP32 | `[T_M, T_N]` | Accumulators; also holds P after in-place VEC write | MMA, VEC, LOAD (`LOAD.IDX` only; E9) | VEC, STORE, MMA (A operand, §6.3), COMM |
| VEC | FP32 or INT32 | `[T_M, T_V]` (2-D) or `[1, T_VR]` (row) | Row statistics, masks, gates, rescale factors, **index lists**, router scores | LOAD, VEC, COMM (`RECV`; E9) | VEC, MMA (mask port; E9), LOAD (index), STORE, COMM |
| STATE | FP32 | `[T_S, T_S]` | Resident recurrent state (KDA S) | MMA, VEC, LOAD (`LOAD.2D`/`LOAD.3D`; E9) | MMA, VEC |

COMM entries are defined by the ISA and not implemented by the v1 core (E6, E9). The "written by / read by" columns are the scratchpad-level summary of the operand domains of §5 (E9).

VEC has two tile kinds. A **2-D VEC tile** is `[T_M, T_V]` and holds per-row vectors (one value per ACC row, or a mask). A **row tile** is `[1, T_VR]` with `T_VR ≥ T_V` (v1: `T_VR = 512`) and holds one long vector: router scores over all experts, a top-k index list, an accept mask. `VTOPK` writes row tiles; `LOAD.IDX` reads them. A slot is either kind; the kind is fixed per slot by the device descriptor.

`T_M, T_K, T_N, T_V, T_S` and the number of tile slots per scratchpad are implementation parameters (§11). The v1 reference configuration is `T_M = 64, T_K = 128, T_N = 128, T_V = 64, T_S = 128`, with ACC additionally supporting a `[64, 512]` wide tile for MLA decode (`ACC.W`, 4 consecutive ACC slots treated as one tile by `MMA` with `wide=1`).

Bank assignment is invisible to the ISA. The runtime chooses tile indices; the hardware chooses banks.

### 2.3 Element types

| Code | Type | Bits | Where it may appear |
|---|---|---|---|
| `bf16` | BFloat16 | 16 | INP, WGT, DRAM |
| `f32` | IEEE binary32 | 32 | ACC, VEC, STATE, DRAM |
| `i32` | signed 32-bit integer | 32 | VEC (index tiles, counts) |
| `f8` | FP8 E4M3 (per-tensor or block-scaled, §4) | 8 | DRAM only (dequantized on LOAD) |
| `f4` | FP4 E2M1 (block-scaled, §4) | 4 | DRAM only (dequantized on LOAD) |

The array consumes BF16 only in v1. FP8 and FP4 exist as DRAM formats and are converted by the DMA (§4).

---

## 3. Addressing DRAM

DRAM operands are described by a **region descriptor**:

```
region := { base: u64, dtype: dtype_q, shape: [d0, d1, d2], stride: [s0, s1, s2] (bytes) }
```

`LOAD.2D` / `STORE.2D` use `d0 × d1`; `LOAD.3D` uses all three (head gather, paged KV). Strides are in bytes and may be zero (broadcast). `base` is a device virtual address; translation (page tables for paged KV) is done by the DMA and is invisible to the ISA except for the fault codes in §10.

---

## 4. Data-type qualifiers (dequant on ingress)

A `dtype_q` qualifier on every `LOAD.*` and `STORE.*` names the DRAM format and how it is converted to the scratchpad's element type. This is the only place block scales appear in the ISA.

| Qualifier | DRAM layout | Conversion on LOAD | Allowed destinations |
|---|---|---|---|
| `bf16` | BF16 | none | INP, WGT |
| `f32` | FP32 | none; or `f32→bf16` convert if dest is INP/WGT | INP, WGT, VEC, STATE |
| `i32` | INT32 | none | VEC |
| `f8.t` | FP8 E4M3, one FP32 scale per tensor (scale in descriptor) | `x × s` → BF16 | INP, WGT |
| `f8.b32` | FP8 E4M3, UE8M0 scale per 32×32 block, scales stored after the block grid | `x × 2^e` → BF16 | WGT |
| `f4.b32` | FP4 E2M1 packed 2/byte, UE8M0 scale per 32×32 block | `x × 2^e` → BF16 | WGT |
| `f4.r16` | FP4 E2M1 packed, one E4M3 scale per 16 consecutive channels in a row (KV cache layout) | `x × s` → BF16 | WGT (K/V rows via `LOAD.IDX`) |

Rules:
- Scale-block geometry is part of the qualifier, not of the descriptor, so the compiler cannot produce a load that the DMA cannot parse.
- `STORE.*` supports `bf16`, `f32` and `i32` destinations in v1 (`i32` for index rows and counts), plus `f4.r16` for writing new KV entries (quantization on egress, scale computed per 16 channels, round-to-nearest-even).
- The DRAM layout for each block-scaled format is normative and given in Appendix A. Padding to 64-byte rows is mandatory for formats used with `LOAD.IDX` (§6.1).
- Dequantized values are exact BF16 roundings of `x × scale`; the simulator is the reference.
- *Open (E9):* §5.1 permits an ACC destination for `LOAD.IDX` ("an ACC/VEC destination keeps FP32"), but no row of the table above lists ACC as an allowed destination. Which qualifiers are legal for `LOAD.IDX` into ACC is not specified; E9 does not decide it.

---

## 5. Instruction classes

Operand notation: `tref` tile reference; `region` DRAM descriptor; `imm` immediate; `r` front-end register (32-bit, 16 registers `R0–R15`); `q` a qualifier.

### 5.1 LOAD queue

| Instruction | Operands | Semantics |
|---|---|---|
| `LOAD.2D dst, region, q, rows_valid, cols_valid` | dst ∈ INP/WGT/VEC/STATE | Copy a `[rows_valid, cols_valid]` block from DRAM into `dst`, converting per `q`. |
| `LOAD.3D dst, region, q, rows_valid, cols_valid` | as above | As `LOAD.2D` with a third stride (head/page dimension). |

`LOAD.2D` and `LOAD.3D` also carry encoded `row0` and `col0` fields (§12). Their addressing meaning is not specified in v0.1 (open item G-4; §8.6.4); E9 records only that they exist. Erratum E17 states the addressing of a defined zero-offset subset of `LOAD.2D` (§6.7); it states nothing for `LOAD.3D`.
| `LOAD.IDX dst, region, idx, q, nrows, row_bytes, col0, cols_valid` | dst ∈ INP/WGT/ACC/VEC; idx ∈ VEC (i32 row tile) | Row gather, §6.1. `col0`/`cols_valid` select the column window of each gathered row that lands in `dst`. Rows are rounded to BF16 only for INP/WGT; an ACC/VEC destination keeps FP32 (partial-sum combine). |

### 5.2 STORE queue

| Instruction | Operands | Semantics |
|---|---|---|
| `STORE.2D src, region, q, rows_valid, cols_valid` | src ∈ ACC/VEC | Write a tile to DRAM, converting per `q`. |
| `STORE.IDX src, region, idx, q, nrows, row_bytes` | src ∈ ACC/VEC; idx ∈ VEC | Row scatter; same index semantics as `LOAD.IDX`. No ordering among rows; duplicate indices are undefined. |

`STORE.2D` also carries encoded `row0` and `col0` fields (§12), whose addressing meaning is not specified in v0.1 (open item G-4; E9), except for the defined zero-offset subset of §6.7 (erratum E17).

### 5.3 VEC queue

Index tiles are ordinary VEC tiles of type `i32` written by `VTOPK` (or loaded by `LOAD.2D ... i32`), consumed by `LOAD.IDX`/`STORE.IDX` after a VEC→LOAD or VEC→STORE token (§8.1).

| Instruction | Operands | Semantics |
|---|---|---|
| `VROWMAX dst, src` | dst ∈ VEC, src ∈ ACC | Per-row max over valid cols. For non-NaN elements the result is the largest element, with −∞ below and +∞ above every finite value. Ties between +0 and −0 give +0 (E6); a row of −0 only gives −0. If any element is a NaN, the result is a NaN (E10; §9 *NaN results*). |
| `VROWSUM dst, src` | dst ∈ VEC, src ∈ ACC | Per-row sum. |
| `VSUB src, vec` / `VMUL src, vec` / `VADD src, vec` / `VMAX src, vec` | src ∈ ACC/VEC in place; vec ∈ VEC per-row or immediate | Row-broadcast elementwise; `VMAX` is the online-softmax `m_new = max(m_old, m_tile)`. `VMAX` (E10): for each element, max(src, vec[r]) (or max(src, imm)); for non-NaN operands the larger operand, ordered as for `VROWMAX`; +0 and −0 give +0, two −0 give −0; if either operand is a NaN, the result is a NaN (§9 *NaN results*). |
| `VSCALE_ACC acc, vec` | acc ∈ ACC (may be `wide`), vec ∈ VEC | `acc[r, :] *= vec[r]` in place (online-softmax O rescale). |
| `VGATE acc, src, op` | src ∈ VEC (2-D tile) or ACC; op ∈ {mul, add, decay} | Elementwise `acc = acc ∘ src`. With `src ∈ ACC` this is the ACC×ACC multiply the SwiGLU gate needs; with a VEC tile it is KDA per-channel gating. |
| `VCVT dst, src, q, row0` | dst ∈ INP/WGT (BF16), ACC/STATE (FP32 move, or BF16 with `q`); src ∈ ACC | **The device-computed-operand path**: converts an ACC tile to BF16 into INP (A operand) or WGT (B operand), so a product of two on-chip results needs no DRAM round trip. With `dst = src` and `q = bf16.inplace`, writes BF16 P into the ACC tile's storage for `MMA` A-from-ACC (§6.3). `row0` places a `T_M`-row result at a row offset of a taller STATE/ACC tile (a `[128,128]` state is written as two halves). |
| `VCOPY dst, src` | same scratchpad kind (VEC→VEC, ACC→ACC) | Exact copy. |
| `VMASK acc, mask_kind, vec` | mask_kind ∈ {causal, band, tile} | Write `−inf` into `acc` per mask; `band` width and `tile` mask come from `vec`. |
| `VTOPK idx, val, src, k, axis` | idx, val ∈ VEC (i32, f32); src ∈ ACC | Top-k along `axis`; writes indices (row-relative or absolute per `SETBASE`) and values. `k ≤ T_V`. |
| `VCOUNT r, idx, bound` | r ∈ R; idx ∈ VEC | Count entries of `idx` in `[0, bound)`; writes a front-end register for `LOOP`. |
| `VSEL dst, a, b, mask` | VEC/ACC | Select. |
| `VNEG src` (E9) | src ∈ ACC/VEC in place | `src = −src` for every element of the valid region: IEEE 754 *negate*, which inverts the sign bit and leaves every other bit unchanged (NaN and ±0 included; exact, no rounding). The valid region is unchanged. Its effect on the `P-ready` attribute of an ACC tile is that of any VEC write into ACC (§6.3, erratum E16). |
| `VFILL dst, imm, rows_valid, cols_valid` (E12) | dst ∈ ACC (one slot) or VEC (2-D tile); 1 ≤ `rows_valid`, `cols_valid` ≤ the tile shape | Writes the binary32 bit pattern of `imm`, unchanged, into rows `[0, rows_valid)` × columns `[0, cols_valid)` of `dst`; sets the valid region to that extent; clears `P-ready` of an ACC `dst`. Domain, illegal forms and handling below. |
| `VEXP2 t` / `VRCP t` / `VLOG2 t` / `VSIGMOID t` | t ∈ ACC/VEC in place | SFU ops, applied to each element of the valid region of `t`; accuracy, the `VEXP2` cutoff and special values as §9 and §9.1 (E10). `VEXP2` optionally fuses `VSUB` (`VEXP2 t, vec` computes `exp2(t − vec[r])`) and `VROWSUM` (`VEXP2.SUM t, vec, dst`). The rounding of the fused subtraction and the values the fused row sum adds are not specified beyond this sentence (E10 defers them). |

**`VFILL` (erratum E12).**

- **Domain.** `dst` is one ACC slot, or a 2-D VEC tile. 1 ≤ `rows_valid` ≤ the number of rows of `dst`'s tile shape, and 1 ≤ `cols_valid` ≤ its number of columns (§2.2). `imm` is any 32-bit pattern, read as an IEEE binary32 value (E1).
- **Semantics.** Within the domain:
  - the instruction writes the 32-bit pattern of `imm`, unchanged, into every element of rows `[0, rows_valid)` and columns `[0, cols_valid)` of `dst`. No conversion and no rounding take place; the sign of zero and every NaN payload are kept bit for bit;
  - the written elements are FP32 elements;
  - after completion, the valid region of `dst` is `(rows_valid, cols_valid)`, and elements outside it are undefined (§2.1);
  - a `VFILL` into an ACC tile clears that tile's `P-ready` attribute at its completion;
  - it accesses no DRAM byte. It writes `dst` for §8.2 and §8.4, and its token obligations are those of any VEC write (E4);
  - it writes one slot. `VFILL` has no `wide` and no `row0` operand (§12); a wide tile needs one `VFILL` per slot.
- **Forms exercised by the reference kernels** (informative; all in the domain): a 2-D VEC tile with `rows_valid = 64`, `cols_valid = 1`, `imm = 0xF149F2CA` (the binary32 value −1.0000000150474662 × 10³⁰); the same with `imm = 0x00000000` (+0); one ACC slot with `rows_valid = 64`, `cols_valid = 128` and `imm = 0x00000000`.
- **Illegal forms.** A `VFILL` whose `dst` is in INP, WGT or STATE, or whose `rows_valid` or `cols_valid` exceeds the tile shape, is illegal.
- **Outside the domain.** A `VFILL` into a VEC row tile, one whose result is meant as INT32 elements, or one with `rows_valid = 0` or `cols_valid = 0` is not specified in v0.1. It is neither legal nor illegal.
- **Handling.** Neither an illegal nor an out-of-domain `VFILL` is a conformant instruction. Its execution is not specified: v0.1 states nothing about its effects, about the state of any tile or DRAM afterwards, about whether later instructions execute, or about the status word. No fault code is assigned to it, and hardware is not required to detect it. A verifier, or the reference simulator in conformance-checking mode, may report it as a diagnostic, which is not a fault code of §10 and not in the status word (as `UNORDERED_DRAM_ACCESS`, §8.4).

### 5.4 MMA queue

| Instruction | Operands | Semantics |
|---|---|---|
| `MMA acc, a, b, accumulate, wide` | acc ∈ ACC/STATE; a ∈ INP or ACC (§6.3); b ∈ WGT | `acc (+)= a × b`. `wide=1` targets `ACC.W`. |
| `MMA.T acc, a, b, accumulate` | as above | `b` is read transposed (for `Q·Kᵀ`). |
| `MMA.MASKED acc, a, b, mask, accumulate, mode, row0` | mask ∈ VEC (2-D, `[T_M, T_V]`) or ACC (`[T_M, T_N]`); mode ∈ {add, mul} | As `MMA` then applies `mask` before writeback: `add` adds `−inf`/0 (softmax masking), `mul` multiplies by 0/1 (the delta-rule triangular products, which must zero, not −inf). A full-width mask lives in ACC. |
| `MMA acc, a, b, accumulate, row0` (addendum) | acc ∈ STATE or ACC with `row0 ∈ {0, T_M, …}` | Writes a `T_M`-row product into rows `[row0, row0+T_M)` of a taller destination; the tile's valid rows grow to cover the union. |

Accumulation is FP32. Inputs are BF16 (A from ACC is read as the BF16 payload written by `VCVT ... inplace`).

*`MMA.T` (erratum E16).* When T_K = T_N, `MMA.T acc, a, b, accumulate` computes acc[i, j] (+)= Σ_{k < K} a[i, k] · b[j, k] for i < M and j < N, where `(M, K)` is the valid region of `a` and `(N, K)` the valid region of `b`, whose columns must equal K (§6.2). Numerics are as for `MMA` (§9, E1, E5, E6). When T_K ≠ T_N, the shapes `MMA.T` accepts are not specified in v0.1. `MMA.T` has no `wide` and no `row0` operand (§12). An A operand from ACC requires `P-ready` (§6.3).

**`MMA` with no output columns (erratum E11).**

1. **Scope and N.** This paragraph applies to an `MMA`, `MMA.T` or `MMA.MASKED` instruction, with `accumulate = 0` or `accumulate = 1`, whose valid region of `b` gives N = 0, **only where the same instruction with N ≥ 1 is legal and its semantics are established by the other provisions of this specification.**
   - N is the number of columns of the valid region of `b`. For `MMA.T`, N is the number of rows of the valid region of `b`, which is read transposed.
   - For `MMA.T` it applies only when T_K = T_N. For `MMA.T` with T_K ≠ T_N it states nothing.
   - It does not establish the legality, addressing or result semantics of any form that the other provisions leave unresolved. In particular it establishes nothing for `MMA.MASKED`, for a `row0` other than 0, for `wide = 1`, for an `a` with no valid rows (M = 0), or for partial-tile operands, beyond the case N = 0 of a form that is otherwise established.
2. **Legality.** An instruction in scope with N = 0 is legal when it meets every requirement that applies to the same instruction with N ≥ 1. These include: the operand domains (§5.4, §6.3); K ≥ 1, and K ≤ 128 under `fixed48` (E6); agreement of K between `a` and `b` (§6.2, §8.4); `P-ready` of an A operand in ACC (§6.3); and the token obligations and tile checks, which apply by operand reference (§8.2, §8.4, E4).
   - **Access classification.** For §8.2 and §8.4 the instruction accesses its operands as the same instruction with N ≥ 1 does: it reads `a`, `b` and any `mask`; it writes `acc` when `accumulate = 0`, and reads and writes `acc` when `accumulate = 1`. This classification states ordering obligations only. It requires no access to any element and no change of any tile attribute, and item 4 is not affected by it.
3. **Zero work.** It computes no element of a product and writes no element of `acc`. No element of `a`, `b`, `mask` or `acc` needs to be read.
4. **Accumulator state.** The data, the valid region and, for `acc` in ACC, the `P-ready` attribute of `acc` are unchanged.
   - Every element keeps its value.
   - Elements that were valid remain valid, and elements that were invalid remain invalid. No new valid element is produced.
   - A `P-ready` `acc` remains `P-ready`, and an `acc` that is not `P-ready` remains not `P-ready`. Being written for §8.2 and §8.4 (item 2) does not clear `P-ready`.
   - Where `wide = 1` is otherwise established, this holds for each of its four slots.

   For this instruction, the last sentence of §2.1 ("Elements outside the valid region are undefined after the instruction") does not apply. Where the `row0` form is otherwise established, its valid-row union ("the tile's valid rows grow to cover the union") does not apply to this instruction.
5. **Completion and ordering.** It is a work instruction for §8.6. Issue, completion (§8.6.1), the producer-prefix rule and same-queue effects (§8.6.2), and happens-before (§8.6.3) apply to it unchanged.
   - Its completion requires no element effect and no attribute effect.
   - After its completion, nothing attributable to it may change architectural state; affect the result of any instruction; or affect any access, by any instruction, to a tile whose reuse §8.2 and §8.6 permit after it.
   - In particular, a later `MMA` computes its result from its own operands.
   - Activity internal to an implementation that has none of these effects is not prohibited by this paragraph.

Not decided by E11: M = 0, K = 0 (still `BAD_SHAPE`, E6), and zero extents of other instructions; whether `MMA.MASKED`, `row0 ≠ 0`, `wide = 1` or a given partial-tile form is established; TS-3 for N ≥ 1; `MMA.T` with T_K ≠ T_N; N for a `wide` product; the `P-ready` transitions of any other instruction; a universal rule that operand reads end at completion.

### 5.5 COMM queue

| Instruction | Operands | Semantics |
|---|---|---|
| `SEND src, chip, dst_tref, nbytes_valid` | src ∈ INP/WGT/VEC/ACC | Transmit a tile to `dst_tref` on `chip`. Completion on the sender means the source tile may be reused. |
| `RECV dst, chip, tag` | dst ∈ INP/WGT/VEC | Block until a tile with `tag` arrives from `chip`; then `PUSH` to the consumer exactly as a `LOAD` would. |
| `RECV.ANY dst, tag, r` | r ← source chip | Receive from any chip; used for ragged combine. |

v1 hardware emulates the link through DRAM between two accelerator instances; the simulator models N chips with latency and bandwidth parameters.

### 5.6 SYNC

| Instruction | Semantics |
|---|---|
| `PUSH q_from → q_to` | Enqueue one token on the FIFO from `q_from` to `q_to`. Issued in `q_from`'s stream after the producing instruction. The token becomes consumable as §8.6.2 defines. |
| `POP q_to ← q_from` | Dequeue one token; blocks `q_to` until available. Issued in `q_to`'s stream before the consuming instruction. |

Valid edges are listed in §8.1. A token carries no payload; it is a promise that the next tile the consumer was told about is ready (or free). Precisely (§8.6, erratum E8): it certifies that every work instruction before its `PUSH` in the producer queue has completed and every earlier `PUSH`/`POP` of that queue has retired.

### 5.7 Control (front end)

| Instruction | Semantics |
|---|---|
| `LOOP n` / `LOOP r, step` … `ENDLOOP` | Hardware loop. Static form: `n` iterations. Register form: runs `⌈R[r] / step⌉` iterations (0 when `R[r] ≤ 0`), so a token count from `VCOUNT` drives a loop over `T_M`-row tiles with `step = T_M` and no host-side `ceil`. Nesting depth ≥ 2. **Loop-variant operands are per level**: an instruction carries up to one increment per enclosing loop level for each variant field (DRAM base, scale-grid base, tile slot, slot-ring modulus); the field's value is the sum of `i_L × step_L` over active levels. This is what lets a static outer loop over experts advance the operands of instructions inside an inner register-count loop without unrolling. |
| `SETSCALE r, imm` | Softmax scale, etc. |
| `SETBASE r, imm64` | Base for absolute indices produced by `VTOPK`. |
| `SETMASK r, imm` | Band width / tile mask select. |
| `FINISH` | All queues drain: every work instruction has completed and every `PUSH`/`POP` has retired (§8.6.5); all token FIFOs must be empty (§8.3); status written. |

---

## 6. Detailed semantics

### 6.1 `LOAD.IDX` (row gather)

```
LOAD.IDX dst, region, idx, q, nrows, row_bytes, col0, cols_valid
for i in 0 .. nrows-1:
    r = idx[i]                       # i32, read from VEC row tile
    if r == -1:                        dst.row[i] = 0; continue        # skip
    if r < 0 or r >= region.shape[0]:  fault IDX_RANGE (§10)
    src = region.base + r * region.stride[0]
    row = dequant_q( DRAM[src : src + row_bytes] )                     # whole row (scales live in it)
    dst.row[i][0:cols_valid] = row[col0 : col0 + cols_valid]
rows nrows .. T_M-1 of dst are undefined
```

A gathered row wider than one tile (a 576-channel KV entry into `[128, 128]` WGT tiles) is loaded by repeating `LOAD.IDX` with the same index tile and advancing `col0`; the DMA may cache the row across these repeats (microarchitecture), and the index tile is read, not consumed, so one VEC→LOAD token covers the whole sequence.

Constraints:
- `row_bytes` is a multiple of 64 and ≤ the destination tile row in bytes after conversion.
- `nrows ≤ T_M`. The index tile must hold ≥ `nrows` valid entries; `VCOUNT` or the producing `VTOPK` defines validity.
- Rows are written in index order; the DMA may fetch in any order (coalescing is not observable).
- Negative index `−1` is a **skip**: the row is zero-filled, no fault. This encodes ragged tails without branching.
- Every block-scaled format used with `LOAD.IDX` must have its per-row scales inside the same 64-byte-aligned row (Appendix A). The KV entry layout for `f4.r16` is therefore 288 B payload + 36 B scales, padded to 384 B.

Expert token gather is `LOAD.IDX` with `row_bytes = d × 2` (BF16 activation row); KV sparse attention is `row_bytes = 384` with `q = f4.r16`; Engram rows are `row_bytes = 256` with `q = f8.t`.

### 6.2 `LOAD.2D/3D` with partial tiles

`rows_valid`/`cols_valid` bound the DRAM access; elements outside are not read and are undefined in the destination. A consumer `MMA` must use the same valid bounds or accumulate garbage. The compiler is responsible; the simulator checks that an `MMA` never reads a column/row the producing load did not mark valid.

### 6.3 `MMA` with A operand in ACC

`VCVT acc, acc, bf16.inplace` writes the BF16 rounding of each FP32 element into the low 16 bits of the same storage and marks the tile `P-ready`. An `MMA` with `a ∈ ACC` reads those 16 bits. Reading an ACC tile as A that is not `P-ready` is a fault (`ACC_NOT_CONVERTED`). The ACC tile is still an FP32 tile for every other consumer; its FP32 values are destroyed by the in-place convert.

The port cost of this feature is a microarchitecture choice; an implementation that lacks the port must still accept the instruction and may implement it as an internal copy.

*P-ready transitions (erratum E16).* `P-ready` is an attribute of an ACC tile (one slot). In these rules, an instruction **names a tile as a destination** when §5 gives it that tile as an operand it writes: a `dst`, an `acc`, or an in-place operand (`src` of the in-place VEC operations, `t`). For a `wide` operand, each of its four slots is named. The data effect and the attribute effect are separate (§2.1), and both are separate from the access classification for ordering (§8.2, E13).

1. **Successful in-place conversion.** `VCVT t, t, bf16.inplace` sets `P-ready` on `t` (§6.3). The attribute takes effect at the instruction's completion (§8.6.1), and not earlier. An instruction that reads `t` as an A operand observes it only if the `VCVT` happens-before it (§8.6.3), which §8.2 obligation 1 already requires. Converting an already `P-ready` tile sets `P-ready` again; its BF16 payload is then not specified, because the FP32 values were destroyed (§6.3).
2. **Other successful destination writes.** Every other instruction that names an ACC tile as a destination clears its `P-ready` at the instruction's completion. This applies to any queue and any extent, and whether the instruction writes all, some or none of the tile's elements. Among others it covers: `MMA`, `MMA.T` and `MMA.MASKED` into that tile, accumulating or not; the in-place VEC and SFU operations; `VSCALE_ACC`, `VGATE`, `VMASK`, `VCOPY` and non-in-place `VCVT` into that tile; `LOAD.IDX` into ACC; `VFILL` into ACC (E12 states this itself).

   **Exception (A-K1).** An instruction to which the paragraph "`MMA` with no output columns" (§5.4, E11) applies does not change `P-ready`. That it names `acc` as a destination, and is a writer of `acc` for §8.2 and §8.4, does not clear the attribute.
3. **Read-only operations.** An instruction that names the tile only as a source does not change `P-ready`. Examples: an A operand of `MMA`; `src` of `VROWMAX`/`VROWSUM`/`VCOPY`/`VTOPK`/`VCVT` (`dst ≠ src`); `src` of `STORE.2D` and `VGATE`; an ACC mask of `MMA.MASKED`. A `P-ready` tile may be used as an A operand any number of times. A reader of the FP32 values of a `P-ready` tile observes values that are not specified (§6.3: "destroyed").
4. **Refused operations.** An instruction that does not complete because it faults (§10: a decode fault, a hardware fault, or, in the reference simulator, a simulator-only fault) sets and clears nothing by these rules. After the fault and until reset, the `P-ready` attribute of every tile is not specified, as the contents are not (§8.6.5); after reset, §10.3 (c) applies.
5. **Faulted or partially completed writes.** An instruction that faults after writing some elements of an ACC tile has not completed (§8.6.1). Rule 4 applies. Neither the elements it may have written nor the tile's `P-ready` is specified, and nothing is rolled back.
6. **Metadata-only writes.** An instruction that names an ACC tile as a destination and writes no element of it, but writes its valid region, is a destination write under rule 2 and **clears** `P-ready`. Example: `LOAD.IDX` into ACC with `nrows = 0` or `cols_valid = 0`, where that form is legal. An `MMA` with N = 0 is not a case of this rule: it writes neither elements nor the valid region, and the rule 2 exception applies to it.
7. **Interpretation of converted data.** `P-ready` certifies that the low 16 bits of each element of the valid region hold the BF16 rounding written by the most recent in-place `VCVT` of that tile. No v0.1 instruction changes that interpretation without naming the tile as a destination. Every change of the tile's contents or valid region is a destination write and clears `P-ready` (rule 2). No other event sets `P-ready`: no target behaviour, no default and no attribute inherited from an earlier program. Whether `P-ready` persists across programs is not specified (§8.6.6 scope), except that after reset no tile is `P-ready` (§10.3 (c), E14).

**What a conformant program can rely on.** A tile is `P-ready` for an A operand read exactly when an in-place `VCVT` of it has completed, that `VCVT` happens-before the read, and no destination write of the tile that clears `P-ready` (rules 2 and 6) intervenes in happens-before order. An `MMA` with N = 0 under E11 does not clear it.

### 6.4 Triangular solve (KDA)

Not an instruction. The reference sequence for a `C × C` lower-triangular `(I + L)^{-1}` is a `log2(C)`-step Neumann/blockwise sequence of `MMA.MASKED` + `VSUB`, given in Appendix B. The compiler emits it as a macro.

### 6.5 Wide accumulator

`MMA ... wide=1` treats ACC slots `[i, i+1, i+2, i+3]` as one `[T_M, 4·T_N]` tile. `VSCALE_ACC` and `STORE.2D` accept `wide`. No other instruction does.

### 6.6 Per-row results (erratum E16)

- The `dst` of `VROWMAX`, `VROWSUM` and `VEXP2.SUM` is a 2-D VEC tile.
- The instruction writes the result for row r into element `(r, 0)`, for each row r of the valid region of `src` (or `t`). When `src` (`t`) is full, `dst` becomes a per-row vector of `T_M` rows.
- The `dst` of `VEXP2.SUM` is neither `t` nor `vec`. This paragraph states where `VEXP2.SUM` writes, not what it writes: the values and the rounding of the fused forms are as §5.3 and §9 state (E10 defers them).
- The `vec` operand of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC` and `VEXP2` is a per-row vector with at least as many rows as the valid region of the in-place operand.
- Row tiles in these roles, and other source valid regions, are not specified in v0.1 (TS-2, TS-4).

### 6.7 `LOAD.2D` and `STORE.2D` with zero offsets (erratum E17)

This section states the element addresses and the accessed DRAM bytes of a defined subset of `LOAD.2D` and `STORE.2D`. It is a defined subset, not a partition: an instance outside the subset is not made legal, not made illegal and not given addressing by this section, and for it `row0` and `col0` keep the status that §5.1 and §5.2 give them (open item G-4).

1. **Subset.** An instance of `LOAD.2D` or `STORE.2D` is in the subset when all of the following hold for the values it executes with, loop-variant fields and a loop-variant `base` included (§5.7, §12):
   - `row0 = 0` and `col0 = 0`;
   - its qualifier and tile operand form one of the following pairs, for which the DRAM format is the element type of the tile (no conversion) or §4 and §9 state the dequantization (`f8.t`): for `LOAD.2D`, `bf16` into INP or WGT, `f32` into VEC or STATE, `i32` into VEC, and `f8.t` into INP or WGT; for `STORE.2D`, `f32` from ACC or from a 2-D VEC tile of FP32 elements, and `i32` from a 2-D VEC tile of INT32 elements. A VEC operand is a 2-D VEC tile (§2.2). The element size e is the size of one element in the DRAM layout of §4: 2 bytes for `bf16`, 4 for `f32` and `i32`, 1 for `f8.t`;
   - `region.stride[1] = e`;
   - 1 ≤ `rows_valid` ≤ `region.shape[0]` and 1 ≤ `cols_valid` ≤ `region.shape[1]`;
   - `rows_valid` and `cols_valid` do not exceed the number of rows and of columns of the tile shape of the tile operand (§2.2);
   - for `STORE.2D`: `wide = 0` and `region.stride[0] ≥ cols_valid · e`.

   This section adds no requirement and removes none: an instance in the subset is legal only where the other provisions make it so (operand domains §5.1 and §5.2, qualifiers §4 and §10, token obligations §8).
2. **Element address.** For i < `rows_valid` and j < `cols_valid`, element (i, j) of the tile operand corresponds to the DRAM element of e bytes at

   `address(i, j) = base + i · stride[0] + j · e`

   where `base` is `region.base` as the front end presents it (§8.6.4) and `stride[0]` is `region.stride[0]`. `row0` and `col0` add no offset, and the tile is accessed from its element (0, 0). `LOAD.2D` writes element (i, j) of `dst` from that DRAM element, unconverted or, for `f8.t`, dequantized as §4 and §9 state; `STORE.2D` writes element (i, j) of `src` to that DRAM element unconverted. Beyond this, the section states no conversion or rounding and no valid-region or other tile-state effect: those remain as §2.1, §4, §6.2 and §9 state.
3. **Accessed bytes (§8.6.4).** The accessed bytes of an instance in the subset are exactly the union, over i < `rows_valid` and j < `cols_valid`, of the bytes `[address(i, j), address(i, j) + e)`. The qualifiers of the subset have no scale bytes and no format padding in DRAM (the `f8.t` scale is in the descriptor, §4), so no other byte is accessed. A `LOAD.2D` reads these bytes; its rows may overlap (`region.stride[0] < cols_valid · e`, zero included, §3), and the set is still this union. A `STORE.2D` writes these bytes; in the subset its rows do not overlap.
4. **Not stated by this section.** It states nothing for: a nonzero `row0` or `col0`; `region.stride[1] ≠ e`; a qualifier and tile-operand pair not listed in item 1, whose conversion this section does not address (among them `LOAD.2D` `f32` into INP or WGT, any `STORE.2D` `bf16`, and a `STORE.2D` whose source element type differs from its qualifier: `i32` from FP32 elements, `f32` from INT32 elements); the qualifiers `f8.b32`, `f4.b32` and `f4.r16`, with any `col0` (a block-scaled form with a nonzero `col0` stays unspecified); `rows_valid > region.shape[0]` or `cols_valid > region.shape[1]` (an access beyond `region.shape` stays unspecified, §8.6.4); `rows_valid = 0` or `cols_valid = 0`; `STORE.2D` with `wide = 1` or with `region.stride[0] < cols_valid · e` (zero included); a VEC row tile; any requirement on the alignment of `base` or `region.stride[0]` (none is stated or removed here); `LOAD.3D`; `LOAD.IDX` and `STORE.IDX`. For these forms it adds no fault, grants no permission and supplies no footprint: in particular, no superset of their accessed bytes follows from `region.shape` or from this section.
5. **Claims.** A consumer may rely on items 2 and 3 only for an instance it has shown to be in the subset. For an instance outside it, a consumer must not claim ISA-defined addressing, a sound footprint or ISA conformance without a separate authorization.

---

## 7. Front-end registers and ragged loops

Sixteen 32-bit registers `R0–R15`. Written by `VCOUNT`, `RECV.ANY`, `SET*`, and the host (kernel arguments). Read by `LOOP` counts and by loop-variant operand fields. There is no ALU; arithmetic on registers is limited to the per-iteration increments of `LOOP`.

A `LOOP` whose count register is 0 executes zero iterations, and any `PUSH`/`POP` inside it is skipped. This is the only conditional control flow in the ISA and is what makes zero-token experts legal.

---

## 8. Token rules

### 8.1 Queue graph

Tokens flow only along these edges. Each edge is a FIFO; depth is an implementation parameter, and a `PUSH` to a full FIFO stalls the producer.

| Edge | Meaning | Typical use |
|---|---|---|
| LOAD → MMA | tile in INP/WGT/STATE is full | K/V, weights, activations |
| LOAD → VEC | tile in VEC/STATE is full | masks, gates, loaded index lists |
| MMA → VEC | ACC tile is full | S ready for softmax |
| VEC → MMA | ACC/INP/VEC tile is ready, or WGT/INP bank is free | P ready, mask ready, rescale done |
| MMA → LOAD | INP/WGT bank is free | release K/V bank after use |
| VEC → LOAD | **index tile is ready** (D6) | router top-k, sparse-attention indices |
| VEC → STORE | ACC/VEC tile is final | O tile, logits |
| MMA → STORE | ACC tile is final (no vector pass) | plain GEMM output |
| STORE → VEC, STORE → MMA | ACC tile is free | release accumulator |
| COMM → MMA, COMM → VEC | received tile is full | expert inputs, combine partials |
| MMA → COMM, VEC → COMM | tile ready to send / bank free to receive | dispatch, combine |
| LOAD → COMM | tile loaded for send | — |
| LOAD → STORE, STORE → LOAD | a loaded index row or tile is consumed directly by `STORE.IDX`/`STORE.2D`; STORE releases it. Also: a DRAM access of the producer has completed (§8.6.4) | scatter index rows, pass-through copies, DRAM round trips |

Any `PUSH`/`POP` on an edge not in this table is an encoding error.

The "Meaning" column describes what a token on the edge is typically used to say. What every token guarantees, whatever the edge, is defined in §8.6.

### 8.2 The obligations

Obligations 1, 2 and 4 are stated with *happens-before* (§8.6.3). They are cumulative (erratum E8, replacing the earlier "once per write" / "once per such reader" wording): every conflicting access must be ordered, and one token may discharge any number of obligations that the producer prefix it certifies, and transitive ordering, cover. A direct edge between the two queues is not required where a chain of legal edges establishes the order.

1. **Full before read.** A queue may read a tile only when the tile's most recent write, if made by another queue, happens-before the read.
2. **Free before overwrite.** A queue may overwrite a tile only when every read of the previous contents by another queue that the compiler scheduled happens-before the overwrite.

Tokens are counted, not named. The compiler guarantees that the k-th `POP` on an edge corresponds to the k-th `PUSH`, and that the tile each side has in mind is the same. The hardware does not check this; the simulator does (§8.4).

3. **Per-edge FIFO order.** Because tokens carry no tile identity, the consumer's `POP`s on an edge must occur in the same order as the producer's `PUSH`es of the tokens they stand for. A dependency analysis that emits pops in consumer program order can violate this when one producer feeds two consumer sites in reverse order (found in the TCTA TileLang FA prototype: "S ready (k+1)" popped before "O ready (k)"); the compiler must reorder such pops earlier. Moving a pop earlier is always safe; moving it later is not. Tile-tagged dependencies (scoreboard mode, §13) remove this obligation in v2.

4. **Ordered before a conflicting DRAM access** (erratum E8). For every pair of conflicting DRAM accesses in different queues, the access intended to be first must happen-before the other (§8.6.4).

5. **Ordered before a conflicting tile write** (erratum E13). Two accesses to the same tile by different queues *conflict* when at least one of them writes the tile. Obligations 1 and 2 order a write against reads. In addition, for every two writes of the same tile by different queues, the write intended to be first must happen-before the other (§8.6.3), whether or not any later instruction reads the tile. Writes of one tile by one queue are ordered by program order (§8.6.2) and need no token.

   A stream with an unordered cross-queue write-write conflict on a tile is not conformant. After such a conflict, the tile's element values, its valid region and its `P-ready` attribute are unspecified. A later write that both conflicting writes happen-before specifies only what that write itself specifies: the elements it writes and the attributes its own semantics set. Every element it does not write stays unspecified, and an attribute it does not set stays unspecified. The conflict is a programming error, not a hardware fault, and hardware is not required to detect it (§8.4).

**Tile accesses for ordering** (erratum E13). For obligations 1, 2 and 5 and for §8.4, an instruction **writes** a tile when §5 gives it that tile as a destination operand (a `dst`, an `acc`, or an in-place operand), and **reads** a tile when §5 gives it as a source operand, by reference (E4). In particular:
- a `LOAD.*` whose execution sets the valid region of its `dst`, including to an empty region, writes `dst`, even if it writes no element and accesses no DRAM byte;
- an `MMA` with no output columns writes `acc`, and reads it when accumulating (§5.4, E11);
- an in-place operand is read and written.

This classification states ordering obligations only. It is distinct from an instruction's data effect (the elements it writes) and from its metadata effect (the valid region and `P-ready` it sets), which §5 and §6 state. It does not make any instruction form legal and requires no physical access. In particular it does not decide whether a `LOAD.*` with an empty extent, or any other zero-extent form, is legal; it applies to such an instruction wherever another clause makes it legal and its execution updates tile metadata.

Tile validity (§6.2), the legal access domains (§1, §2.2, §5, erratum E7), FIFO capacity (§8.1), per-edge FIFO order (obligation 3) and deadlock freedom (§8.3) are unchanged by the cumulative reading.

### 8.3 Termination and deadlock

- At `FINISH`, every token FIFO must be empty. A non-empty FIFO is a fault (`TOKEN_LEAK`).
- A `POP` that waits longer than `T_DEADLOCK` cycles (implementation parameter; simulator default 10⁶) faults (`TOKEN_TIMEOUT`) with the queue and edge in the status word. This covers the three known deadlock shapes: a `RECV` that never arrives, a `LOAD.IDX` whose index tile is never produced, and a zero-iteration `LOOP` on one queue mismatched with a non-zero one on another.
- Deadlock freedom for a static schedule is a compiler obligation; the bounded-model-checking target is the FIFO protocol and the bank arbiter, not the schedule.

### 8.5 Issue cost of SYNC

`PUSH` and `POP` do not occupy an issue slot. A queue retires every leading `PUSH`/`POP` that can proceed in the same cycle as its next work instruction, and a `POP` costs time only while it blocks. In hardware this is the queue's dependency check, not an instruction; an encoding may fold the sync fields into the work instruction (§12). The functional simulator follows this rule so that its step count is a first-order issue-slot proxy (MMA queue: one GEMM per step when not blocked). A `PUSH` "can proceed" only when the condition of §8.6.2 holds (erratum E8); it still occupies no issue slot.

### 8.4 Simulator obligations

The functional simulator tracks, per tile slot, its last writer queue and a set of outstanding readers, and faults on:
- a read without a preceding matching `POP` (`UNTOKENED_READ`);
- a write while readers are outstanding (`UNTOKENED_WRITE`);
- an `MMA` consuming columns/rows beyond the producing load's valid region (`VALID_MISMATCH`);
- an `MMA` A-from-ACC on a tile not `P-ready` (`ACC_NOT_CONVERTED`);
- `LOAD.IDX` / `STORE.IDX` with an index out of range or an index tile with fewer valid entries than `nrows` (`IDX_RANGE`, `IDX_SHORT`).

A kernel that passes the simulator with these checks enabled is **conformant**; RTL is tested only with conformant streams.

Erratum E8 adds:

- **Unordered DRAM conflicts.** In conformance-checking mode the reference simulator detects a pair of conflicting DRAM accesses (§8.6.4) that happens-before (§8.6.3, transitive chains included) does not order, and reports `UNORDERED_DRAM_ACCESS`. A run with this diagnostic is not reported as a conformant success. The simulator decides on the bytes actually accessed. A static verifier may report the same identifier for footprints it knows exactly; an overlap of conservative footprint bounds is a *potential* conflict and must be reported as such, not as an observed one.
- `UNORDERED_DRAM_ACCESS` is a simulator and verifier diagnostic identifier. It is not a fault code of §10, does not appear in the status word, and hardware is not required to detect the condition.
- A kernel with an unordered DRAM conflict is not conformant, whether or not a particular simulator version detects it.
- The tile checks above are sufficient, not necessary: they test for a `POP` on the direct edge from the other queue. A tile access ordered only through a chain of edges satisfies §8.2 and may still be rejected by them.

Erratum E13 adds: in conformance-checking mode, a checking simulator or a static verifier may report an unordered cross-queue write-write conflict on a tile (§8.2 obligation 5). Such a report is a diagnostic. It is not a fault code of §10, it does not appear in the status word, and hardware is not required to detect the condition. A kernel with such a conflict is not conformant whether or not a particular checker detects it. Writes for these checks are classified by reference, as §8.2 states.

### 8.6 Completion, token effect and memory ordering (erratum E8)

This section applies to the instruction instances of one program on one core, as dispatched (a loop body contributes one instance per iteration). Its scope is limited by §8.6.6.

#### 8.6.1 Events

| Instruction | Events |
|---|---|
| work instruction | **issue**: its queue hands it to the execution unit. **Completion**: all of its architectural effects have taken place — every scratchpad element and tile attribute it writes is observable by any instruction of the same core issued afterwards; every DRAM read it performs has sampled memory; every DRAM write it performs is visible as §8.6.4 defines; every front-end register it writes holds its value. |
| `PUSH` | **publication**: its token becomes consumable on the edge. **Retirement**: the token has been published and accepted by the edge FIFO, and the `PUSH` leaves its queue; not earlier than its publication (§8.1: a `PUSH` to a full FIFO stalls). |
| `POP` | **consumption**: it dequeues one token. **Retirement**: it leaves its queue, not earlier than its consumption. |

Dispatch (the front end placing an instruction in its queue) precedes all of these and implies none of them. The time between any two events is implementation-defined. Completion is not program retirement, and neither implies visibility outside the core.

#### 8.6.2 Ordering guarantees within a queue and across a token

For instructions of one queue, in stream order:

1. A work instruction is issued not earlier than the issue of every preceding work instruction and the retirement of every preceding `POP`.
2. The token of a `PUSH` is published not earlier than the completion of every preceding work instruction and the retirement of every preceding `PUSH` and `POP` (the *producer-prefix rule*).
3. For two work instructions `x` before `y`, the effects on any state that both access and at least one writes are as if `x` completed before `y` was issued.

For an edge:

4. The k-th `POP` on an edge consumes the token of the k-th `PUSH` on that edge, not earlier than that token's publication.

Work instructions of one queue need not complete in program order. An implementation may overlap them, and may complete them in any order, provided guarantees 1–4 hold. Whether a `PUSH` that has not yet retired holds back the work instructions behind it is implementation-defined, except that a `PUSH` to a full FIFO stalls its queue (§8.1).

#### 8.6.3 Happens-before

*Happens-before* is the transitive closure, over instruction instances, of:

- **queue order**: `x` precedes `y` in the same queue's stream;
- **matched-token order**: the k-th `PUSH` on an edge and the k-th `POP` on that edge.

If a work instruction `x` happens-before a work instruction `y` through a chain that contains at least one matched token, then `x` completes before `y` is issued. If the chain is queue order alone, guarantee 3 of §8.6.2 applies.

The chain may pass through any number of queues along legal edges; no direct edge between the queues of `x` and `y` is required. It holds when a `POP` is followed by a `PUSH` with no work instruction between them: by guarantee 2 that `PUSH` is published only after the `POP` has retired, so the order carries through.

A token is counted, not named. It certifies the whole prefix of its producer queue's stream, and one token may therefore discharge any number of obligations (§8.2) on instructions that precede its `PUSH`, tile and DRAM alike.

#### 8.6.4 DRAM accesses

**Accessed bytes.** A `LOAD.*` or `STORE.*` instance accesses a set of DRAM bytes, identified by device virtual address from its region descriptor as the front end presents it (a loop-variant base included, §12). The set contains the data elements the instruction reads or writes, bounded by the valid region (§6.2), together with every scale byte and every format-padding byte that the qualifier makes the DMA read or write (§4, Appendix A), wherever `scales_base` places them. For `LOAD.IDX` / `STORE.IDX` the rows are those the index tile selects when the instruction executes; a skipped row (index −1) accesses no DRAM.

**Footprint bound.** A compiler or verifier that cannot determine the accessed bytes may use any superset of them. For an indexed access, the rows addressable by indices in `[0, region.shape[0])` are such a bound. A bound is not a statement of effect: an instruction does not read or write every byte of its bound, and a `STORE.IDX` writes only the rows its indices select.

This erratum does not complete the addressing rules of the instruction forms whose rules §3 and §5 leave open (the third dimension of `LOAD.3D`, zero strides in a store, accesses beyond `region.shape`). For those forms this section governs whatever bytes the instruction accesses and does not define which bytes those are. Erratum E17 defines the accessed bytes of a zero-offset subset of `LOAD.2D` and `STORE.2D` (§6.7); for every other form of these instructions, and for `LOAD.3D`, this paragraph is unchanged.

1. **Store visibility.** When a `STORE.*` completes, every byte it wrote holds the stored value for every `LOAD.*` of the same core issued after that completion, until a later write changes it.
2. **Load completion.** When a `LOAD.*` completes it has finished sampling DRAM: no `STORE.*` issued after that completion affects the data it delivered.
3. **Same queue.** `STORE.*` instructions whose accessed bytes overlap take effect in program order: once both have completed, the overlapping bytes hold the later instruction's values. The treatment of duplicate indices within one `STORE.IDX` is unchanged (§5.2: undefined). `LOAD.*` instructions do not modify DRAM and need no order among themselves.
4. **Conflict and obligation.** Two DRAM accesses *conflict* when their accessed bytes overlap and at least one is a `STORE.*`. Conflicting accesses in different queues are a read-after-write pair (a `STORE.*` intended first, then a `LOAD.*`) or a write-after-read pair (the reverse). For every such pair the stream must make the access intended to be first happen-before the other (§8.2 obligation 4). The `STORE → LOAD` and `LOAD → STORE` edges may carry the token, as may any chain of legal edges; DRAM and tile tokens on one edge share its FIFO, and §8.2 obligation 3 applies to them together. A compiler that works from footprint bounds must order every pair whose bounds overlap.
5. **Unordered conflict.** If the obligation is not met, the bytes the `LOAD.*` observes in the overlap are unspecified. This is a programming error. It is not a hardware fault, and hardware is not required to detect it (§8.4).

#### 8.6.5 `FINISH` and faults

`FINISH` succeeds (status `ok`) only when every work instruction of every queue has completed, every `PUSH` and `POP` has retired, and every token FIFO is empty (§8.3). A successful `FINISH` therefore establishes, for every `STORE.*` of the program, the same-core visibility of §8.6.4.

When a fault stops the queues (§10), a `STORE.*` that had completed is not rolled back by the fault. Bytes that an incomplete `STORE.*` may have modified are unspecified. No store is atomic, no rollback is provided, and nothing here is a fault-recovery guarantee. Fault codes and the status word are unchanged.

#### 8.6.6 Scope

§8.6 orders the instructions of one program on one core. It extends to successive programs on that core only as follows: a `LOAD.*` of a later program observes the stores of an earlier program that ended with a successful `FINISH`, provided both programs reach the bytes through the same address mapping and the memory has not, in between, been modified by or passed to the ownership of anything outside this scope.

§8.6 defines no ordering and no visibility with respect to: the host; other cores, including cores that share the DMA channels (§11.2); other chips and `SEND` / `RECV`, including the v1 link emulated through DRAM (§5.5); distinct virtual address ranges that address translation maps to the same memory (§3); durability. `FINISH` is not a release fence for the host, another core or the system. These remain obligations of the system outside ISA v0.1.

---

## 9. Numerics

- MMA: BF16 × BF16 products exact in FP32; accumulation order within a tile is implementation-defined but must be deterministic for a given configuration. Cross-tile accumulation order is program order. The accumulation *format* is implementation-defined too (erratum E5): IEEE binary32 sequential sums (`acc_mode="f32"`), or a fixed-point window per output element (`acc_mode="fixed48"`, the v1 array) whose result rounds once to binary32; both must meet the conformance tolerance below, and the simulator exposes both.
- *`fixed48` accuracy (informative; erratum E15).* This bullet states no requirement and changes no result: the `fixed48` result is defined by E5 alone. It concerns `acc_mode = "fixed48"`. It supersedes the accuracy sentence of E5 ("Relative to E1's binary32 sums …"), which is kept in §16 as the record. For one output element `(i, j)` of an `MMA` with 1 ≤ K ≤ 128 (E6) whose operands are all finite, let:
  - S be the exact dot product Σ_k a[i, k] · b[k, j], a real number;
  - S̃ be the pre-conversion `fixed48` sum `(acc0 · 2^9 + acc1) · 2^(ea_max + eb_max − 301)` of E5, before it is rounded;
  - y = RNE₃₂(S̃) be the final rounded binary32 result, before the mask and the previous accumulator are applied;
  - A* and B* be the largest magnitudes among the A operands and the B operands from which E5 takes `ea_max(i)` and `eb_max(j)` (for an `MMA` that reads only the K valid columns, A* = max_k |a[i, k]| and B* = max_k |b[k, j]|).

  Then:
  - **Exact sum.** S̃ = S when every non-zero A operand is at most 15 binades and every non-zero B operand at most 18 binades below `ea_max(i)` and `eb_max(j)` respectively (`ea_max − ea ≤ 15`, `eb_max − eb ≤ 18`, exponents counted as in E5). y is then S rounded once to binary32. A zero operand contributes exactly 0, so S̃ = S = 0 when A* = 0 or B* = 0.
  - **Truncation bound (pre-conversion sum).** In general |S̃ − S| ≤ (2^-15 + 2^-18) · A* · B*. This bounds S̃, not y. It is close to the worst case: an example with K = 128 reaches about 0.875 of it.
  - **Final rounded result.** If |S̃| < 2^128 − 2^103, y is finite and |y − S̃| ≤ 2^-24 · |S̃| when |S̃| ≥ 2^-126, and |y − S̃| ≤ 2^-150 when |S̃| < 2^-126 (subnormal range). Hence |y − S| ≤ (2^-15 + 2^-18) · A* · B* + max(2^-24 · |S̃|, 2^-150). If |S̃| ≥ 2^128 − 2^103, y is ±∞ (E5) and no bound applies.
  - **Excluded:** NaN or infinite operands, whose result E5's sticky rules decide; the sign of a zero y; the binary32 application of the mask and the previous accumulator (E1, E5), which rounds again; K outside 1 to 128.
  - **E1's `f32` result.** No bound of the `fixed48` result relative to E1's binary32 sequential sums is stated. Each format has its own error against S, and E1's depends on the order of the products and on the data.
  - **Historical measurements** (provenance only, not a bound). Both sources are in tcta at commit `701d777`:
    - `rtl/README.md` §3 (the section E5 cites as "aix-rtl's `README.md` §3"; added in tcta `0d2735f`) reports errors measured against E1's sequential binary32 sums on 64 × 128 × 128 products: Gaussian data at most 0.5 ulp; an outlier row or column 0.5 ulp; A spanning 2^±20 mean 216 ulp; softmax · V mean 52 ulp; a cancelling row `[1e8, −1e8, 1, 1, 3e-5] · 1` gives 0 where binary32 gives 2.00003; specials, subnormal and overflow results identical. It attributes them to `tests/test_sim.py`, which does not compute these figures, so their workload is known only as that section states it.
    - `tests/test_sim.py`, `test_fixed48_accumulation_accuracy_and_specials`, draws random data from the module's `default_rng(0)` generator, which earlier tests of the module also draw from. Against the float64 product of the BF16 operands it asserts: within 0.5 ulp on Gaussian data (64 × 128 by 128 × 128), and within 2^-23 · 128 · A* · B* + 2^-24 · |S| + 10^-30 on softmax-like A data. Against E1's sequential sums it asserts a maximum error no larger than E1's on the same Gaussian data, and identical results on a set of special and extreme values.
    - These figures hold for those data only.
  - **Implementation claim.** tcta's `rtl/README.md` §3 and aix-rtl state that the RTL `MMA` array (`rtl/mma_cell.sv`, `rtl/fp/fix_to_f32.sv`) computes `fixed48` bit-exactly. This specification does not establish that claim.
- **SFU (erratum E10).** This bullet applies to `VEXP2`, `VRCP`, `VLOG2` and `VSIGMOID`.
  - *SFU input.* The SFU input of an element is the binary32 value the function is applied to: the element of `t`. In the fused forms of `VEXP2` (§5.3) it is the difference `t − vec[r]` as the implementation forms it; v0.1 does not specify the rounding of that difference.
  - *BF16 input domain.* An SFU input is in the BF16 input domain when it is a finite binary32 value whose 16 low-order bits are zero: a finite BF16 value, ±0 and subnormals included.
  - *Reference value.* For an SFU input x in the BF16 input domain, ref(x) is the exact real value f(x) of the function, rounded to BF16 to nearest, ties to even, with the exponent range of binary32. ref(x) is infinite when that rounding overflows, that is, when |f(x)| ≥ 2¹²⁸ − 2¹¹⁹. This rounding defines the reference only.
  - *Unit.* For a finite BF16 value r: ulp(r) = 2^(e−7) when 2^e ≤ |r| < 2^(e+1) with e ≥ −126; ulp(r) = 2⁻¹³³ when |r| < 2⁻¹²⁶, zero included.
  - *Guarantee.* Let x be in the BF16 input domain and outside the `VEXP2` cutoff domain, with ref(x) finite. Then the binary32 result y satisfies |bf16(y) − ref(x)| ≤ 2·ulp(ref(x)), where bf16(y) is y rounded to BF16 to nearest, ties to even, for this measurement only. A NaN or infinite bf16(y) does not satisfy the bound. The sign of a zero result is not constrained by the bound.
  - *Rounding of instructions.* The roundings in *Reference value* and *Guarantee* define a measurement. They state nothing about how any instruction rounds: not the SFU result itself, not `VCVT`, not VEC arithmetic, not dequantization.
  - *`VEXP2` cutoff.* For every SFU input x ≤ −127, `VEXP2` returns exactly +0. This includes −∞, and inputs outside the BF16 input domain. The guarantee does not apply in the cutoff domain. Consequently `VEXP2` never returns a NaN for −∞. The cutoff belongs to `VEXP2` only: `VRCP`, `VLOG2` and `VSIGMOID` have no cutoff.
  - *Special values.* The special values of `VEXP2` and `VRCP` are those of §9.1.
  - *NaN results.* Where this specification says that a result is a NaN, its sign, its payload and whether it is quiet or signalling are not specified, unless another clause states them.
  - *Not covered.* v0.1 states no accuracy and no result for: an SFU input outside the BF16 input domain, except the cutoff and the rows of §9.1 that name such inputs; an input for which ref(x) is infinite or f(x) is undefined, except as §9.1 states; `VLOG2` and `VSIGMOID` beyond the guarantee. A numerical realization profile may state more; such a statement is not an ISA guarantee. The rounding of VEC arithmetic and of `VCVT`, and the association of the additions of `VROWSUM` and `VEXP2.SUM` beyond E1, are not ISA guarantees either.
- Dequant: exact BF16 rounding (RNE) of `x × scale` computed in FP32.
- Conformance tolerance for whole kernels against the PyTorch reference: max abs error ≤ 2⁻⁷ × row max, as in the plan.

### 9.1 Special values of `VEXP2` and `VRCP` (erratum E10)

| Function | SFU input | Result |
|---|---|---|
| `VEXP2` | NaN | a NaN |
| `VEXP2` | +∞ | +∞ |
| `VEXP2` | x in the BF16 input domain with x ≥ 128 | +∞ |
| `VEXP2` | x ≤ −127, −∞ included, any SFU input | +0 (cutoff) |
| `VRCP` | +0 / −0 | +∞ / −∞ |
| `VRCP` | +∞ / −∞ | +0 / −0 |
| `VRCP` | NaN | a NaN |
| `VRCP` | x in the BF16 input domain with 0 < \|x\| ≤ 2⁻¹²⁸ | ∞ with the sign of x |

"A NaN" is as §9 *NaN results*. The inputs ±0, ±∞ and NaN are BF16 values, so every row concerns BF16-representable inputs, except the cutoff row, whose scope ("inputs ≤ −127") was already that of v0.1.0-E9.

---

## 10. Faults and status

`FINISH` writes a status word: `{ok, fault_code, queue, pc, edge, aux}`. Fault codes:

| Code | Raised by |
|---|---|
| `TOKEN_LEAK`, `TOKEN_TIMEOUT` | §8.3 |
| `UNTOKENED_READ`, `UNTOKENED_WRITE`, `VALID_MISMATCH`, `ACC_NOT_CONVERTED` | simulator only, §8.4 |
| `IDX_RANGE`, `IDX_SHORT` | `LOAD.IDX`, `STORE.IDX` (hardware and simulator) |
| `PAGE_FAULT` | DMA translation |
| `BAD_EDGE`, `BAD_QUALIFIER`, `BAD_SHAPE` | decode |

Hardware faults stop all queues; the host reads status and resets (§10.1 to §10.4, erratum E14). The state of DRAM after a fault is described in §8.6.5.

`UNORDERED_DRAM_ACCESS` (§8.4) is a simulator and verifier diagnostic identifier, not a fault code: it has no status-word encoding and is not in the table above.

### 10.1 Scope (erratum E14)

§10.2 to §10.4 apply to every hardware fault code of §10, `TOKEN_LEAK` and `TOKEN_TIMEOUT` included. They do not apply to the simulator-only codes (`UNTOKENED_READ`, `UNTOKENED_WRITE`, `VALID_MISMATCH`, `ACC_NOT_CONVERTED`), to `UNORDERED_DRAM_ACCESS` or any other checker diagnostic, or to the verdicts of a debug checker.

### 10.2 Fault latching and recovery (erratum E14)

1. *Latched status.* After a hardware fault, the status word that identifies it remains readable and unchanged until reset. If several faults become visible in the same cycle, one of them is reported; which one is implementation-defined but deterministic for a given implementation and configuration.
2. *Latched stop.* From the fault until reset, the core stays stopped: the front end starts no fetch, no instruction is dispatched (§8.6.1), no control instruction (§1) is executed, no work instruction issues, no `PUSH` publishes its token or retires, no `POP` consumes a token or retires, and no `FINISH` succeeds. A *fetch* is the front end's read of a word of the instruction stream; it starts when the front end requests that word. A fetch started before the fault may return its word or be abandoned; a word so returned is not dispatched or executed. Nothing but reset ends this state: not the passage of time, not any change of an internal counter (its expiry, clearing, reload or wrap), not the completion of an instruction issued before the fault, not the return of a fetch started before the fault, not `start`, and not a read of the status word. An instruction issued before the fault may complete or be abandoned (§10.4); that is not issue and does not end the stop. How an implementation holds the stop is not specified.
3. *Reset is the only recovery.* v0.1 defines no other recovery or acknowledge operation. A program is not resumed after a fault. It may be started again from its beginning after reset.
4. *`start` after a fault.* A `start` after a hardware fault and before reset has no effect: no fetch is started; no dispatch, front-end execution, issue, publication, consumption or retirement occurs; and the status word is unchanged.

### 10.3 Core state after reset (erratum E14)

When reset has completed:
- (a) the control state is initial: the front end, the queues and the units hold no instruction and no pending work, and the status word reports no fault and no completion;
- (b) every queue and every token FIFO is empty; no token, queue entry or completion from before reset is observable;
- (c) every tile's valid region is empty, and no tile is `P-ready`;
- (d) scratchpad element values, the descriptor table and the registers `R0` to `R15` are unspecified: neither guaranteed preserved nor guaranteed cleared. This is not a confidentiality property;
- (e) reset does not change DRAM: stores that completed before the fault remain, bytes an incomplete store may have modified remain unspecified (§8.6.5), and nothing is rolled back.

### 10.4 Recovery boundary (erratum E14)

The completion of reset is the recovery boundary of the core. An instruction issued before a fault may complete or be abandoned; which is implementation-defined. No fetch starts and no instruction issues after the fault (§10.2). After the recovery boundary, no effect of any instruction issued before it, including internal activity of an instruction that had completed, and no word returned by a fetch started before it, is observable in the core's architectural state: tiles and their attributes, tokens, queues, completions, registers and the status word, or in any result a later instruction computes from that state. The recovery boundary is a property of the core only. It does not state that DRAM writes the earlier program issued have completed or will never be performed (§10.5).

### 10.5 Outside the ISA (erratum E14)

§10 states the core's architectural state only. It does not establish, and an implementation's conformance to §10 does not imply:
- **memory-write quiescence:** that every DRAM write of a faulted program has completed, or will never be performed, before a later program's first DRAM access;
- **system resource release:** the release, reauthorization or scrubbing of any DRAM buffer, translation mapping, DMA channel share or other core's resource, or the meaning of a faulted program's output buffers;
- **host and system coherence:** any ordering or visibility with respect to the host, other cores or the system (§8.6.6);
- **reinitialization:** the host's writing of the stream, the descriptor table and the registers a program uses before `start`.

These are obligations of the system and host outside ISA v0.1. A later program on the same core observes an earlier program's stores only as §8.6.6 states, which requires a successful `FINISH`.

---

## 11. Implementation parameters (runtime-discoverable)

The compiler reads these from a device descriptor; the ISA does not fix them. Values revised after the phase-5 cycle model (`docs/cycle-model-report.md`): FIFO depth 8 everywhere (4 deadlocks KDA); INP 5 (MLA Q resident); WGT ring sized by Little's law (§11.1); request striping over 2 channels; A-operand broadcast to the arrays of one core.

| Parameter | v1 KV260 | 22FDX config C (model) |
|---|---|---|
| Cores (independent 5-queue instruction streams sharing the DMA channels) | 1 | **4 × one 64×64 array** (decided in phase 6: 2.1× MoE, 2.9× MLA over one core with a 4-array unit on the same silicon) |
| DMA arbiter across cores | — | round-robin grant among cores with pending requests (arrival order has a convoy mode on lock-step programs, phase 6 finding 2) |
| SFU lanes per core | 4 | **16** (MoE tile at the ring knee is `VSIGMOID`-bound at 8) |
| `LOAD.IDX` rows / bursts in flight | 16 | **512** (256 binds on 16 % of bursts at 4 cores) |
| `T_M, T_K, T_N, T_V, T_VR, T_S` | 64, 128, 128, 64, 512, 128 | same |
| Slots per core: INP / WGT / ACC / VEC / STATE | 2 / 4 / 2 + 1 wide / 16 / 1 | 5 / **32** / 8 + 2 wide / 64 / 2 |
| FIFO depth per edge | **8** | **8** |
| DMA channels (read / write), shared by all cores | 1 / 1 | 8 / 2 |
| Request striping (`request_channels`) | 1 | 2 |
| Front-end registers | 16 | 16 |
| `T_DEADLOCK` | 10⁶ | 10⁷ |
| Chips (COMM) | 2 (emulated) | N (simulated) |
| Supported qualifiers | all of §4 | all of §4 |

### 11.1 Ring depth is a Little's-law number

The decode kernels are weight streams: the LOAD queue's job is to keep bytes in flight, and an in-order queue can only do that through ring slots. Required bytes in flight = memory bandwidth × DRAM latency (config C: 256 B/cycle × 300 cycles ≈ 77 KB per core-equivalent of bandwidth). A ring of `d` tiles of `b` bytes holds `(d − 1) · b`, so

```latex
d \;\ge\; \frac{\text{BW}\cdot\text{latency}}{b} + 2
```

For 8 KB WGT tiles at config C that is ≥ 12 slots per stream, which is why the WGT slot count above is 32 (two streams, headroom) and not 16. The scratchpad cost is negligible (256 KB of a 16 MB array); the phase-5 result that one program holds the channels at 13–18 % of peak was a 3-deep ring, not a property of the queue model.

### 11.1a Compiler obligations that follow from the descriptor

- A ring of depth `d` whose slots each carry `r` release tokens needs an MMA→LOAD FIFO of at least `r·(d − 1)`; the compiler checks the static level against the descriptor when it picks a ring (phase 6 finding 4).
- Rings are per loop: a ring deeper than its loop's trip count issues everything up front and restarts at the next outer iteration. To reach a Little's-law depth the compiler flattens the streams it pipelines (e.g. `[W1 | W3]` as one 16-tile stream), which is a program-shape decision, not a slot count (finding 5).

### 11.2 Cores

A core is one instruction stream with its own five queues, scratchpads and token FIFOs. Cores share the DMA channels through an arbiter and nothing else; there is no inter-core token edge in v1 (cross-core dependencies go through DRAM or, in v2, through COMM; this names a data path, and the ISA does not order DRAM accesses of different cores, §8.6.6). A chip with `c` cores runs `c` independent programs, which is the second lever on bytes in flight and the natural unit for expert parallelism within a chip (each core streams different experts). Phase 6 decided config C as 4 cores × one array: decode tiles are serial chains (softmax, accumulation, SFU) that one in-order stream cannot spread over four arrays, while four streams hide each other's chains against the channels. η_bw for the MoE decode tile moved 0.146 → 0.644 (two thirds from cores, a quarter from the ring, the rest from striping/broadcast/FIFO); Module 0 replica size 255 → 58 chips, $0.249 → $0.096 per Mtoken, within 10 % of the original planning placeholders.

## 12. Encoding (normative; `python/aix_isa/encoding.py` in aix-isa is the reference implementation)

The instruction stream is a byte string the host writes once per program: a 32-byte header, a descriptor table, then 128-bit instruction words. Everything is little-endian. `encode(instrs) -> bytes` and `decode(bytes) -> instrs` in `python/aix_isa/encoding.py` round-trip every program the compiler emits (`tests/test_encoding.py`), and the RTL decodes exactly this stream; the Python side is the single source of the encoding, and the RTL's `aix_isa_pkg.sv` and the host's `aix_isa.h` are generated from it (`python -m aix_isa gen`).

```
header (32 B)   "AIX\0", u8 version = 1, u8 reserved, u16 n_desc, u32 n_words, u32 n_instrs, 16 B reserved
descriptors     n_desc × 48 B
words           n_words × 16 B: one instruction word, then its 0–3 extension words
```

**Descriptor table.** A `Region` (§3) is one 48-byte entry: `u64 base`, `u64 scales_base` (all ones = none), `u32 stride[3]`, `u32 shape[3]`, `f32 scale_t`, `u8 dtype` (`bf16` 0, `f32` 1, `i32` 2, `f8.t` 3, `f8.b32` 4, `f4.b32` 5, `f4.r16` 6), `u8 ndim` (1–3), `u16 scales_stride`. Instructions reference entries by an 8-bit id (256 entries; the largest program to date, persistent MoE, uses 73); equal regions share an entry. Loop-variant base addresses (§6) are applied by the front end to the referenced entry's `base` / `scales_base`, never by rewriting the table.

**Instruction word.**

```
[127:125] queue (LOAD 0, MMA 1, VEC 2, STORE 3, COMM 4, FE 5)
[124:119] opcode (table below; 63 = extension word)
[118:112] qualifier (per opcode: PUSH/POP partner queue, VGATE op, VMASK kind, MMA.MASKED mask_mode, LOOP form)
[111:96]  flags: 0 accumulate, 1 wide, 2 inplace, 3 to_bf16 given, 4 to_bf16, 5 imm present, 6 vec present,
          7 val present, 8 base_reg present, 9 width present, [15:14] number of extension words that follow
[95:80] A   [79:64] B   [63:48] C   [47:32] D      16-bit fields
[31:0]  imm                                          32-bit field, or two 16-bit halves (hi | lo)
```

A tile reference is 16 bits: `[15:12]` scratchpad (INP 0, WGT 1, ACC 2, VEC 3, STATE 4), `[11:0]` slot. A register is a 16-bit field. Immediates are IEEE binary32; the assembler rounds at emission, and the simulator has always applied immediates as float32, so no result changes. The front end needs only queue, opcode and the extension-word count; the rest is queue-private.

| opcode | # | A | B | C | D | imm | qualifier / flags |
|---|---|---|---|---|---|---|---|
| `PUSH` / `POP` | 0 / 1 | | | | | | qualifier = partner queue |
| `LOAD.2D` / `LOAD.3D` | 2 / 3 | dst | B[7:0] desc | row0 | col0 | rows_valid ‖ cols_valid | |
| `LOAD.IDX` | 4 | dst | B[7:0] desc, B[15:8] nrows | idx | col0 | row_bytes ‖ cols_valid | |
| `STORE.2D` | 5 | src | B[7:0] desc | row0 | col0 | rows_valid ‖ cols_valid | wide |
| `STORE.IDX` | 6 | src | B[7:0] desc, B[15:8] nrows | idx | | cols_valid (lo) | |
| `MMA` | 7 | acc | a | b | row0 | | accumulate, wide |
| `MMA.T` | 8 | acc | a | b | | | accumulate |
| `MMA.MASKED` | 9 | acc | a | b | mask | row0 (lo) | accumulate; qualifier mask_mode (add 0, mul 1) |
| `VROWMAX` / `VROWSUM` / `VCOPY` | 10 / 11 / 20 | dst | src | | | | |
| `VSUB` / `VMUL` / `VADD` / `VMAX` | 12 / 13 / 14 / 15 | src | vec (flag 6) | | | f32 imm (flag 5) | one of vec / imm |
| `VNEG` | 16 | src | | | | | |
| `VSCALE_ACC` | 17 | acc | vec | | | | wide |
| `VGATE` | 18 | acc | vec | | | | qualifier op (mul 0, add 1, decay 2) |
| `VCVT` | 19 | dst | src | | row0 | | inplace; to_bf16 (flags 3, 4) |
| `VMASK` | 21 | acc | vec (flag 6) | width (flag 9) | | q_off ‖ k_off (signed 16) | qualifier kind (causal 0, band 1, tile 2) |
| `VEXP2` | 22 | t | vec (flag 6) | | | | |
| `VEXP2.SUM` | 23 | t | dst | vec (flag 6) | | | |
| `VRCP` / `VLOG2` / `VSIGMOID` | 24 / 25 / 26 | t | | | | | |
| `VFILL` | 27 | dst | | rows_valid | cols_valid | f32 imm | (the host-array form has no encoding) |
| `VTOPK` | 28 | idx | src | val (flag 7) | base_reg (flag 8) | k ‖ axis | |
| `VCOUNT` | 29 | r | idx | | | u32 bound | |
| `VSEL` | 30 | dst | a | b | mask | | |
| `SEND` / `RECV` | 31 / 32 | src / dst | | | | chip ‖ tag | |
| `RECV.ANY` | 33 | dst | | | | tag (lo) | |
| `LOOP` | 34 | r (form r) | | step (form r) | | u32 n (form n) | qualifier form (n 0, r 1) |
| `ENDLOOP` / `FINISH` | 35 / 36 | | | | | | |
| `SETSCALE` / `SETBASE` / `SETMASK` | 37 / 38 / 39 | r | | | | s32 imm | |

**Extension words (loop-variant fields, §6).** An instruction with `incr` entries is followed by ⌈entries / 2⌉ words with the same queue, opcode 63 and qualifier = entry count; entry 0 at `[95:48]`, entry 1 at `[47:0]`, each `[47:46]` kind (0 add to the field, 1 add to a tile reference's slot, 2 rotate the slot by i mod step), `[45:40]` field id (`region.base` 0, `region.scales_base` 1, `col0` 2, `row0` 3, `nrows` 4, `rows_valid` 5, `cols_valid` 6, `q_off` 7, `k_off` 8, then the tile-reference and immediate argument names in the order of `encode.INCR_FIELDS`), `[39:36]` loop level counted from the innermost (0) outward, `[31:0]` signed step. At most three extension words (six loop-variant fields) per instruction. The front end applies `field += i · step` for the current iteration index `i` of the addressed level when it dispatches the instruction; a level that is not active is ignored, as in the simulator.

## 13. Reserved for v2

- `MMA.MX acc, a, b, scale_a, scale_b`: array consumes FP4/FP8 with block scales from VEC scale tiles; `f4.b32` and `f8.b32` become legal destinations for WGT. Added without changing any v1 instruction.
- **Scoreboard mode**: a device capability bit under which `PUSH`/`POP` are checked rather than required; the front end derives RAW/WAR hazards from tile indices. v1 compilers that emit full tokens remain correct.
- `SEND`/`RECV` over a physical link with remote scratchpad writes; `RECV` gains a timeout operand.
- Three-bit expert formats (`f3.b32`) if the model side adopts them.

---

## 15. Findings from the TCTA prototypes (FA, MoE, MLA, KDA)

Recorded here so the freeze reflects them; details in the TCTA repository's `docs/tilelang-cutoff-verdict.md`.

- Software pipelining in the instruction stream (prologue/steady/epilogue) is a single-thread-stream artefact. On this machine, overlap across iterations of a dynamic-count loop comes from the decoupled queues themselves: with a 2-slot INP ring and the release token issued after the last MMA on a slot, the LOAD queue gathers tile `i+1` while MMA runs tile `i`. The compiler therefore does not pipeline dynamic loops; it allocates rings.
- Dequant-on-load changes the pipeline stage of the dequant: it is producer work. A scheduler that keeps it with the consumer refills the ring slot before the GEMM reads it.
- MoE combine is a pure scatter plus a reduce: expert outputs go to a `[B, k, d]` buffer by `STORE.IDX` at row `token·k + slot`, and a second kernel sums the `k` rows per token with the routing weights (`LOAD.IDX` + VEC). No scatter-add in the DMA.
- The per-edge FIFO ordering rule (§8.2, rule 3) is now the construction rule of the token-insertion pass, not a repair.
- Persistent MoE (phase 3): with rings on INP (2), WGT (3) and ACC (2) and a release token per slot, the next expert's gather is issued while two GEMMs of the current expert are still queued, with no prologue/epilogue in the instruction stream. Overlap depth equals ring depth minus one GEMM; it is a resource number, not a schedule. Two things must still be in the stream: double-buffered output tiles (a single-buffered scale→`STORE.IDX` round trip serializes each N-tile) and a flattened W2 stream (a ring restarted per loop re-primes).
- The expert loop had to be unrolled (8,025 instructions for 32 experts) because loop-variant operands were innermost-only; fixed in v0.1.2 by per-level increments.
- KDA (phase 4): with LOAD as the only writer of WGT, every product of two device-computed matrices cost a STORE→DRAM→LOAD round trip (13 per chunk); fixed in v0.1.3 by `VCVT dst=WGT/INP`. The additive `MMA.MASKED` was the wrong primitive for the delta rule (needs 0, not −inf); fixed by the `mul` mode. A 128-row state did not fit the 64-row write path; fixed by `row0`. Plain BF16 operands miss the KDA tolerance by 5%; the hi/lo split costs +35% MMAs and is left to the compiler's numerics budget, with a BF16×2 array mode as the v0.2 hardware alternative.
- Gate 1 closes with five kernel families (GEMM, FA/GQA, MLA, KDA, MoE+combine) through TileLang → #19 → ISA → simulator; the remaining questions (ring depths, FIFO depths, gather cost, VEC/SFU sizing, DRAM round-trip latency) are the cycle model's (`docs/gate1-report.md` §4).

## 16. Errata

E1–E7 were issued against AIX v0.1.5 and are part of AIX v0.1.0; they are kept as the record of why the text reads as it does. E8 is the first erratum against AIX v0.1.0 and defines specification revision v0.1.0-E8; E9 defines v0.1.0-E9. E10 defines v0.1.0-E10, E11 defines v0.1.0-E11, E12 defines v0.1.0-E12, E13 defines v0.1.0-E13, E14 defines v0.1.0-E14, E15 defines v0.1.0-E15, E16 defines v0.1.0-E16, E17 defines v0.1.0-E17. New errata start at E18.

| # | Date | Kind | Change |
|---|---|---|---|
| E1 | 2026-10-27 | clarification (no semantic change) | §9 leaves accumulation order implementation-defined but deterministic. Phase 7 fixes the reference orders to what the RTL does, and the simulator implements them (`DeviceConfig` docstring): an MMA output element sums its K products sequentially in k order from 0 in FP32, the mask (if any) is applied to that sum, then the previous accumulator value is added once; `VROWSUM` / `VEXP2.SUM` sum with `sum_lanes` (v1: 16) lanes, lane l accumulating columns l, l+L, … sequentially, then a binary tree over the lanes. Immediates are IEEE binary32 (§12). |
| E5 | 2026-10-29 | numerics format (within §9) | The MMA accumulation format is implementation-defined within §9's tolerance; the simulator exposes it as `DeviceConfig.acc_mode`: `"f32"` (E1's sequential binary32 sums, the ASIC option) and `"fixed48"` (the v1 FPGA array, `DEVICE_V1`). `fixed48` sums the K products of an output element `(i, j)` exactly in a 48-bit fixed-point window placed by the block's exponent maxima: with `ea_max(i)` the largest BF16 exponent in row i of the A block and `eb_max(j)` the largest in column j of the B block (zero / subnormal count as exponent 1, NaN / inf operands as exponent 1 with a zero significand), each A significand is shifted to `ma · 2^(15 − (ea_max − ea))` (truncated toward zero below the window, 0 when more than 22 binades below the maximum), each B significand is split into two levels `l ∈ {0, 1}` holding `mb · 2^(9(l+1) − (eb_max − eb))` for `9l < eb_max − eb ≤ 9(l+1)` (level 1 also keeps everything beyond, truncated; `eb_max − eb = 0` is level 0), the K signed products of each level are summed exactly, the sums combined as `acc0 · 2^9 + acc1`, and the result `(acc0 · 2^9 + acc1) · 2^(ea_max + eb_max − 301)` is rounded once to binary32 (round to nearest even, subnormals, overflow to ±inf). NaN / ±inf operands set sticky flags: any NaN or inf·0 gives NaN, otherwise +inf and −inf together give NaN, else the signed infinity. Then, as E1, the mask and the previous accumulator are applied in binary32. Relative to E1's binary32 sums the result is within 0.5 ulp on same-magnitude data and bounded by `2^-23 · 128 · max|A row| · max|B col|` in general (`tests/test_sim.py`); aix-rtl's `README.md` §3 lists the measured errors. The RTL (aix-rtl's `rtl/mma_cell.sv`, `rtl/fp/fix_to_f32.sv`) is bit-exact to `fixed48`. |
| E2 | 2026-10-28 | descriptor (§11) | VEC 2-D slots (`[T_M, T_V]`, the per-row statistics) are banked by **row** (`bank = row mod banks`), not by column. Column banking put a `[M, 1]` vector in one bank, so every vector op cost `M` cycles instead of `⌈M/lanes⌉` (phase 7: 70–134 cycles per op instead of 4). INP/WGT/ACC keep column banking (the array streams columns). Phase 8 K2 implements it. |
| E3 | 2026-10-28 | text (§8.5) | Sync instructions cost no *issue* slot at the queue; their *dispatch* cost at the front end is implementation-defined (v0 core: 3 cycles per stream word, like any word). |
| E4 | 2026-10-28 | text (§8.4) | The `UNTOKENED_*` checks are on the operand **reference** at issue, not on bytes read: an instruction that names an untokened tile faults even if its valid region is empty and no data is read. The RTL token checker takes operand tiles at issue for this reason. |
| E6 | 2026-10-28 | text (settled by the v0 RTL, consistent with the spec) | `MMA` with `K = 0` is `BAD_SHAPE`; `K > 128` is `BAD_SHAPE` under `fixed48` (the window assumes ≤ 128 products; the compiler splits K). `LOAD.IDX` on block-scaled formats and `STORE.2D f4.r16` were `BAD_QUALIFIER` in the v0 core and are implemented in phase 8 K1 (both are on the V4.1-Flash KV path). `SEND`/`RECV` are `BAD_OPCODE` until COMM exists. `VROWMAX` uses the `+0 > −0` tie rule (`np.maximum`). |
| E7 | 2026-10-29 | text (§1, §2.2, §5 are normative for hardware) | The scratchpad access table (which queue reads and writes which scratchpad: §1's queue table, §2.2's "written by / read by" columns, and the per-instruction operand domains in §5) is **hardware**: the v1 core instantiates exactly the 12 reading and 12 writing (scratchpad, client) pairs the table names (`aix_pkg::SP_READERS / SP_WRITERS`), and the bank-arbiter proof covers that set. An instruction or extension that reads or writes a scratchpad outside the table is an ISA change (new erratum) that also extends the table; the RTL faults it in simulation. Removing the unused pairs was worth 31 k LUTs (phase 8 L2), which is why the table is now load-bearing. *Amended by E9 (AT-6): the architectural content of this erratum is the (scratchpad, queue) permission set; client and port counts are v1 implementation facts.* |
| E8 | 2026-12-18 | clarification (§1, §5.6, §5.7, §8.1, §8.2, §8.4, §8.5, §10, §11.2; new §8.6). No instruction, opcode, edge or encoding change | Defines the events of an instruction (issue and completion; token publication, consumption and retirement), the producer-prefix rule for `PUSH`, happens-before by queue order and matched tokens with transitive chains, and DRAM ordering: accessed bytes and footprint bounds, store visibility at completion, load completion as finished sampling, program order of overlapping stores in the STORE queue, and the obligation to order cross-queue read-after-write and write-after-read pairs. §8.2's "once per write" wording becomes cumulative for tiles and DRAM. A successful `FINISH` implies every store has completed; a fault does not roll back completed stores and leaves bytes an incomplete store may have modified unspecified. Scope: one program on one core, and successive programs on that core under stated conditions; nothing for the host, other cores, COMM, translation aliases or durability. Adds the simulator/verifier diagnostic `UNORDERED_DRAM_ACCESS` (not a fault code). Reason: tokens were defined over tiles only and completion was undefined, so a stream missing a STORE→LOAD dependency passed the simulator's checks and read stale data (found by aix-compiler C2.1-R). Acceptance of this contract is not evidence that an implementation conforms: the open implementation obligations are recorded in `docs/review/E8-decision-record.md`. |
| E9 | 2026-12-18 | access-table reconciliation (§1, §2.2, §4, §5.1, §5.2, §5.3, E7). No instruction, opcode, field, edge or encoding change | **Clarified existing permissions**, each already granted by an instruction in §5: AT-1 WGT is written by VEC through `VCVT` only (§5.3; v0.1.3 "ACC→WGT/INP move"); AT-2 ACC is written by LOAD through `LOAD.IDX` only, `LOAD.2D`/`LOAD.3D` into ACC remain illegal (§5.1; v0.1.2 "f32 gathers into ACC"); AT-3 STATE is written by LOAD through `LOAD.2D`/`LOAD.3D` (§1, §5.1); AT-4 VEC is written by COMM through `RECV` (§1, §5.5); AT-5 the COMM accesses are defined and identified as not implemented in v1 (E6). The queue and scratchpad tables of §1 and §2.2 become summaries of the per-instruction operand domains of §5. **E7 clarified** (AT-6): E7's architectural content is the set of (scratchpad, queue) permissions; the number of physical clients, ports or pairs an implementation instantiates is not an ISA invariant. **Editorial** (AT-9): v1 MMA reads VEC for masks only (no scale operand exists in v1; `MMA.MX` is reserved, §13); the §2.2 table, which a paragraph split in two, is rejoined. **Newly established** (AT-7): `VNEG` operand domain ACC/VEC in place, IEEE 754 negate over the valid region, valid region unchanged; its `P-ready` effect stays open (TS-1). **Recorded as open, not decided**: `VFILL` is encoded-undocumented (AT-7); `row0`/`col0` of `LOAD.2D`/`LOAD.3D`/`STORE.2D` exist and have no specified addressing meaning (AT-8, G-4); the legal qualifier for `LOAD.IDX` into ACC (§4). Implemented RTL behaviour was used as evidence only, never as the basis of a permission. Decision record: `docs/review/E9-decision-record.md`. |
| E10 | 2026-12-19 | semantic clarification resolving contradiction M-8 (§5.3, §9; new §9.1). No instruction, opcode, field, edge, fault code or encoding change | §9's `VEXP2` cutoff (inputs ≤ −127) and its 2-ulp guarantee could not both hold for BF16 inputs in (−134, −127] (contradiction M-8: the guarantee required a non-zero subnormal, the cutoff exactly 0; E9 stated no precedence). The cutoff is kept, applies to every SFU input ≤ −127, and returns exactly +0; the guarantee does not apply there. `VRCP`, `VLOG2` and `VSIGMOID` have no cutoff. The guarantee applies to SFU inputs in the BF16 input domain, now defined, as \|bf16(y) − ref(x)\| ≤ 2 ulp(ref(x)), with ref(x) the exact value rounded to BF16 to nearest even and the unit defined for normal, subnormal and zero references. These roundings define a measurement and state no rounding of any instruction. No accuracy is stated for other binary32 inputs. Special values of `VEXP2`/`VRCP` are stated (§9.1). `VROWMAX`/`VMAX` propagate NaN, and a `VMAX` tie between +0 and −0 gives +0. A NaN result's sign, payload and quietness are not specified. The fused forms keep the v0.1.0-E9 text: the rounding of the fused subtraction and the values `VEXP2.SUM` adds are deferred. VEC and `VCVT` rounding and the row-sum association beyond E1 remain outside the ISA (numerical-profile requirements). The E9 text is the specification at `6783f6a` and keeps its meaning. Decision record: `docs/isa-s1/closure/E10-final-wording.md`; application record `docs/isa-s1/application/application-record.md`. |
| E11 | 2026-12-19 | semantic clarification (§5.4; exceptions to §2.1 and the §5.4 `row0` union for this form only). No instruction, opcode, field, fault code, edge or encoding change | Under v0.1.0-E10 and earlier (E8 and E9 included), an `MMA` with no output columns (N = 0) was unspecified: neither explicitly legal nor explicitly illegal. From this revision, an `MMA`, or an `MMA.T` with T_K = T_N, with N = 0 is legal where the same instruction with N ≥ 1 is legal and established, when it meets every requirement of that form, `P-ready`, K ≥ 1 (E6) and token obligations included. For ordering it accesses its operands as the N ≥ 1 form does (`acc` written, or read and written when accumulating), with no physical access implied. It is zero work: no element of `acc` is computed or written, and no operand element need be read. The data, the valid region and the `P-ready` attribute of `acc` are unchanged, with or without accumulation. It completes and orders as any work instruction, and after completion it affects no state, no result and no legally reused resource. It establishes nothing for `MMA.MASKED`, `row0 ≠ 0`, `wide = 1`, M = 0 or partial tiles; other zero extents and T_K ≠ T_N are not addressed. Raised by the RTL owner as K-3. Decision record: `docs/isa-s1/k3-mma-n0-clarification.md` (revision 2, final) and `k3-mma-n0-disposition.md`. |
| E12 | 2026-12-19 | newly established semantics for an encoded-undocumented instruction (§5.3); prohibition of two destination and extent classes. No opcode, field, edge, fault code or encoding change | Under v0.1.0-E11 and earlier, `VFILL` was encoded-undocumented (E9, AT-7). From this revision, `VFILL dst, imm, rows_valid, cols_valid` is specified for one ACC slot or a 2-D VEC tile with 1 ≤ `rows_valid`, `cols_valid` ≤ the tile shape: it writes the binary32 pattern of `imm` bit for bit into rows `[0, rows_valid)` × columns `[0, cols_valid)`, sets the valid region to that extent, clears `P-ready` of an ACC `dst`, and accesses no DRAM. The reference kernels' three forms are in this domain. `dst` in INP, WGT or STATE, or an extent beyond the tile, is illegal. Row-tile, INT32 and zero-extent forms remain unspecified. An illegal or unspecified `VFILL` is not conformant; its execution is not specified, no hardware fault is mandated, and a checker diagnostic is not a fault code. Decision record: `docs/isa-s1/closure/vfill-final-wording.md`. |
| E13 | 2026-12-19 | semantic clarification (§8.2 new obligation 5 and tile access classification; §8.4). No instruction, opcode, field, edge, fault code or encoding change | Under v0.1.0-E12 and earlier (E8 and E9 included), whether an unordered write-after-write on a tile by two queues, with no later read, was non-conformant was ambiguous: §8.2 defined conflicts for DRAM only, and its tile obligations covered read-after-write and write-after-read. Evidence classified under those revisions as conditional on this question keeps that classification. From this revision, two writes of one tile by different queues must be ordered by happens-before whether or not the tile is read. An unordered conflict makes the stream non-conformant and leaves the tile's elements, valid region and `P-ready` unspecified; a later ordered write specifies only what it writes and sets, never unwritten elements. For ordering, an instruction writes every tile §5 gives it as a destination and reads every source, by reference: a `LOAD.*` that sets its `dst`'s valid region (even to empty) writes it, and an `MMA` with N = 0 writes `acc` (E11). The classification is distinct from data and metadata effects, makes no form legal (zero-extent forms included) and requires no physical access. Detection is a checker diagnostic, not a fault code, and hardware need not detect it. Raised by the RTL owner as B-1 and C-10. Decision record: `docs/isa-s1/closure/tile-write-ordering-clarification.md`; application record `docs/isa-s1/application/application-record.md`. |
| E14 | 2026-12-20 | semantic clarification of the host protocol (§10; new §10.1 to §10.5). No instruction, opcode, field, token edge, fault code, status-word field or encoding change | Formerly E-RR. For every hardware fault code (`TOKEN_TIMEOUT` and `TOKEN_LEAK` included), the status word and the stop are latched until reset: from the fault the front end starts no fetch, no instruction is dispatched, no control instruction is executed, no work instruction issues, no `PUSH` publishes or `POP` consumes a token, no `PUSH`/`POP` retires and no `FINISH` succeeds, and nothing else (time, any change of an internal counter, completion of pre-fault work, the return of a pre-fault fetch, `start`, status reads) ends the stop; a fetch is the front end's read of a stream word and starts at its request; a fetch started before the fault may return its word or be abandoned, and the word is not dispatched or executed; work issued before the fault may complete or be abandoned; how the stop is held is not specified. If several faults are visible at once, one is reported by a deterministic implementation-defined choice. `start` after a fault has no effect. Reset is the only recovery; a program is restarted, never resumed. After reset the core's control state is initial, queues and token FIFOs are empty, every valid region is empty and no tile is `P-ready`; scratchpad data, descriptors and registers are unspecified; DRAM is unchanged and nothing is rolled back. Pre-reset work may complete or be abandoned, but none of its effects is observable in core-local architectural state after reset, nor is any word returned by a pre-reset fetch. Memory-write quiescence, system resource release, host coherence and reinitialization remain outside the ISA. Raised by the RTL owner (SR-4, SR-5, R-2, R-4); architecture decisions `aix-arch` docs/150, docs/153, docs/157 ERN-6, docs/161 RRH-1 to RRH-4, docs/165 EHR-1 to EHR-9 (EHW-1 to EHW-6 applied). Decision record: `docs/isa-s1/application/reset-erratum-reconciled.md`; candidate record `docs/isa-s1/release-prep/E-RR-candidate.md`. |
| E15 | 2026-12-20 | informative correction (§9, new informative bullet; E5's accuracy sentence superseded). No normative text, numerical result, instruction, opcode, field, token edge, fault code or encoding change | Under v0.1.0-E14 and earlier, E5 stated informatively that the `fixed48` result is, relative to E1's binary32 sums, "bounded by `2^-23 · 128 · max|A row| · max|B col|` in general". That statement is false. A legal `MMA` with K = 128 exceeds it by a factor of about 1.98, and cases with no truncation exceed it by a factor of 8 or more, because of E1's own rounding (example: A = 128 × 1.0, B = 64 × 255/128 then 64 × 255 · 2^-18). It is **superseded**. E5's row is kept unchanged as the record. The `fixed48` definition, E1, E6 and §9's conformance tolerance are unchanged. The new §9 bullet separates the exact dot product, the pre-conversion `fixed48` sum, the rounded binary32 result and E1's `f32` result. It gives the exact-sum condition and the truncation bound (2^-15 + 2^-18) · A* · B* on the pre-conversion sum, then the conversion rounding (normal and subnormal ranges) and the overflow exclusion. It states no bound relative to E1. It keeps the historical measurements with their data, baseline and provenance (E5's "aix-rtl's `README.md` §3" is tcta `701d777` `rtl/README.md` §3, whose figures are against E1's sums), and records RTL bit-exactness as an implementation claim. Raised by the RTL owner as W-F1 (`aix-rtl` `docs/rtl-e8/e5-window-bound-derivation.md`). Decision record: `docs/isa-s1/release-prep/wf1/E15-candidate.md`. |
| E16 | 2026-12-20 | clarification establishing minimum tile-state semantics (§2.1, §5.4, §6.3; new §6.6). No instruction, opcode, field, edge or encoding change | Formerly E-S1D9 (the S1-D9 tile-state package). Defines full tiles and per-row vectors (column 0, region `(M, 1)`). The destination of `VROWMAX`/`VROWSUM`/`VEXP2.SUM` is a 2-D VEC tile (closes OD-3; the values `VEXP2.SUM` writes stay as E10 leaves them). `P-ready` is set by in-place `VCVT` at its completion and cleared at completion by every other instruction that names the ACC tile as a destination, whether it writes elements or only the valid region, except an `MMA` with N = 0 under E11, which leaves it unchanged. It is unchanged by reads, and not specified after a fault until reset (§10.3 (c)). Valid regions are stated for full tiles and per-row vectors under the elementwise VEC/SFU ops, `VCOPY`, in-place `VCVT` and non-`row0` MMA. The index meaning of `MMA.T` is stated when T_K = T_N. Partial tiles, masks, `wide`, `row0` addressing and T_K ≠ T_N remain open. The `VNEG` row of §5.3 cites §6.3 for its `P-ready` effect instead of open item TS-1 (editorial). Decision record: `docs/isa-s1/application/S1D9-final-wording.md`; candidate record `docs/isa-s1/e16/E16-candidate.md`. |
| E17 | 2026-12-20 | clarification of a defined addressing subset (new §6.7; references in §5.1, §5.2 and §8.6.4). No instruction, opcode, field, edge, fault code or encoding change | G-4 step 1. For `LOAD.2D` and `STORE.2D` with `row0 = col0 = 0`, a qualifier and operand pair that needs no conversion or whose dequantization §4 states (`LOAD.2D`: `bf16` into INP/WGT, `f32` into VEC/STATE, `i32` into VEC, `f8.t` into INP/WGT; `STORE.2D`: `f32` from FP32 elements, `i32` from INT32 elements of a 2-D VEC tile), `region.stride[1]` equal to the element size e, extents with 1 ≤ `rows_valid` ≤ `shape[0]` and 1 ≤ `cols_valid` ≤ `shape[1]` within the tile shape, and, for `STORE.2D`, `wide = 0` and `stride[0] ≥ cols_valid·e`: element (i, j) of the tile is the DRAM element at `base + i·stride[0] + j·e`, and the accessed bytes (§8.6.4) are exactly those elements' bytes. This is a defined subset, not a partition: no other form is made legal or illegal, and none gains a fault or a footprint. An access beyond `region.shape` and a block-scaled form with a nonzero `col0` stay unspecified. Nonzero offsets (G-4 step 2), `stride[1]` ≠ e, `LOAD.3D`, other qualifier pairs and conversions, valid regions, `wide`, zero extents and alignment are not addressed. Decision package `docs/isa-s1/g4/G4-decision-package.md` (branch `isa-s1/implementation`); candidate record `docs/isa-s1/e17/E17-candidate.md`. |

Numbering note: the table is in erratum order, not date order.

## 14. Open issues for v0.2

Candidates (consolidated in `docs/gate1-report.md` §3; closed items removed):
- BF16×2 (hi/lo) or FP32 operand mode on the array, for KDA-class numerics.
- Transposed A operand (`LOAD.2D transpose` or `MMA` A-transpose), to drop host-side kᵀ/gᵀ layouts.
- `LOAD.COUNT reg, region` or tagged tokens, to keep the MoE trip-count round trip inside the LOAD queue.
- Fused scale-then-exp2 for a row vector (`VEXP2 t, vec, scale`).
- `STORE.2D` f32 output preferred by the compiler when the output dtype is wider than bf16.

Open questions:

1. ~~`VTOPK` over 384 router scores~~ — resolved: VEC row tiles with `T_VR = 512` (§2.2).
2. `RECV.ANY` ordering guarantees across ragged combine; may need a sequence number in the tag.
3. Whether `LOAD.IDX` should accept a second index tile (2-D gather: expert id × token) or the compiler flattens on the host.
4. Exact `band` mask semantics for SWA with replay (window 128 across tile boundaries).
5. Whether `LOAD.IDX` should take a destination tile *group* so a 576-wide row lands in 4.5 tiles with one instruction and one DRAM read, instead of the `col0` repeat form; decide from the cycle model's gather-efficiency numbers.

---

## Appendix A. Normative DRAM layouts for block-scaled formats

**`f8.b32` / `f4.b32` (weights).** Matrix `[K, N]` stored as a grid of `32×32` blocks, row-major over blocks, each block row-major; payload array followed by a `[K/32, N/32]` array of UE8M0 scales. For `f4`, two elements per byte, low nibble first.

**`f4.r16` (KV entry).** One entry = 576 channels (512 nope + 64 rope) of E2M1 packed 2/byte = 288 B, followed by 36 E4M3 scales (one per 16 channels), followed by 60 B of zero padding, total 384 B, 64-byte aligned. Entries are contiguous with `stride[0] = 384`.

**`f8.t` (Engram rows).** Row of 256 E4M3 values, FP32 scale in the descriptor, 256 B, 64-byte aligned.

## Appendix B. Triangular-solve macro (KDA)

For `C = 64` and `A = I + L` with `L` strictly lower-triangular, computed as `A^{-1} = Σ_{j=0}^{5} (−L)^j` by repeated squaring:

```
T0 = -L                          (VEC: negate masked ACC tile)
P  = I + T0                      (VEC add identity from VEC tile)
for s in 1..log2(C):             (6 steps)
    T = T × T                    MMA.MASKED (lower mask), ACC
    P = P × (I + T)              MMA, then VADD
```

Exact for strictly lower-triangular `L` of size ≤ 64. Cost: 12 MMAs + 8 VEC ops per chunk; promote to an instruction only if the cycle model shows it on the critical path.
