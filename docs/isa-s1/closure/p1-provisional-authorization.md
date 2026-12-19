# ISA provisional authorization for the bounded M2-B-0 P1 instruction stream (PA-1, PA-2, PA-3, PA-5)

> **Later:** confirmed against the frozen r1.1 contract and pinned, with PZ-1 resolved: `../application/pinned-authorization-record.md`.

**Status. Granted by the ISA owner in this release, as recorded here. Provisional; not ISA text.** It does not
change normative main (`6783f6a`), establishes no implementation's conformance, and extends to nothing beyond the
stream defined in §1.

- **Basis.** The proposal `../fa-clarification/p1-isa-dependency-dispositions.md` (`43ec4e0`) §3, which is kept as
  the record. PA-5 is added at the compiler's request (`aix-compiler` `d9b033d`, `docs/m2b-p1-entry-addendum.md` §7)
  and the owner's direction.
- **Inputs read** (`git show`, not modified): `aix-compiler` `d9b033d` (addendum), `0fcf7c5` (assessment);
  `aix-arch` `85967a86` (`docs/149`), `3aa8d1ba` (`docs/148`), `cbb0f476` (`docs/147`).
- **Declined in this release:** PA-4 (fused `VEXP2 t, vec` / `VEXP2.SUM`). **Not authorized:** non-zero `row0` or
  `col0` addressing (G-4).

## 1. The bounded stream (scope of every statement below)

| Field | Bound |
|---|---|
| Workload | M2-B-0 online-softmax attention, contract `online_softmax_v1` r1.1 (`docs/146` §9 with the `docs/147` §10 delta, accepted per `docs/148`) |
| Function | one function, one head, one 64-row Q tile, d = 128, f32 output |
| Blocks | K and V blocks of 128 rows; n ∈ {1, 2, 4, 8}, static (compiler domain decision OD-C1, `docs/149` CPD-1) |
| Tiles | full tiles only; no mask; no partial tile |
| Source form | the explicitly peeled source of `aix-compiler` `0fcf7c5` §3.2 as amended by `d9b033d` §1–§5: block 0 peeled, blocks 1 … n−1 in an `scf.for` with static bounds; explicit `aix.sfu.exp2`, `aix.sfu.rcp`, `aix.row_sum`; `arith.truncf {roundingmode = to_nearest_even}`; `linalg.reduce {maximumf}` with a −inf init for the row maximum; `arith.maximumf` for the running maximum; no sentinel- or `VFILL`-initialized recurrence |
| Instruction selection | **unfused**: `VSUB`, then `VEXP2`, then `VROWSUM` (OD-C8). No `VEXP2 t, vec`, no `VEXP2.SUM` |
| Descriptor | T_M = 64, T_K = T_N = 128; a 2-D VEC tile holds per-row vectors of 64 rows |
| Fields | `row0 = 0`, `col0 = 0` and `wide = 0` on every instruction that has them; `accumulate` as in the table of §2 |
| Instructions | `LOAD.2D`, `MMA.T`, `MMA` (A from ACC), `VMUL` (immediate and `vec`), `VROWMAX`, `VCOPY`, `VMAX`, `VSUB`, `VEXP2`, `VROWSUM`, `VADD`, `VSCALE_ACC`, `VCVT` in place, `VRCP`, `STORE.2D`, and `PUSH`/`POP`. No `VFILL`, no `MMA` with N = 0, no `LOAD.IDX` |

A stream outside any row of this table is not covered. The authorization is no precedent for any other workload,
tool or target.

## 2. Authorized statements

