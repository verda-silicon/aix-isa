# ISA-S1 — FlashAttention numerical interface: existing guarantees and unresolved semantics

**Status.** Accepted as documentation only, within its reported scope, by the FlashAttention numerical-interface
acceptance release. The text below is kept as submitted at `1c687d6`. Corrections A-1 to A-5 are in
`fa-clarification/nc-decision-record.md` §4, and the proposed wording is in `fa-clarification/`.

Originally: assessment only, not normative. It changes no specification text, metadata record, schema, opcode,
encoding, default or numerical setting. Branch `isa-s1/implementation`, within the existing ISA-S1 authorization.

- **Contract assessed.** `spec/aix-isa-v0.1.md` at specification revision **v0.1.0-E9** (main `6783f6a`).
  "§" refers to that file.
- **Consumer requirement reviewed.** `aix-compiler` `973888d`, `docs/m2b-contract-resolution.md` (read only).
  "Compiler X-n" and "D-n" refer to that document. They are not this repository's X-1..X-9 conformance items.
- **Target evidence read, and used as evidence only:**
  - `tcta` `701d777`: `sim/tcta/machine.py`, `sim/tcta/dtypes.py`, `rtl/src/sfu.sv`;
  - `aix-rtl` `7ddd252`: `rtl/sfu.sv`, `rtl/vec_unit.sv`, `README.md`.

  Nothing was executed in those repositories. No guarantee below rests on what they do.
- **Unchanged.**
  - Architecture A stays normative; B56/S24 stays experimental.
  - NPD-1..NPD-6 are untouched. Nothing here decides a numerical-profile question; such questions are only
    identified and routed.
  - S1-c's rule stands: the metadata references numerics and never represents them. No record of
    `isa_semantics.json` changes.

Labels used throughout:

| Label | Meaning |
|---|---|
| **E** | Established: stated by a v0.1.0-E9 clause, quoted |
| **T** | Target-specific: what an implementation does. It is evidence, not a guarantee |
| **U** | Unresolved semantics: the ISA is silent or ambiguous; a clarification can settle it without numerics policy |
| **P** | Unresolved numerical-profile decision: settling it fixes or extends a numerical result, so it needs the architecture owner, and the RTL owner for feasibility |
| **K** | Contradiction: two clauses cannot both hold. It is recorded and not resolved by precedence (S1-D1) |

## 1. Summary

1. **No ISA accuracy bound applies to the SFU inputs FlashAttention actually produces.**
   - §9 bounds `VEXP2`/`VRCP` "over the BF16 input domain".
   - The scaled scores, their differences from the row maximum, and the row sums are binary32 values that are
     generally not BF16 values.
   - The compiler's `sfu = target` meaning "the target's SFU result, within §9" is therefore vacuous for those
     inputs (§3, N-2).
2. **The fused form is under-specified.** For `VEXP2 t, vec` and `VEXP2.SUM` the ISA does not state whether the
   subtraction is rounded to binary32. It does not say what the −127 rule and the accuracy bound apply to, or what
   the row sum adds up (N-3). Whether the row sum `l` is guaranteed non-zero depends on this.
3. **The ISA states no rounding rule for any VEC elementwise arithmetic.** This covers `VSUB`, `VMUL`, `VADD`,
   `VSCALE_ACC` and the `VCVT` BF16 rounding mode.
   - §9 covers MMA, SFU and dequant only.
   - The compiler's citations "§5.3: `VMAX` is binary32 max; `VSCALE_ACC` is fl32(O·α)" go beyond what §5.3 says
     (N-5, N-6).
4. **Special values are mostly unspecified.**
   - Specified: `VEXP2` returns exactly 0 at or below −127 and gives no NaN for −∞ (§9); `VROWMAX` ties +0 above
     −0 (E6).
   - Not specified: NaN for `VMAX`/`VROWMAX`, overflow, `VRCP` of 0 or ∞, subnormals, and the sign of `VEXP2`'s
     zero (N-1, N-4).
   - The compiler's sign-of-zero analysis for D-1 depends on that last one.
