# Proposed erratum E11: the S1-D9 package (OD-3, full-tile closure NC-10, TS-1, minimum TS-2, MMA.T NC-9)

**Status.** This is a proposal for normative wording review. It is **not applied**, and nothing merges to main
without review.

- **Numbering.** "E11" is provisional. If E10 is accepted later or not at all, the numbers are reassigned.
- **Base.** v0.1.0-E9. E11 does not depend on E10.
- **Kind.** E11 is a *clarification establishing minimum tile-state semantics*: a destination domain, valid
  regions for full tiles and per-row vectors, `P-ready` transitions, and the `MMA.T` index meaning when T_K = T_N.
  **It is not editorial.**
- **Scope.** E11 establishes the minimum M2-B-0 needs. It leaves open, as today:
  - partial tiles;
  - masking;
  - `wide`;
  - `row0`/`col0` addressing (G-4);
  - `LOAD.IDX` effects;
  - row-tile roles (TS-4 beyond §6.6);
  - T_K ≠ T_N.

  E11 does not widen any workload domain.

## 1. Definitions (new §2.1 paragraph)

> *Full tile; per-row vector (E11).*
> - A tile is **full** when its valid region is its whole tile shape (§2.2): `[T_M, T_K]` for INP, `[T_K, T_N]`
>   for WGT, `[T_M, T_N]` for ACC (one slot), `[T_M, T_V]` for a 2-D VEC tile, `[T_S, T_S]` for STATE.
> - A **per-row vector of M rows** is a 2-D VEC tile whose valid region is `(M, 1)`. Element `(r, 0)` holds the
>   value for row r.
> - In §5.3, `vec[r]` denotes element `(r, 0)` of a per-row vector.

The location of the per-row value (column 0) and the `(M, 1)` region are new statements. §2.2 says only "one value
per ACC row". The `fa_nkv` goldens fill per-row vectors as `(64, 1)`, and both target models write `(M, 1)`. That
is evidence, not the basis.

## 2. OD-3: the destination of the row operations (new §6.6)

