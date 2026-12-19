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