5. **New contradiction M-8 in §9.**
   - The exact-zero rule for `VEXP2` inputs ≤ −127 contradicts the 2-ulp bound for BF16 inputs in about
     [−133.5, −127].
   - Over that range the BF16 rounding of 2ˣ is a non-zero BF16 subnormal. At −127 it is 2⁻¹²⁷, 64 subnormal ulps
     from 0.
6. **Full-tile M2-B-0 is reachable without deciding the general partial-tile semantics.** A narrow "full-tile
   closure" clarification (NC-10) together with the OD-3 ruling would cover every valid-region fact B-0a and B-0b
   use. `MMA.T` is fully determined only because T_K = T_N in the configuration used (N-7).
7. **Peeling and VFILL.** With D-1 = peel, M2-B-0 needs no `VFILL`. AT-7 continues independently
   (`vfill-clarification-proposal.md` §5). The reference kernel and the goldens still use `VFILL`, so the item
   stays live.

## 2. Clause inventory (verbatim, v0.1.0-E9)

| Ref | Text |
|---|---|
| §2.1 | "Partial tiles are expressed by `rows_valid`/`cols_valid` fields on the instruction … Elements outside the valid region are undefined after the instruction." |
| §2.2 | ACC "FP32"; VEC "FP32 or INT32"; "A **2-D VEC tile** is `[T_M, T_V]` and holds per-row vectors (one value per ACC row, or a mask)." |
| §2.3 | "`f32` IEEE binary32"; "`bf16` BFloat16". (Types only, no arithmetic.) |
| §5.3 `VROWMAX` | "dst ∈ VEC, src ∈ ACC — Per-row max over valid cols." |
| §5.3 `VROWSUM` | "dst ∈ VEC, src ∈ ACC — Per-row sum." |
| §5.3 `VSUB`/`VMUL`/`VADD`/`VMAX` | "src ∈ ACC/VEC in place; vec ∈ VEC per-row or immediate — Row-broadcast elementwise; `VMAX` is the online-softmax `m_new = max(m_old, m_tile)`." |
| §5.3 `VSCALE_ACC` | "acc ∈ ACC (may be `wide`), vec ∈ VEC — `acc[r, :] *= vec[r]` in place (online-softmax O rescale)." |
| §5.3 `VCVT` | "converts an ACC tile to BF16 into INP (A operand) or WGT (B operand) … With `dst = src` and `q = bf16.inplace`, writes BF16 P into the ACC tile's storage for `MMA` A-from-ACC (§6.3)." dst also "ACC/STATE (FP32 move, or BF16 with `q`)". |
| §5.3 SFU | "`VEXP2 t` / `VRCP t` / `VLOG2 t` / `VSIGMOID t` — t ∈ ACC/VEC in place — SFU ops; accuracy ≤ 2 ulp BF16 after convert. `VEXP2` optionally fuses `VSUB` (`VEXP2 t, vec` computes `exp2(t − vec[r])`) and `VROWSUM` (`VEXP2.SUM t, vec, dst`)." |
| §5.4 `MMA.T` | "`MMA.T acc, a, b, accumulate` — as above — `b` is read transposed (for `Q·Kᵀ`)." "Accumulation is FP32. Inputs are BF16 (A from ACC is read as the BF16 payload written by `VCVT ... inplace`)." |
| §6.2 | "A consumer `MMA` must use the same valid bounds or accumulate garbage." |
| §6.3 | "`VCVT acc, acc, bf16.inplace` writes the BF16 rounding of each FP32 element into the low 16 bits of the same storage and marks the tile `P-ready`. … Reading an ACC tile as A that is not `P-ready` is a fault (`ACC_NOT_CONVERTED`). … its FP32 values are destroyed by the in-place convert." |
| §8.4 | `VALID_MISMATCH`: "an `MMA` consuming columns/rows beyond the producing load's valid region". |
| §9 SFU | "`VEXP2`, `VRCP`, `VLOG2`, `VSIGMOID` within 2 ulp of the BF16 rounding of the IEEE double result over the BF16 input domain; `VEXP2` must return exactly 0 for inputs ≤ −127 and must not produce NaN for `−inf`." |
| §9 MMA | "BF16 × BF16 products exact in FP32; accumulation order within a tile is implementation-defined but must be deterministic for a given configuration. Cross-tile accumulation order is program order." (E5: format implementation-defined.) |
| §9 tolerance | "Conformance tolerance for whole kernels against the PyTorch reference: max abs error ≤ 2⁻⁷ × row max". |
| §4, §9 dequant | "exact BF16 rounding (RNE)" applies to dequantization and to `f4.r16` egress, not to `VCVT`. |
| E1 | "Phase 7 fixes the reference orders to what the RTL does … `VROWSUM` / `VEXP2.SUM` sum with `sum_lanes` (v1: 16) lanes, lane l accumulating columns l, l+L, … sequentially, then a binary tree over the lanes. Immediates are IEEE binary32." (Kind: "clarification (no semantic change)".) |
| E6 | "`VROWMAX` uses the `+0 > −0` tie rule (`np.maximum`)." E6 also: `MMA` "`K = 0` is `BAD_SHAPE`; `K > 128` is `BAD_SHAPE` under `fixed48`". |
| §12 | `MMA.T` fields: `acc, a, b, accumulate`. It has no `wide` and no `row0`. `VEXP2.SUM` is its own opcode with `t, dst` and an optional `vec`. `VCVT` carries `inplace` and an optional `to_bf16` flag and no qualifier field. |