| # | Statement | Exact scope within §1 | Lapses when |
|---|---|---|---|
| **PA-1** | **Per-row vectors, column 0.** The `dst` of `VROWMAX` and of `VROWSUM` is a 2-D VEC tile; the value for row r, r < 64, is written at element `(r, 0)`, and the resulting valid region is `(64, 1)`. The `vec` operand of `VSUB`, `VMUL`, `VADD`, `VMAX` and `VSCALE_ACC` is such a per-row vector, read at `(r, 0)`. When the in-place operand of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VEXP2` or `VRCP` is itself a per-row vector, the operation applies to element `(r, 0)` of each row r < 64 | `VROWMAX m_t, s` and `VROWSUM r, s` with `s` a full `[64, 128]` ACC tile; the per-row vectors m, m_t, α, r, l, q | E11 §1 and §6.6 (or a replacement) is applied or rejected |
| **PA-2** | **Full-tile valid-region closure.** With every operand full (`[64, 128]` ACC, `[128, 128]` WGT, `[64, 128]` INP) or a per-row vector of 64 rows: (a) `VMUL` (immediate or `vec`), `VSUB`, `VADD`, `VMAX`, `VEXP2`, `VRCP`, `VSCALE_ACC` (`wide = 0`) and in-place `VCVT` leave the valid region of their in-place operand unchanged; (b) `VCOPY dst, src` sets the valid region of `dst` to that of `src`; (c) **PV `MMA` extension:** `MMA.T acc, a, b` (`accumulate = 0`, `a` in INP) and `MMA acc, a, b` (`a` in ACC and `P-ready`, `b` in WGT; `accumulate = 0`, or `accumulate = 1` with `acc` full) leave `acc` full, `[64, 128]` | (a), (b): LM-2, LM-4 to LM-9, LM-12, LM-13. (c): LM-1 (QKᵀ), LM-10 (block-0 PV, non-accumulating), LM-11 (PV blocks 1 … n−1, accumulating) | E11 §4 items 1, 2, 4 applied or rejected |
| **PA-3** | **Equal-shape `MMA.T` index meaning.** With T_K = T_N = 128, `MMA.T acc, a, b, accumulate = 0`, `a` and `b` full, computes acc[i, j] = Σ_{k < 128} a[i, k] · b[j, k] for i < 64 and j < 128, with the numerics of `MMA` (§9, E1, E5, E6) | LM-1 only. T_K ≠ T_N: nothing | E11 §5 applied or rejected |
| **PA-5** | **Maximum semantics.** `VMAX`: for non-NaN operands, the larger operand, with −∞ below and +∞ above every finite value; {+0, −0} gives +0; two −0 give −0. A NaN operand gives a NaN. `VROWMAX`: a NaN element gives a NaN (its non-NaN behaviour and +0 > −0 tie are E9/E6). The sign, payload and quietness of a NaN result are not specified | `VMAX m_new, vec = m` on per-row vectors (LM-4, j ≥ 1); `VROWMAX m_t, s` (LM-3) | E10 is applied (its §3 rows then govern) or rejected |

**Each statement is a strict subset of proposed text:** PA-1 of E11 §1, §6.6 (without `VEXP2.SUM`); PA-2 of E11
§4 items 1, 2, 4; PA-3 of E11 §5; PA-5 of E10 §3 (final wording, `E10-final-wording.md`). If the applied text
differs from a statement, the compiler re-pins to the applied text and re-checks.

**What the grant does not do.** It changes no specification, encoding, metadata, schema, generated file, simulator
or numerical default. It makes no implementation conformant and no target result a reference. It does not release
P1 implementation: the architecture's P1B-1, the profile gate P1B-3 and the compiler's own gates remain.

## 3. Confirmations requested by the owner direction

| # | Item | Confirmation | Basis |
|---|---|---|---|
| PCF-1 | Column-0 per-row vector layout | **confirmed** for the stream: `(r, 0)`, region `(64, 1)` | PA-1 |
| PCF-2 | `VROWMAX` and `VROWSUM` destinations | **confirmed**: a 2-D VEC per-row vector of 64 rows. (`VEXP2.SUM` is not used and not covered) | PA-1 (with the compiler's correction RCN-5) |
| PCF-3 | Full-tile valid-region closure | **confirmed** for the listed operations | PA-2 (a), (b) |
| PCF-4 | Equal-shape `MMA.T` index meaning | **confirmed** for T_K = T_N = 128, non-accumulating, full operands | PA-3 |
| PCF-5 | Full-tile A-from-ACC PV `MMA` effects | **confirmed**: reads the BF16 payload of a `P-ready` full `s` (§6.3, E9), computes `o (+)= s × v` (§5.4, E1), leaves `o` full | E9 §5.4, §6.3; PA-2 (c) |
| PCF-6 | Last-write `VCVT` rule | **confirmed, needing no authorization**: an in-place `VCVT` that is the last write of S before its PV `MMA`, ordered to it by the VEC→MMA token, gives a `P-ready` A operand. It relies only on E9 §6.3 (setting) and E8 §8.6.1 (attribute observable at completion). It is conformant under E11 Option A with A-K1 and under Option B. It never relies on clearing | E9; no PA |

## 4. What remains declined, unauthorized or ungated

| Item | Disposition |
|---|---|
| **PA-4**, fused `VEXP2 t, vec` and `VEXP2.SUM` | **declined in this release.** The fused selection waits for E10 application (and E11 for `dst`) |
| **Non-zero `row0`/`col0`** of `LOAD.2D`/`STORE.2D` (G-4) | **not authorized**. The compiler's LM-0b (`row0 = 128j`) is not covered |
| **Per-K/V-block descriptors** (handoff) | the established alternative: address K_j and V_j each by its own `region` descriptor with `row0 = col0 = 0`. `region` addressing is specified (§5.1). n ≤ 8 needs at most 16 block descriptors, plus Q and O. Which spelling the compiler uses is its decision |
| Profile values (VEC and `VCVT` rounding, SFU functions, the row-sum tree) | profile-level (P1B-3, PLG-A1); no ISA authorization exists or is needed |
| `VFILL` | not in the stream. VFILL acceptance is independent of peeled-source lowering (`vfill-final-wording.md`) |
| K-3 | not in the stream (N = 128) |

**Open point for the ISA owner (PZ-1).** E9 §5.1 leaves the addressing meaning of `row0`/`col0` unspecified (G-4)
without distinguishing zero. The descriptor alternative relies on zero fields adding no offset, the reading under
which every existing golden and the M1 GEMM path already operate. This record does **not** grant that reading; the
owner may confirm it for this stream as part of this authorization (smallest form: "with `row0 = col0 = 0`,
`LOAD.2D` and `STORE.2D` access exactly the region the descriptor names"), or leave it as the inherited reading
(X-12).

## 5. A0 work needs none of this

**Confirmed.** Profile-independent compiler A0 work (`d9b033d` §6: GT-1, GT-2, GT-3a, GT-4, GT-6 to GT-13, GT-16a,
GT-17a, the A0 part of GT-18; stages S1, S2, S3a, S4a) emits no instruction and claims no instruction semantics, so
it requires none of PA-1 to PA-5. The authorizations gate only instruction emission and semantic-correspondence
claims (A1: GT-14, GT-15, GT-16b, GT-17b; `docs/149` PLG-A1).

**`owner-requests.md` §3 item 12 (compiler HO-2).** That gate refers to the compiler's own owner decisions
(`973888d` §7). The ISA owner does not gate A0 by it. For A1, the ISA input is exactly this authorization (or the
applied E10/E11 text).

## 6. Coordination notes (ISA-neutral; for the compiler and architecture owners)

- **Block-0 PV zero fill (OD-C2).** `docs/149` CPD-2 (b) accepts only a `linalg.fill` of **+0.0** and rejects
  −0.0; the compiler addendum `d9b033d` §5.1 recommends a **−0.0** fill. Both lower to `MMA … accumulate = 0`,
  which PA-2 (c) covers. Which source spelling is accepted is for the architecture and compiler owners; the ISA
  takes no position.
- **OD-C4.** With PA-5, `arith.maximumf` → `VMAX` and `linalg.reduce {maximumf}` → `VROWMAX` correspond exactly
  for the stream on every input (NaN payloads unspecified on both sides). The architecture's RDC-1 and route (c) are
  not needed.
- **Re-pin.** The compiler re-pins from `780c53f`/`499260d` to this record and, after application, to the applied
  E10 and E11.
