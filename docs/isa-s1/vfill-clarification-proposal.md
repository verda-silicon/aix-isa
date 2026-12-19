# VFILL — clarification proposal (AT-7, not normative)

> **Later (semantic errata closure):** the bounded domain is accepted; final wording `closure/vfill-final-wording.md`
> (V-2 accepted, V-6 = H-a, V-7 = illegal). §1–§7 are kept as the record.

Status: **proposal for an owner decision.** `VFILL` remains *encoded-undocumented* in v0.1.0-E9 and in
the metadata. Nothing below is a permission. Implemented behaviour is cited as evidence of what exists,
not as the basis of the proposal.

**Latest revision: §7, revision 3.** §3, §6 and the other sections are kept as the record.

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

## 7. Bounded proposal, revision 3 (wording review of `12555b5`)

**Status.** This is a proposal for final wording review. It is **not normative**, and it is not applied.

- §6 (revision 2) is kept as the record. §7 supersedes it where they differ.
- The goldens and the encodings are unchanged.
- Current RTL behaviour is **not** legalized. RF-10 remains a feasibility input only.

### 7.1 Dispositions taken into this revision

| Item | Disposition from the review | Effect here |
|---|---|---|
| Golden subset G-1 to G-3 (§6.1) | **accepted as the minimum required specification-coverage target** | Tier 1, below |
| Immediate bit patterns | preserve exactly: `0xF149F2CA` (the binary32 nearest −1e30) and `0x00000000` (+0) | written bit for bit, no conversion |
| Row-tile destinations | **not added** to the approved subset | outside the domain, and not specified |
| INT32 VEC tiles | **not added** | outside the domain, and not specified |
| Zero extents | **not included** in the approved domain | outside the domain, and not specified |
| Fault code | **none introduced** | — |
| Illegal forms | distinguish a static diagnostic from the architectural handling of an executed form; name the existing fault semantics; record the decision instead of assuming that execution continues | §7.4 |

### 7.2 Domain, in three tiers

| Tier | Forms | Status in this proposal |
|---|---|---|
| **1. Approved minimum (required coverage)** | G-1: VEC 2-D FP32 tile, `rows_valid = 64`, `cols_valid = 1`, `imm` = `0xF149F2CA`. G-2: the same with `imm` = `0x00000000`. G-3: ACC slot (one), `rows_valid = 64 = T_M`, `cols_valid = 128 = T_N` (full), `imm` = `0x00000000` | specified by §7.3 |
| **2. Proposed extension, same rule (decision V-2)** | ACC slot or VEC 2-D tile with 1 ≤ `rows_valid` ≤ tile rows and 1 ≤ `cols_valid` ≤ tile columns, and any 32-bit `imm` pattern (−0 and NaN payloads included) | specified by §7.3 **only if V-2 is accepted**. Otherwise as tier 3 |
| **3. Outside the domain** | (a) a VEC **row tile** `dst`; (b) an **INT32** result (an `imm` meant as an integer, or a tile used as INT32 afterwards); (c) `rows_valid = 0` or `cols_valid = 0`; (d) `dst` in INP, WGT or STATE; (e) an extent beyond the tile; (f) `wide` (does not exist for `VFILL`) | **not specified.** E9's sentence applies: "An encodable `VFILL` is not thereby a conformant executable instruction." (a) to (c) are **undecided**: they are neither legal nor illegal. (d) and (e) are **proposed illegal** (decision V-7) |

### 7.3 Proposed text (revision 3)

