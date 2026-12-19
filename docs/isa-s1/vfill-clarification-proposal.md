# VFILL — clarification proposal (AT-7, not normative)

Status: **proposal for an owner decision.** `VFILL` remains *encoded-undocumented* in v0.1.0-E9 and in
the metadata. Nothing below is a permission. Implemented behaviour is cited as evidence of what exists,
not as the basis of the proposal.

## 1. What is fixed today

| Item | Source |
|---|---|
| opcode 27, VEC queue | §12, `isa_encoding.json` |
| fields `dst` (tref, A), `imm` (f32, imm), `rows_valid` (u16, C), `cols_valid` (u16, D); no flags | §12 `FIELD_SPECS` |
| a host-array form exists in the assembler and simulator and has **no encoding** | `encoding.py` (`EncodeError`) |

## 2. Questions and evidence

| Question | TCTA functional model (`701d777` `machine.py` `_op_VFILL`) | v1 RTL (`462245c` `vec_unit.sv`) | Existing uses | Proposal |
|---|---|---|---|---|
| Destination domain | no check: any scratchpad | write-only slices through the VEC write client, which reaches INP, WGT, ACC, VEC, STATE (`aix_pkg.sv:119–125`); bounds-checked against the slot shape (`vec_unit.sv:554`) | ACC (`aix-compiler` FA: `fill(o, 0.0, …)`), VEC 2-D (FA row statistics `m`, `l`; RTL `vec` vector), VEC row (RTL `loop` vector, `cols_valid = 16`) | **ACC and VEC** (preferred starting point). INP / WGT / STATE excluded until a use is shown: BF16 storage raises the rounding question below |
| Immediate | float32 value | the 32-bit immediate written to every lane (`vec_unit.sv:235`) | 0.0, −inf (`NEG_INF_IMM`), −1e30 rounded | IEEE binary32, written **exactly** into an FP32 element; an INT32 VEC tile would need a statement of reinterpretation, which is a separate question |
| Written extent | `[rows_valid, cols_valid]` from row 0, col 0 | `m = C`, `n = D` (`vec_unit.sv:538`) | always the full intended region | rows `0 … rows_valid−1`, columns `0 … cols_valid−1`; `rows_valid ≤` tile rows and `cols_valid ≤` tile columns, else `BAD_SHAPE` |
| Valid region | replaced by `(rows_valid, cols_valid)` | metadata write with `rows = M, cols = N` (`vec_unit.sv:376`) | relied on: a later in-place VEC op uses it | **replace** with `(rows_valid, cols_valid)`, consistent with §2.1 for instructions that carry those fields |
| Elements outside the extent | unchanged | not written | none relied on | undefined (GR-1), as for every partial write |
| `P-ready` | cleared (any write) | `pready = 0` | — | follows the general TS-1 ruling; no VFILL-specific rule |
| Wide ACC | not supported (no flag); the TCTA prototype fills each of the four slots separately | no wide path | prototype `tile_tir_to_program.py:732` | **not applicable**: one slot; a wide tile takes four `VFILL`s |
| Partial writes / `row0` | none | none | none | none |
| Row vs 2-D VEC kind | both | both | both | both kinds allowed |

## 3. Proposed text (for a future erratum, not applied)

> `VFILL dst, imm, rows_valid, cols_valid` | dst ∈ ACC/VEC | Write the binary32 value `imm` into every
> element of rows `[0, rows_valid)` and columns `[0, cols_valid)` of `dst`; `BAD_SHAPE` if the region
> exceeds the tile. The valid region of `dst` becomes `(rows_valid, cols_valid)`. One slot; `wide` does
> not apply. Effect on `P-ready`: as any VEC write into ACC (TS-1).

## 4. Decisions needed

1. Domain: ACC/VEC only, or also INP / WGT / STATE (and then the BF16 rounding of `imm`)?
2. INT32 VEC tiles: is `imm` written as a bit pattern, converted, or illegal?
3. Should `rows_valid = 0` or `cols_valid = 0` be legal (an empty write that still replaces the valid
   region)? Neither model nor RTL rejects it.
4. TS-1, which VFILL inherits.

## 5. Status after the compiler's M2-B contract resolution (`aix-compiler` `973888d`)

- **The proposal is not withdrawn.** The compiler recommends peeling the first FlashAttention iteration (D-1).
  Under that choice its bounded M2-B-0 stream contains no `VFILL`, so AT-7 is not a blocker for that workload.
  AT-7 continues independently on these grounds:
  - the reference kernel and the `fa_nkv1/4/8` goldens emit `VFILL` (−1e30, 0, 0);
  - `aixc` still lowers it;
  - the VFILL form remains the compiler's alternative to peeling.
- **A numerical point for question 1.** The compiler's sign-of-zero analysis assumes a fill of +0. A ruling on
  `imm` representation should state that `VFILL` writes the binary32 value of `imm` bit for bit (so `0` is +0 and
  `-0.0` is −0), or whatever the owner decides instead. See `fa-numerical-interface-assessment.md` §4.