## 3. Findings

### N-1. `VEXP2` and `VRCP`: input domains and approximation bounds

| Fact | Label | Basis / note |
|---|---|---|
| Operand `t` is an ACC or VEC tile, in place; its elements are binary32 | **E** | §5.3, §2.2 |
| Accuracy is stated for BF16 inputs only: within 2 ulp of the BF16 rounding of the double-precision exact result | **E** | §9 |
| `VEXP2(x)` = 0 exactly for x ≤ −127, and no NaN for −∞ (implied by the first rule, since −∞ ≤ −127) | **E** | §9 |
| What "2 ulp BF16 after convert" measures: the binary32 result, or its BF16 conversion (which rounding?) | **U** | §5.3 "after convert" against §9's wording, which does not round the result. Under either reading a correctly rounded binary32 result conforms. The two readings differ only for results near the bound |
| Contradiction between the −127 rule and the bound for BF16 inputs in (−134, −127] | **K (M-8)** | §9 against §9. At x = −127 the reference is 2⁻¹²⁷, a BF16 subnormal, and 0 is 64 ulp away. The ISA does not say which rule governs |
| Sign of `VEXP2`'s exact zero (+0, or either sign) | **U** | §9 says "exactly 0" |
| `VEXP2` overflow (x ≥ 128), +∞ and NaN inputs; subnormal results for −127 < x < −126 (kept or flushed) | **U** | §9 is silent. A reference of +∞ makes the ulp bound meaningless |
| `VRCP` of ±0, ±∞, NaN and subnormal inputs; overflow of 1/x | **U** | §9 is silent. The compiler's "VRCP of 0 unspecified beyond §9" is correct |
| Whether SFU results are deterministic (the same input gives the same output across lanes, instructions and runs) | **U** | §9 requires determinism only for MMA accumulation order |
| Target: TCTA sim computes exp2 in binary64 from the binary32 input and rounds to binary32; `VRCP` is binary32 division | **T** | `machine.py` `_op_VEXP2`, `_op_VRCP` |
| Target: TCTA RTL and `aix-rtl` use table plus linear interpolation on binary32, with special values as listed in the `sfu.sv` header; `aix-rtl` checks SFU programs against a fixture at "row-relative 2⁻¹⁰" | **T** | `sfu.sv` header; `aix-rtl` `README.md` test table |