> **`VFILL dst, imm, rows_valid, cols_valid`** (E-number at acceptance)
>
> **Domain.** `dst` is one ACC slot, or a 2-D VEC tile. [V-2: Tier 1 only: the extents and immediates of G-1 to
> G-3. / Tier 2: 1 ≤ `rows_valid` ≤ the tile's rows and 1 ≤ `cols_valid` ≤ its columns, any `imm`.] Other forms
> are outside the domain (below).
>
> **Semantics.** Within the domain:
> - Writes the 32-bit pattern of `imm` (an IEEE binary32 value, E1), unchanged, into every element of rows
>   `[0, rows_valid)` and columns `[0, cols_valid)` of `dst`. No conversion and no rounding take place:
>   `0x00000000` is +0, and `0xF149F2CA` is the binary32 value −1.0000000150474662 × 10³⁰.
> - The written elements are FP32 elements.
> - After completion, the valid region of `dst` is `(rows_valid, cols_valid)`. Elements outside it are undefined
>   (§2.1).
> - A `VFILL` into ACC names that tile as a destination. It clears `P-ready` at its completion (E11 §3 rule 2, if
>   accepted; otherwise TS-1).
> - It accesses no DRAM byte (§1). Its token obligations are those of any VEC write (§8.2, §8.4, E4).
>
> **Outside the domain.**
> - A `VFILL` into a VEC row tile, one that is meant to produce INT32 elements, or one with `rows_valid = 0` or
>   `cols_valid = 0` is not specified in v0.1.
> - [V-7: A `VFILL` whose `dst` is in INP, WGT or STATE, or whose extent exceeds the tile, is illegal.]
> - Neither kind is a conformant executable instruction (E9).
> - Its architectural handling is [V-6] (§7.4).

### 7.4 Illegal and out-of-domain forms: diagnostics, existing faults, and the decision required

**Existing fault semantics that could apply.** None of the following is a §10 fault code that an out-of-domain
`VFILL` triggers under current text.

| Existing rule | Applies to an out-of-domain `VFILL`? |
|---|---|
| `UNTOKENED_READ` / `UNTOKENED_WRITE` (§8.4, E4; simulator only) | **yes, as to every instruction**, by reference. They are independent of the domain question |
| `BAD_SHAPE` (§10, decode) | **no** under current text. Its triggers are E6's (`MMA` K = 0; K > 128 under `fixed48`). Using it for `VFILL` would be a **new trigger for an existing code** (V-6 H-b), not a new code |
| `BAD_QUALIFIER`, `BAD_EDGE` | no: `VFILL` has no qualifier and no edge |
| E7 / E9 AT-6 (access outside the permission set "is an ISA change … the RTL faults it in simulation") | VEC writes INP and STATE within the queue permissions (§2.2). VEC writes WGT only through `VCVT` (E9 AT-1), so a `VFILL` into WGT is outside the operand-domain permission. E7 assigns no §10 code. The RTL's simulation fault is evidence [T], not ISA |
| §8.6.5, §10 "hardware faults stop all queues" | applies only if a fault is raised |

**Static diagnostic** (no change requested). A verifier, or the reference simulator in conformance-checking mode,
reports an out-of-domain `VFILL` as non-conformant.
- The precedent is `UNORDERED_DRAM_ACCESS` (§8.4): a diagnostic identifier, not a §10 fault code, with no
  status-word encoding and no hardware detection obligation. The identifier is assigned at acceptance.
- These are statically decidable from the word and the device descriptor: `dst` scratchpad, row versus 2-D kind,
  extents against the tile shape, and zero extents.
- Whether a tile is "meant" as INT32 is not decidable from the word. (b) is therefore diagnosable only where the
  consumer is known.
- A diagnostic says only that the stream is non-conformant. It says nothing about what a machine does.

**Architectural handling of an executed out-of-domain form (decision V-6).** This is not assumed. In particular,
execution is not assumed to continue.

| Option | Text | Consequence |
|---|---|---|
| **H-a** | "Its execution is not specified: v0.1 states nothing about its effects, about the state of any tile or DRAM afterwards, about whether later instructions execute, or about the status word." | no new hardware obligation. It is consistent with E9's existing sentence and with §8.4 ("RTL is tested only with conformant streams"). No containment is promised |
| **H-b** | "It is a decode fault, `BAD_SHAPE`. All queues stop (§10), and the state is as after any fault (§8.6.5)." For the statically decidable set: (d), (e) and, if the owner chooses, (c) | containment, with an existing code. It adds a **hardware detection obligation** and a new `BAD_SHAPE` trigger. RF-10 must show feasibility. The RTL bounds-checks the extent at `vec_unit.sv:554` [T], with its fault code unread. Putting (c) in H-b's set would **prohibit** zero extents, and so close an open question |

**Recommendation.** H-a until RF-10 reports, and then the ISA owner decides on H-b. Under neither option does an
out-of-domain `VFILL` become conformant.

### 7.5 Decisions required (revision 3)

| # | Decision | State |
|---|---|---|
| V-1 | Golden subset as minimum coverage | **decided** (accepted) |
| V-2 | Tier 2: other non-zero extents and any `imm` on ACC and VEC 2-D | open; recommended, with the same rule |
| V-3 | Row-tile destinations | **not in the approved domain**. Undecided, for a later erratum |
| V-4 | INT32 results | **not in the approved domain**. Undecided |
| V-5 | Zero extents | **not in the approved domain**. Undecided |
| V-6 | Handling of an executed out-of-domain form: H-a or H-b | open; H-a recommended for now |
| V-7 | Declare (d) and (e) illegal, or leave them unspecified | open; "illegal" recommended. It closes no question that the goldens need |

Unchanged: the three FA goldens (SHA-256 in §6.1), the `VFILL` encoding (opcode 27, fields `dst`, `rows_valid`,
`cols_valid`, `imm`), and the metadata record (`encoded-undocumented`).