## 6. Bounded proposal, revision 2 (FlashAttention clarification release)

**Status.** This is a required specification-coverage task for the existing reference kernels and goldens. It
remains a proposal and is not normative.

- It supersedes §3 where they differ. §1–§5 are kept as the record.
- The goldens and the encodings are unchanged.
- Current RTL behaviour is **not** legalized by this text. The RTL owner is asked for evidence (RF-10 in
  `fa-clarification/owner-requests.md`).

### 6.1 The subset exercised by existing goldens (required coverage)

The goldens were decoded statically from `aix-compiler` `973888d` `tests/golden/*.aix` with this repository's
decoder. Nothing was executed elsewhere.

`VFILL` occurs **only** in the three FlashAttention goldens, three times each, with identical operands. The other
nine goldens contain none.

| Golden | SHA-256 |
|---|---|
| `fa_nkv1.aix` | `092a9e54868c71620c66300d18b15255e1111e6cb4ea4cfefc8a1c4873022468` |
| `fa_nkv4.aix` | `92ead7ab3b9bd7b23ab9a8ecad0016e25875710b9dabd3af59f6a387a61bb9d0` |
| `fa_nkv8.aix` | `15062852b370c9362773b16fe82912bdd9bb5881216f8f65531e5dd4546c340e` |

| # | `dst` | `imm` bits (binary32) | Value | `rows_valid` × `cols_valid` | Kernel role |
|---|---|---|---|---|---|
| G-1 | VEC slot 0 | `0xF149F2CA` | −1.0000000150474662e30 (nearest binary32 to −1e30) | 64 × 1 | m_old, a per-row vector |
| G-2 | VEC slot 1 | `0x00000000` | +0 | 64 × 1 | l, a per-row vector |
| G-3 | ACC slot 1 | `0x00000000` | +0 | 64 × 128 (full) | O |

The kind of the VEC slots (2-D or row) is fixed by the device descriptor and is not visible in the stream. The
kernel declares them as 2-D per-row tiles.

**Coverage needed.** The minimum is: an FP32 ACC full tile, and an FP32 2-D VEC per-row vector `(64, 1)`. Both
take a binary32 immediate written exactly, including +0.

### 6.2 Proposed text (revision 2)

> **`VFILL dst, imm, rows_valid, cols_valid`** (E-number at acceptance)
>
> **Operands.** dst ∈ ACC, or VEC [2-D tile; row tile: **open**].
>
> **Semantics.**
> - Writes the 32-bit pattern of `imm` (an IEEE binary32 value, E1), unchanged, into every element of rows
>   `[0, rows_valid)` and columns `[0, cols_valid)` of `dst`.
> - No conversion and no rounding take place. The sign of zero is kept: `0x00000000` is +0 and `0x80000000` is −0.
>   NaN payloads are kept.
> - The destination holds FP32 elements.
> - After the instruction, the valid region of `dst` is `(rows_valid, cols_valid)`.
> - Elements outside it are undefined (§2.1).
> - A `VFILL` into an ACC tile clears `P-ready` (E11 §3, if accepted; otherwise TS-1).
> - One slot only. `wide` and `row0` do not exist for `VFILL` (§12). A wide tile takes one `VFILL` per slot.
>
> **Illegal forms.** A `VFILL` is not a conformant instruction if any of these holds:
> - `dst` is in INP, WGT or STATE;
> - `rows_valid` exceeds the tile's rows, or `cols_valid` its columns;
> - [`rows_valid` or `cols_valid` is 0: **open**].
>
> Such a `VFILL` still encodes, because the encoding is unchanged. Its execution is not specified. The reference
> simulator and verifiers report it as a diagnostic. It is not a §10 fault code, and hardware need not detect it
> (the `UNORDERED_DRAM_ACCESS` precedent, §8.4).

**What the subset needs and what goes beyond it.**

| Item | Golden subset needs | Beyond the subset (proposed, or still open) |
|---|---|---|
| Destination | ACC full tile; VEC 2-D per-row vector `(64, 1)` | other VEC 2-D extents (proposed); **row tiles (open)**; INP, WGT, STATE (illegal, so no BF16 rounding question arises) |
| Immediate | binary32 bits written exactly; +0; the binary32 nearest −1e30 | NaN payload, −0 (proposed, same rule); **INT32 VEC tiles (open)**: bit pattern, conversion, or illegal |
| Extent and valid region | full ACC; `(64, 1)` | other partial extents (proposed, same rule); zero extents (open) |
| `P-ready` | not exercised (O is not an A operand) | cleared, per E11 |
| `wide`, `row0` | none | not applicable |

### 6.3 Decisions needed

1. Approve the golden subset as the required coverage.
2. Row-tile destinations.
3. INT32 VEC tiles.
4. Zero extents.
5. Diagnostic versus fault for illegal forms.

Each is an ISA-owner decision. The RTL owner's evidence (RF-10) is a feasibility input only.