> **6.6 Per-row results (E11).**
> - The `dst` of `VROWMAX`, `VROWSUM` and `VEXP2.SUM` is a 2-D VEC tile.
> - The instruction writes the result for row r into element `(r, 0)` for each row r of the valid region of
>   `src` (or `t`). When `src` (`t`) is full, `dst` becomes a per-row vector of `T_M` rows.
> - The `dst` of `VEXP2.SUM` is neither `t` nor `vec`.
> - The `vec` operand of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC` and `VEXP2` is a per-row vector with at
>   least as many rows as the valid region of the in-place operand.
> - Row tiles in these roles, and other source valid regions, are not specified in v0.1 (TS-2, TS-4).

OD-3 is closed by the first bullet. The rest is the minimum TS-4 portion that M2-B-0 uses.

## 3. TS-1: `P-ready` (addition to §6.3)

> *P-ready transitions (E11).*
> - Only `VCVT` in place (`dst = src`, `inplace`) sets `P-ready`, on its ACC tile.
> - Every other write to any element of an ACC tile clears it: by any instruction of any queue, of any extent,
>   `VFILL` and non-in-place `VCVT` into that tile included.
> - Reading the tile, by `MMA` A-from-ACC or otherwise, does not change `P-ready`.
> - A `P-ready` tile may be used as an A operand more than once.

**Basis and alternatives.** §6.3 states only how `P-ready` is set. The candidate readings are:

| Option | Rule | Comment |
|---|---|---|
| **A, recommended** | the text above | deterministic for a checking simulator |
| B | after any other write, `P-ready` is *unspecified*. A conformant program does not use the tile as A until a new in-place `VCVT`, and the checking simulator treats it as not `P-ready` | admits the same conformant programs as A |

The compiler's rule ("`VCVT` in place is the last write of S before the PV MMA") is conformant under both.

Neither option is derived from the target models. That both clear `P-ready` on every write is recorded as
evidence (RF-8).

**Not decided here:** what an FP32 reader of a `P-ready` tile observes. §6.3 says the FP32 values "are destroyed".

## 4. TS-2, minimum portion: full-tile closure, NC-10 (addition to §2.1)

> *Valid regions for full tiles and per-row vectors (E11).* These rules hold where the operands named are full or
> are per-row vectors. Other valid regions remain unspecified (TS-2).
> 1. `VSUB`, `VMUL`, `VADD`, `VMAX`, `VNEG`, `VEXP2` (fused forms included), `VRCP`, `VLOG2`, `VSIGMOID`,
>    `VSCALE_ACC` (`wide = 0`) and in-place `VCVT` leave the valid region of their in-place operand unchanged.
> 2. `VCOPY dst, src` sets the valid region of `dst` to that of `src`.
> 3. `VROWMAX`, `VROWSUM`, `VEXP2.SUM`: as §6.6.
> 4. `MMA` and `MMA.T` with `row0 = 0` and `wide = 0`, with `a` and `b` full (and `acc` full if `accumulate = 1`),
>    leave `acc` full (`[T_M, T_N]`). For `MMA.T` this rule needs T_K = T_N (§5.4).

Item 4 is the minimum TS-3 portion. `row0 ≠ 0` keeps §5.4. `VNEG` keeps E9.

**What stays unresolved:**
- partial in-place operands;
- `VGATE`, `VMASK`, `VSEL`, `VTOPK`, `LOAD.IDX`;
- non-in-place `VCVT`;
- `wide`;
- `VFILL`, which goes through AT-7 (`../vfill-clarification-proposal.md` §6) and is not part of E11.

## 5. NC-9: `MMA.T` (addition to §5.4)

> *`MMA.T` (E11).*
> - When T_K = T_N, `MMA.T acc, a, b, accumulate` computes acc[i, j] (+)= Σ_{k < K} a[i, k] · b[j, k] for i < M
>   and j < N.
>   - `(M, K)` is the valid region of `a`.
>   - `(N, K)` is the valid region of `b`: its columns must equal K (§6.2).
>   - Numerics are as for `MMA` (§9, E1, E5, E6).
> - When T_K ≠ T_N, the shapes `MMA.T` accepts are not specified in v0.1.
> - `MMA.T` has no `wide` and no `row0` operand (§12).
> - An A operand from ACC requires `P-ready` (§6.3).

This adds no field and no instruction form, and it does not generalize to T_K ≠ T_N. For M2-B-0 every operand is
full.

## 6. What M2-B-0 gets, and what stays open

| M2-B-0 step | E11 fact used |
|---|---|
| S = `MMA.T` q, k (full) | §5: index meaning; §4 item 4: S full |
| `VMUL S, imm` | §4 item 1: S stays full |
| `VROWMAX m, S` | §2: m is a per-row vector of 64 rows |
| `VEXP2.SUM S, rowsum, vec = m` | §2 (OD-3): rowsum a per-row vector; `vec[r]` = (r, 0); §4: S stays full |
| `VCOPY`, `VMAX`, `VSUB`, `VEXP2`, `VMUL`, `VADD`, `VRCP` on per-row vectors | §4 items 1–2 |
| `VSCALE_ACC O, α` (`wide = 0`) | §4 item 1 |
| `VCVT S, S, inplace` | §3: `P-ready` set; §4 item 1: S stays full |
| `MMA O, S, v` | §3: `P-ready` required and still held; §4 item 4: O full |

**Left open:** partial tiles, masks, `wide`, `row0`, addressing (G-4), row-tile roles, T_K ≠ T_N, and `VFILL`
(AT-7).

## 7. Normative impact

| Change | Class | Who could become non-conformant |
|---|---|---|
| Per-row vector at column 0, region `(M, 1)` | newly established | an implementation that places per-row values elsewhere. No conformant program is invalidated: none could rely on a location before |
| OD-3: `VEXP2.SUM dst` ∈ VEC 2-D, distinct from `t` and `vec` | newly established domain | streams with another `dst`. These had no specified meaning before |
| `P-ready` transitions (Option A) | newly established | a stream that uses a tile as A after an intervening write. Such a stream had no specified meaning before |
| Full-tile and per-row valid regions | newly established, narrow | implementations that change the valid region in these cases |
| `MMA.T` index meaning (T_K = T_N) | clarification of "read transposed" | none |

Encoding, edges and defaults are unchanged.

**Metadata after acceptance (not done now).** In `isa_semantics.json`, TS-1 and parts of TS-2, TS-3 and TS-4 would
gain established cases, and OD-3 would close. This follows the S1-c route after S1-c acceptance.

## 8. Proposed §16 row

> | E11 | (date) | clarification establishing minimum tile-state semantics (§2.1, §5.4, §6.3; new §6.6). No instruction, opcode, field, edge or encoding change | Defines full tiles and per-row vectors (column 0, region `(M, 1)`). The destination of `VROWMAX`/`VROWSUM`/`VEXP2.SUM` is a 2-D VEC tile (closes OD-3). Only in-place `VCVT` sets `P-ready`, every other write clears it, and reads do not (TS-1). Valid regions are stated for full tiles and per-row vectors under the elementwise VEC/SFU ops, `VCOPY`, in-place `VCVT` and non-`row0` MMA (part of TS-2/TS-3). The index meaning of `MMA.T` is stated when T_K = T_N. Partial tiles, masks, `wide`, `row0` addressing and T_K ≠ T_N remain open. |