These two target implementations already give different SFU results for the same stream. That is why a claim
qualified "on TCTA" does not carry over to the v1 core, which is consistent with compiler X-16.

### N-2. Binary32 inputs versus the BF16-input guarantee

- **E.** The bound applies only over the BF16 input domain (§9).
- **U.** For a binary32 input that is not a BF16 value, v0.1 makes **no accuracy statement** of any kind.
  - The clause neither says the input is rounded to BF16 first, nor extends the bound.
  - The rounding-first reading is not supported by the text: the operand is an FP32 tile and nothing converts it.
- **P.** Extending the bound to binary32 inputs, or stating a different bound for them, is a numerical-profile
  decision.
  - It fixes a result that the specification leaves open.
  - Whether the v1 table SFU meets any such bound is a question for the RTL owner.
  - It is **not** proposed here as an extension. NC-1 only makes the absence explicit.

Consequences for M2-B-0. Each SFU input in the chain is a binary32 value with no bound:

| Input | Expression | Bounded by the ISA? |
|---|---|---|
| fused `VEXP2.SUM` input | `fl32(S·c) − m` | no |
| `VEXP2` input for α | `fl32(m_old − m_new)` | no |
| `VRCP` input | `l` | no |

The only inputs that are BF16 values are special points such as exactly 0. The meaning "the target's SFU result,
within §9" for `sfu = target` therefore needs this rewording:

> within §9 where §9 applies (BF16 inputs); otherwise the target's result, with no ISA bound.

### N-3. Fused `VEXP2` subtraction and `VEXP2.SUM` reduction

| Fact | Label | Basis / note |
|---|---|---|
| `VEXP2 t, vec` computes `exp2(t − vec[r])` per row r; `VEXP2.SUM` also writes a per-row sum to `dst` | **E** | §5.3; §12 (separate opcode, `vec` optional) |
| Domains: `t` ∈ ACC/VEC, `vec` ∈ VEC | **E** | §5.3 |
| Domain of `dst` | **U (OD-3)** | §5.3 names no domain. M2-B-0 needs `dst` ∈ VEC (2-D) for `l` |
| Whether `t − vec[r]` is rounded to binary32 before exp2 (equal to `VSUB` then `VEXP2`) or evaluated otherwise | **U** | §5.3 gives only the mathematical expression |
| What the −127 rule and the BF16-input bound apply to in the fused form: `t`, or the difference | **U** | §9 says "inputs". If "input" is the difference, the bound covers the case t = vec[r], where the difference is +0 under any IEEE rounding, so P = exp2(0) is within 2 ulp of 1. If not, even that is unbounded |
| What is summed: the binary32 values written into `t`, or internal values | **U** | §5.3 "fuses `VROWSUM`". The ISA does not state that the fused form equals the instruction sequence |
| Columns summed (valid columns only) | **U** | `VROWMAX` says "over valid cols"; `VROWSUM` says only "Per-row sum" |
| Summation order and per-addition rounding | **U / P** | §9 gives no rule for VEC reductions. E1 fixes the *reference* order (lanes, then a tree) as "a clarification (no semantic change)". Whether an implementation must follow it, or only be deterministic, is not stated. Compiler D-3 already classes the order as "the target's (E1 lanes)", which is consistent with this |
| Target: TCTA sim subtracts in binary32, then exp2 in binary64, rounds, flushes ≤ −127 to +0, and sums the written binary32 values over the valid columns in the E1 order | **T** | `machine.py` `_op_VEXP2`, `_op_VEXP2_SUM`, `_row_sum` |

**What this means for the compiler.** D-3 says "l sums the unrounded f32 P". That is the TCTA-sim behaviour and one
reading of "fuses `VROWSUM`"; it is not an ISA statement.

