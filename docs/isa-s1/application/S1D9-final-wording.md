# Final wording: the S1-D9 tile-state package (formerly "proposed E11")

**Status. Final wording, accepted by the ISA owner; not yet applied.** It takes the next free erratum number at
application (E14 if it is applied next). The number E11 was assigned to the K-3 clarification in actual application
order (`application-record.md`), so this package is labelled **E-S1D9** until it is applied.

- **Base.** v0.1.0-E13 (branch `isa-s1/implementation`, `d82792a`), which contains E10 to E13 as applied, not merged.
- **Supersedes** `../fa-clarification/proposed-E11-s1d9.md` (revision 2 with amendment A-K1) where they differ; that
  file is kept as the record.
- **Accepted:** `P-ready` Option A with A-K1 (the K-3 preservation exception); full-tile closure (NC-10); column-0
  per-row vectors (OD-3 layout); the equal-shape `MMA.T` index meaning (NC-9).
- **Left open, as before:** partial tiles; masks; `wide` (except where a wide write's slots are named); `row0`/`col0`
  addressing (G-4); `LOAD.IDX` effects; row-tile roles (TS-4 beyond §6.6); T_K ≠ T_N.

## 0. Changes from revision 2 with A-K1

| # | Change | Reason |
|---|---|---|
| F-1 | Every "E-K3" becomes "E11" (the applied K-3 erratum) | numbering in application order |
| F-2 | Rule 2's `VFILL` item reads "`VFILL` into ACC (E12 states this itself)" instead of "if AT-7 is accepted" | E12 is applied and clears `P-ready` on its own |
| F-3 | §6.6: `VEXP2.SUM` keeps its `dst` **domain and layout**; its values are explicitly left as E10 leaves them (deferred) | coordination with the deferral of E10-R1 (owner direction) |
| F-4 | The §8 row and the metadata note name E11, E12, E13 | cross-reference consistency |

**F-3, the coordination decision.** The `dst` of `VEXP2.SUM` is tile-state (where the per-row result lives, its
valid region, that it is distinct from `t` and `vec`), not numerics. Keeping it in §6.6 closes OD-3 for all three row
operations without stating what `VEXP2.SUM` sums or how it rounds the fused subtraction, which E10 defers. The
alternative, removing `VEXP2.SUM` from §6.6 and leaving OD-3 open for it, is recorded but not recommended: it would
leave the destination of an encoded instruction undefined for no numerical reason.

## 1. Final text

### 1.1 Definitions (new §2.1 paragraph)

> *Full tile; per-row vector (erratum E-S1D9).*
> - A tile is **full** when its valid region is its whole tile shape (§2.2): `[T_M, T_K]` for INP, `[T_K, T_N]` for
>   WGT, `[T_M, T_N]` for ACC (one slot), `[T_M, T_V]` for a 2-D VEC tile, and `[T_S, T_S]` for STATE.
> - A **per-row vector of M rows** is a 2-D VEC tile whose valid region is `(M, 1)`. Element `(r, 0)` holds the value
>   for row r.
> - In §5.3, `vec[r]` denotes element `(r, 0)` of a per-row vector.

### 1.2 Per-row results (new §6.6)

> **6.6 Per-row results (erratum E-S1D9).**
> - The `dst` of `VROWMAX`, `VROWSUM` and `VEXP2.SUM` is a 2-D VEC tile.
> - The instruction writes the result for row r into element `(r, 0)`, for each row r of the valid region of `src`
>   (or `t`). When `src` (`t`) is full, `dst` becomes a per-row vector of `T_M` rows.
> - The `dst` of `VEXP2.SUM` is neither `t` nor `vec`. This paragraph states where `VEXP2.SUM` writes, not what it
>   writes: the values and the rounding of the fused forms are as §5.3 and §9 state (E10 defers them).
> - The `vec` operand of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC` and `VEXP2` is a per-row vector with at least as
>   many rows as the valid region of the in-place operand.
> - Row tiles in these roles, and other source valid regions, are not specified in v0.1 (TS-2, TS-4).

### 1.3 `P-ready` transitions (addition to §6.3)

> *P-ready transitions (erratum E-S1D9).* `P-ready` is an attribute of an ACC tile (one slot). In these rules, an
> instruction **names a tile as a destination** when §5 gives it that tile as an operand it writes: a `dst`, an
> `acc`, or an in-place operand (`src` of the in-place VEC operations, `t`). For a `wide` operand, each of its four
> slots is named. The data effect and the attribute effect are separate (§2.1), and both are separate from the
> access classification for ordering (§8.2, E13).
>
> 1. **Successful in-place conversion.** `VCVT t, t, bf16.inplace` sets `P-ready` on `t` (§6.3). The attribute takes
>    effect at the instruction's completion (§8.6.1), and not earlier. An instruction that reads `t` as an A operand
>    observes it only if the `VCVT` happens-before it (§8.6.3), which §8.2 obligation 1 already requires. Converting
>    an already `P-ready` tile sets `P-ready` again; its BF16 payload is then not specified, because the FP32 values
>    were destroyed (§6.3).
> 2. **Other successful destination writes.** Every other instruction that names an ACC tile as a destination clears
>    its `P-ready` at the instruction's completion. This applies to any queue and any extent, and whether the
>    instruction writes all, some or none of the tile's elements. Among others it covers: `MMA`, `MMA.T` and
>    `MMA.MASKED` into that tile, accumulating or not; the in-place VEC and SFU operations; `VSCALE_ACC`, `VGATE`,
>    `VMASK`, `VCOPY` and non-in-place `VCVT` into that tile; `LOAD.IDX` into ACC; `VFILL` into ACC (E12 states this
>    itself).
>
>    **Exception (A-K1).** An instruction to which the paragraph "`MMA` with no output columns" (§5.4, E11) applies
>    does not change `P-ready`. That it names `acc` as a destination, and is a writer of `acc` for §8.2 and §8.4,
>    does not clear the attribute.
> 3. **Read-only operations.** An instruction that names the tile only as a source does not change `P-ready`.
>    Examples: an A operand of `MMA`; `src` of `VROWMAX`/`VROWSUM`/`VCOPY`/`VTOPK`/`VCVT` (`dst ≠ src`); `src` of
>    `STORE.2D` and `VGATE`; an ACC mask of `MMA.MASKED`. A `P-ready` tile may be used as an A operand any number of
>    times. A reader of the FP32 values of a `P-ready` tile observes values that are not specified (§6.3:
>    "destroyed").
> 4. **Refused operations.** An instruction that does not complete because it faults (§10: a decode fault, a
>    hardware fault, or, in the reference simulator, a simulator-only fault) sets and clears nothing by these rules.
>    After the fault, the `P-ready` attribute of every tile is not specified, as the contents are not (§8.6.5).
> 5. **Faulted or partially completed writes.** An instruction that faults after writing some elements of an ACC
>    tile has not completed (§8.6.1). Rule 4 applies. Neither the elements it may have written nor the tile's
>    `P-ready` is specified, and nothing is rolled back.
> 6. **Metadata-only writes.** An instruction that names an ACC tile as a destination and writes no element of it,
>    but writes its valid region, is a destination write under rule 2 and **clears** `P-ready`. Example: `LOAD.IDX`
>    into ACC with `nrows = 0` or `cols_valid = 0`, where that form is legal. An `MMA` with N = 0 is not a case of
>    this rule: it writes neither elements nor the valid region, and the rule 2 exception applies to it.
> 7. **Interpretation of converted data.** `P-ready` certifies that the low 16 bits of each element of the valid
>    region hold the BF16 rounding written by the most recent in-place `VCVT` of that tile. No v0.1 instruction
>    changes that interpretation without naming the tile as a destination. Every change of the tile's contents or
>    valid region is a destination write and clears `P-ready` (rule 2). No other event sets `P-ready`: no target
>    behaviour, no default and no attribute inherited from an earlier program. Whether `P-ready` persists across
>    programs is not specified (§8.6.6 scope), except as a reset erratum may state.
>
> **What a conformant program can rely on.** A tile is `P-ready` for an A operand read exactly when an in-place
> `VCVT` of it has completed, that `VCVT` happens-before the read, and no destination write of the tile that clears
> `P-ready` (rules 2 and 6) intervenes in happens-before order. An `MMA` with N = 0 under E11 does not clear it.

### 1.4 Full-tile valid-region closure (addition to §2.1)

> *Valid regions for full tiles and per-row vectors (erratum E-S1D9).* These rules hold where the operands named are
> full or are per-row vectors. Other valid regions remain unspecified (TS-2).
> 1. `VSUB`, `VMUL`, `VADD`, `VMAX`, `VNEG`, `VEXP2` (fused forms included), `VRCP`, `VLOG2`, `VSIGMOID`, `VSCALE_ACC`
>    (`wide = 0`) and in-place `VCVT` leave the valid region of their in-place operand unchanged.
> 2. `VCOPY dst, src` sets the valid region of `dst` to that of `src`.
> 3. `VROWMAX`, `VROWSUM` and `VEXP2.SUM` follow §6.6.
> 4. `MMA` and `MMA.T` with `row0 = 0` and `wide = 0`, with `a` and `b` full (and `acc` full if `accumulate = 1`),
>    leave `acc` full (`[T_M, T_N]`). For `MMA.T` this rule needs T_K = T_N (§5.4).

An `MMA` with N = 0 has no full `b` and is governed by E11, not by item 4.

### 1.5 `MMA.T` (addition to §5.4)

> *`MMA.T` (erratum E-S1D9).* When T_K = T_N, `MMA.T acc, a, b, accumulate` computes
> acc[i, j] (+)= Σ_{k < K} a[i, k] · b[j, k] for i < M and j < N, where `(M, K)` is the valid region of `a` and
> `(N, K)` the valid region of `b`, whose columns must equal K (§6.2). Numerics are as for `MMA` (§9, E1, E5, E6). When
> T_K ≠ T_N, the shapes `MMA.T` accepts are not specified in v0.1. `MMA.T` has no `wide` and no `row0` operand (§12).
> An A operand from ACC requires `P-ready` (§6.3).

## 2. Consistency with the applied errata

| Applied | Relation |
|---|---|
| E10 | `VMAX` and `VROWMAX` value rules are E10's; §6.6 adds only the destination. The fused-form values stay deferred (F-3) |
| E11 (K-3) | rule 2 exception A-K1; §1.4 item 4 does not cover N = 0 |
| E12 (`VFILL`) | rule 2 lists it; E12 states the clearing itself, so the two agree in either application order |
| E13 (tile-write ordering) | the ordering classification is distinct from rule 2's attribute effect; a metadata-only `LOAD.IDX` into ACC is both an ordering write (E13) and a `P-ready`-clearing write (rule 6) |

## 3. Semantic impact (unchanged from revision 2 except as noted)

| Change | Class | Who could become non-conformant |
|---|---|---|
| Per-row vector at column 0, region `(M, 1)` | newly established | an implementation placing per-row values elsewhere |
| OD-3: row-operation `dst` ∈ 2-D VEC, `VEXP2.SUM dst` distinct from `t`, `vec` (destination only) | newly established domain | streams with another `dst` (no specified meaning before) |
| `P-ready` set at completion of in-place `VCVT` | clarification | none |
| `P-ready` cleared by every other destination write, metadata-only included, except an N = 0 `MMA` under E11 | newly established | a stream using a tile as A after an intervening clearing write; an implementation or checker keeping `P-ready` across one |
| Reads keep `P-ready`; after a fault it is unspecified | clarification | none |
| Full-tile and per-row valid regions | newly established, narrow | implementations changing the valid region in these cases |
| `MMA.T` index meaning (T_K = T_N) | clarification of "read transposed" | none |

**Metadata after application (not done now).** `p_ready` would become established (`clear` on ACC destinations,
`set` on in-place `VCVT`, unchanged on sources); the E11 exception depends on runtime N and is not an
instruction-field predicate (SC-10). Through the S1-c route only.

## 4. Proposed §16 row

> | E-S1D9 (number at application) | (date) | clarification establishing minimum tile-state semantics (§2.1, §5.4, §6.3; new §6.6). No instruction, opcode, field, edge or encoding change | Defines full tiles and per-row vectors (column 0, region `(M, 1)`). The destination of `VROWMAX`/`VROWSUM`/`VEXP2.SUM` is a 2-D VEC tile (closes OD-3; the values `VEXP2.SUM` writes stay as E10 leaves them). `P-ready` is set by in-place `VCVT` at its completion and cleared at completion by every other instruction that names the ACC tile as a destination, whether it writes elements or only the valid region, except an `MMA` with N = 0 under E11, which leaves it unchanged. It is unchanged by reads, and not specified after a fault. Valid regions are stated for full tiles and per-row vectors under the elementwise VEC/SFU ops, `VCOPY`, in-place `VCVT` and non-`row0` MMA. The index meaning of `MMA.T` is stated when T_K = T_N. Partial tiles, masks, `wide`, `row0` addressing and T_K ≠ T_N remain open. |