The guarantee that `l > 0`, which keeps `VRCP` away from 0, holds only under the reading "the bound applies to the
difference". It needs all three of:

1. the row's maximum element meets itself (`t = m`), giving a difference of +0;
2. `VEXP2(+0)` within 2 ulp of 1;
3. the remaining terms ≥ 0.

### N-4. `VROWMAX` and `VMAX` special values

| Fact | Label | Basis / note |
|---|---|---|
| For non-NaN binary32 operands the result is the maximum, an exact selection with no rounding, ±∞ ordered as usual | **E** (reading) | "max", over IEEE binary32 values (§5.3, §2.3) |
| `VROWMAX`: +0 is greater than −0 | **E** | E6 |
| `VMAX`: tie between +0 and −0 | **U** | E6 names `VROWMAX` only |
| NaN behaviour of both (propagate, or prefer the number) | **U** | Silent. The parenthesised "`np.maximum`" in E6 qualifies the tie rule. It is not read here as making NumPy's NaN propagation normative, since that would infer semantics from a reference implementation |
| `VROWMAX` over an empty valid region (0 columns) | **U** | Silent. Not reachable with full tiles |
| `VMAX` with an immediate | **E** | §5.3 "or immediate"; §12 `vec` or `imm`; E1 "Immediates are IEEE binary32" |
| Target: TCTA sim uses `np.maximum` / `max(axis=1)`, which propagates NaN | **T** | `machine.py` |

This agrees with the compiler's analysis (§3.1, which treats NaN as "unknown"). The equivalence domain of D-1
("no NaN scores, every row maximum > −1e30") depends only on facts labelled E above.

### N-5. `VCVT` rounding and `P-ready` effects

| Fact | Label | Basis / note |
|---|---|---|
| In place (`inplace`): the BF16 rounding of each FP32 element goes into the low 16 bits of the same storage, the tile is marked `P-ready`, and the FP32 values are destroyed | **E** | §6.3, GR-4 |
| `MMA`/`MMA.T` with `a` ∈ ACC requires `P-ready` (otherwise `ACC_NOT_CONVERTED`, simulator only) and reads the BF16 payload | **E** | §6.3, §5.4, §10 |
| Rounding mode of the BF16 rounding (RNE or other); NaN handling; overflow to ∞ or saturation; subnormals | **U** | §6.3 says "the BF16 rounding". RNE is stated for dequantization (§4, §9) and `f4.r16` egress only. It is not carried over to `VCVT` by analogy |
| When `P-ready` is cleared | **U (TS-1)** | §6.3 states only when it is set |
| `P-ready` after a non-in-place `VCVT` into an ACC tile with `to_bf16` | **U (TS-1)** | §6.3 covers the in-place form only |
| Valid region after `VCVT` | **U (TS-2)** | Except the `row0` case (§5.3) |
| Target: TCTA sim rounds BF16 RNE with NaN kept. TCTA sim and `aix-rtl` set `P-ready` only for in-place `VCVT` and clear it on **every** write. The `aix-rtl` rounding logic was not inspected | **T** | `dtypes.py` `to_bf16`; `machine.py` `_note_write`; `aix-rtl` `vec_unit.sv`, `mma_unit.sv`, `dma_load.sv` metadata writes |

Compiler X-3 requires "`VCVT … inplace` to be the last write of S before the PV MMA, with no intervening write".
That requirement is legal under every candidate answer to TS-1, because no candidate clears `P-ready` without an
intervening write. **Confirmed.**

Compiler X-4 is correctly classed: the claims are made within a mode, and the rounding mode itself is
U/P (NC-8).

### N-6. `VSCALE_ACC` rounding, and VEC elementwise arithmetic in general

| Fact | Label | Basis / note |
|---|---|---|
| `acc[r, :] *= vec[r]`, in place on ACC (`wide` = 4 slots), with `vec` ∈ VEC | **E** | §5.3, §6.5 |
| Rounding of the product (binary32 RNE, or other); subnormal handling | **U / P** | No clause gives rounding for any VEC arithmetic. §2.3 defines the f32 type, not its arithmetic, and §9 has no VEC bullet |
| The same gap for `VSUB`, `VMUL`, `VADD` (imm or vec) | **U / P** | as above |
| Which element of a 2-D VEC tile `vec[r]` denotes (column 0, or every column) | **U (TS-2/TS-4)** | §2.2 "one value per ACC row" does not place it |
| Target: TCTA sim uses NumPy binary32 RNE; `aix-rtl` implements binary32 add/mul (`fp/`) and reports the FA VEC chain without SFU ops as "bit-exact" against the simulator | **T** | `machine.py`; `aix-rtl` `README.md` |

The compiler's §3.1 cites "§5.3: `VMAX` is binary32 max; `VSCALE_ACC` is fl32(O·α)". §5.3 contains neither
statement.

- The `VMAX` statement is a defensible reading (N-4).
- The `VSCALE_ACC` statement is an **assumption**. The D-1 equivalence rows that use fl32 (initial normalization,
  accumulator initialization) and the D-3 rows for `l` and `O` should be marked "assumes NC-7" until NC-7 is
  ruled.

### N-7. Full-tile operand validity and `MMA.T` domains

| Fact | Label | Basis / note |
|---|---|---|
| `MMA.T` domains: acc ∈ ACC/STATE; a ∈ INP or ACC (ACC needs `P-ready`); b ∈ WGT, read transposed | **E** | §5.4 "as above", §6.3; S1-c record |
| `MMA.T` has no `wide` and no `row0` | **E** | §12 field list |
| Inputs are BF16, products are exact, accumulation is FP32 with a deterministic implementation-defined order and format | **E** | §5.4, §9, E1, E5 (Architecture A) |
| K ≥ 1, and K ≤ 128 under `fixed48` | **E** | E6 |
| Index meaning `acc[i,j] (+)= Σ_k a[i,k]·b[j,k]`: contraction over b's columns, output columns = b's rows | **E** for square tiles | "read transposed" is unambiguous for a square tile |
| When T_K ≠ T_N: which valid dimension of b is K and which is N, and the shape limits | **U** | §5.4 is silent (compiler X-13). The configuration used (§11: T_K = T_N = 128) makes the question moot |
| The same for A from ACC: an ACC tile is `[T_M, T_N]` but MMA's A is `[T_M, T_K]` | **U** | Moot when T_K = T_N |
| Valid region of the MMA result | **U (TS-3)** | §5.4 states it only for `row0` |
| Valid region left by VEC/SFU ops and `VCVT` | **U (TS-2)** | §2.1 |
| Operand valid regions must match for MMA | **E** (MMA after a load) | §6.2, §8.4 `VALID_MISMATCH`. The check names "the producing load" and does not cover a VEC-produced ACC A operand |

**Full tiles.** For M2-B-0 every operand is full: Q `[64,128]`, K/V `[128,128]`, S and P `[64,128]`, O `[64,128]`,
and per-row vectors of 64 rows.

- TS-2 and TS-3 cannot change any value the chain reads, **provided** every instruction without valid-region
  fields leaves a full tile full. That is the narrow NC-10.
- What remains is the location of `vec[r]` (N-6) and OD-3.
- The compiler should read T_K, T_N and T_V from the descriptor (§11) and reject configurations where
  T_K ≠ T_N, rather than assume the v1 values.

## 4. The M2-B-0 chain, step by step

Stage B-0a is the peeled block. The B-0b additions follow it.

| Step | Instruction | Established | Open |
|---|---|---|---|
| S = QKᵀ | `MMA.T S, q, k0` | domains; Architecture A numerics; square semantics | TS-3 (NC-10) |
| S′ = S·c | `VMUL S, imm` | domain; immediate binary32 | rounding (NC-7); TS-2 |
| m = rowmax S′ | `VROWMAX m, S` | max for non-NaN; +0 > −0 | NaN (NC-6); dst kind and extent (TS-4, TS-2) |
| P, l | `VEXP2.SUM S, l, vec=m` | domains of `t`, `vec`; exact 0 for ≤ −127 | **OD-3**; subtraction (NC-4); bound N/A for binary32 (NC-1); sum (NC-5); M-8; zero sign (NC-2) |
| P to BF16 | `VCVT S, S, inplace` | `P-ready` set; BF16 payload read by MMA | rounding mode (NC-8); TS-1 (no impact under X-3) |
| O = P·V | `MMA O, S, v0, accumulate=0` | `P-ready` requirement; Architecture A | TS-3 |
| r = 1/l | `VRCP l` | domain | bound N/A (NC-1); `l > 0` needs NC-4(a); specials (NC-3) |
| O·r | `VSCALE_ACC O, l` | domain | rounding (NC-7) |
| B-0b: m_new | `VMAX m_tile, m_old` | max for non-NaN | ±0 tie and NaN (NC-6) |
| B-0b: α | `VSUB`, `VEXP2` | exact 0 when ≤ −127 | rounding (NC-7); bound N/A; zero sign (NC-2) |
| B-0b: l, O | `VMUL`, `VADD`, `VSCALE_ACC` | domains | rounding (NC-7) |

**Sign-of-zero note for D-1.** The compiler's row "O = fl32(fl32(0·0) + block)" = "+0 + b" assumes that the
VFILL zero and α are **+0**.

- If `VEXP2` may return −0 (NC-2 open), then 0·α may be −0.
- The VFILL-form O for b = −0 would then be −0, matching the peeled result, while b = +0 stays +0.
- The set of elements that differ therefore depends on NC-2 and on the sign of the `VFILL` immediate (AT-7).
- The compiler's claim "equal except the sign of zero" survives under every reading. Its "+0" detail does not.

## 5. Clarification proposals

None of these is applied. Each is narrow. **None extends an existing accuracy bound.** Items marked P stay with
the architecture owner, and each needs RTL feasibility confirmation before it can become an erratum.

| # | Proposal | Kind | Owner |
|---|---|---|---|
| NC-1 | §9: state that the SFU bound applies to inputs that are BF16 values, and that for other binary32 inputs v0.1 states no accuracy (target-defined). Fix one reading of "2 ulp BF16 after convert". The recommended reading is the weaker, §5.3 one: the result converted to BF16 (RNE) is within 2 BF16 ulp of the BF16 rounding of the exact result. Being weaker, it makes no existing implementation non-conformant | U, clarification only | ISA |
| NC-2 | Resolve **M-8**: the bound applies to `VEXP2` inputs > −127; inputs ≤ −127 return a zero. Also decide the sign of that zero: **+0** (both target implementations), or either sign | K, then U; the sign choice is newly established | ISA, RTL feasibility |
| NC-3 | Special-value table for `VEXP2`/`VRCP`: NaN, ±∞, overflow, ±0 and subnormal inputs, subnormal results. Either specify it (candidate: the list in the `sfu.sv` header, confirmed by the RTL owner) or mark each entry unspecified | U, newly established if specified | ISA, RTL |
| NC-4 | Fused subtraction. (a) `VEXP2 t, vec` equals `VSUB t, vec` then `VEXP2 t`: the difference is rounded to binary32, and §9 applies to it. (b) Declare it target-defined. (a) is recommended if the RTL owner confirms it, since it makes the bound reachable and `l > 0` provable | U | ISA, RTL |
| NC-5 | `VEXP2.SUM` and `VROWSUM`: the sum is over the binary32 values written into `t`, over its valid columns, each addition binary32, in an implementation-defined deterministic order, with E1 naming the reference order. Whether the E1 order is normative for implementations is a P item and is left open | U; order P | ISA, architecture |
| NC-6 | `VMAX`/`VROWMAX` NaN behaviour, and the `VMAX` ±0 tie. Candidates: IEEE 754-2019 `maximum` (propagates NaN, −0 < +0, consistent with E6's tie rule) or `maximumNumber`. Until ruled, NaN stays unspecified | U, newly established | ISA, RTL |
| NC-7 | A general rule for VEC elementwise arithmetic (`VSUB`, `VMUL`, `VADD`, `VSCALE_ACC`, the fused subtraction): candidate "binary32, round to nearest even, subnormals kept, no contraction". The architecture owner must confirm it is consistent with Architecture A, which defines MMA only (compiler X-7) | **P** | architecture, then ISA; RTL feasibility |
| NC-8 | `VCVT` BF16 rounding mode (candidate RNE), with NaN and overflow behaviour | **P** | architecture, ISA, RTL |
| NC-9 | `MMA.T` (and A-from-ACC) shapes for T_K ≠ T_N: give the index formula, which valid dimension is K and which is N, and a `BAD_SHAPE` rule. Not needed for M2-B-0 | U | ISA |
| NC-10 | Full-tile closure, a narrow subset of TS-2/TS-3: an instruction without valid-region fields whose operands are full leaves its written tile full. The per-row vector written by `VROWMAX`/`VROWSUM`/`VEXP2.SUM` occupies the rows `vec[r]` reads. Together with an OD-3 ruling, this is all the valid-region semantics M2-B-0 needs | U | ISA, as part of S1-D9 |

**Recording.** M-8 is recorded here and in `README.md`. Its entry in the contradiction register on main (`docs/review/E9-decision-record.md`, M-1..M-7, S1-D10) is left for the reviewed merge, since main is not changed without approval. The
S1-c metadata is unchanged: the open items N-1..N-7 are numerical, and S1-c excludes numerics by design. If NC-x
become errata, the affected records follow by the normal S1-c route.

## 6. Requests

**Compiler owner (`aix-compiler`):**

1. Reword the `sfu = target` meaning as in N-2. §9 gives no bound for any SFU input in the M2-B-0 chain.
2. Mark the D-1 and D-3 rows that rely on fl32 VEC arithmetic, `VCVT` RNE, the fused subtraction rounding and the
   fused-sum operand as assumptions on NC-7, NC-8, NC-4 and NC-5, not as §5.3 facts.
3. Update the sign-of-zero detail of D-1 as in §4. The headline claim is unaffected.
4. Note that `VEXP2.SUM dst` has no specified domain (OD-3). M2-B-0 depends on a ruling, or on NC-10 with OD-3.
5. Check T_K = T_N (and T_V ≥ 1 for the vector slots) against the descriptor rather than assuming them.
6. X-3 (VCVT as the last write) is confirmed safe under every TS-1 reading. X-13 is confirmed, with the addition
   that `MMA.T` has no `wide`/`row0`.

**Architecture owner (`aix-arch`).** Rule on the P items: NC-7, NC-8, the order part of NC-5, and any future
binary32-input SFU bound (N-2). This is input to compiler X-7/D-3. Nothing here changes Architecture A or
NPD-1..6.

**RTL owner (`aix-rtl`).** For the v1 SFU and VEC unit, confirm:

- NC-2: sign of the zero;
- NC-3: the special-value list in `sfu.sv`;
- NC-4: whether the fused subtraction is rounded to binary32 first;
- NC-6: NaN behaviour of max;
- NC-7 / NC-8: binary32 RNE and BF16 RNE.

The answers are evidence for feasibility, not a source of semantics.

**ISA owner (this repository).** Rule on:

- M-8, with NC-1 and NC-2 (no numerics policy needed);
- OD-3 and NC-10, folded into S1-D9;
- NC-3, NC-4, NC-6, NC-9.

AT-7 (`VFILL`) continues unchanged.
