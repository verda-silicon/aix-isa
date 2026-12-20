# Proposed erratum E11: the S1-D9 package (OD-3, full-tile closure NC-10, TS-1, minimum TS-2, MMA.T NC-9)

> **Renamed and finalized.** The number E11 was assigned to K-3 in application order. This package is now labelled
> E-S1D9; final wording: `../application/S1D9-final-wording.md`. This revision is kept as the record.

**Revision 2, with amendment A-K1 (K-3 `P-ready` exception; §0). This is a proposal for final wording review. It is not applied, and nothing merges to main without
review.** Revision 1 is the text at `12555b5`. The changes are listed in §0.

- **Numbering.** "E11" is provisional. If E10 is accepted later or not at all, the numbers are reassigned.
- **Base.** v0.1.0-E9. E11 does not depend on E10 or E12.
- **Direction approved at the review of `12555b5`:**
  - OD-3 and NC-10, narrowly;
  - the 2-D VEC per-row representation, in column 0 with valid region `(M, 1)`;
  - `P-ready` Option A in principle;
  - the restricted `MMA.T` meaning when T_K = T_N.
- **Kind.** E11 is a *clarification establishing minimum tile-state semantics*: a destination domain, valid
  regions for full tiles and per-row vectors, `P-ready` transitions, and the `MMA.T` index meaning when T_K = T_N.
  **It is not editorial.**
- **Scope.** E11 establishes the minimum M2-B-0 needs. It leaves these open, as today:
  - partial tiles;
  - masking;
  - `wide` (except where §3 names the slots of a wide write);
  - `row0`/`col0` addressing (G-4);
  - `LOAD.IDX` effects;
  - row-tile roles (TS-4 beyond §6.6);
  - T_K ≠ T_N.

  No encoding field is added. No workload domain is widened.

## 0. Changes from revision 1

| # | Change | Why |
|---|---|---|
| R-1 | §3 restated as seven exact rules: successful in-place `VCVT`; other successful destination writes; read-only operations; refused operations; faulted or partially completed writes; metadata-only writes; the interpretation of converted data | review requirement |
| R-2 | Clearing is defined by **destination reference**, not by "a write to any element" | revision 1 left metadata-only writes (an empty written extent) undecided. The reference rule matches E4 and §8.6.1 ("tile attribute it writes") |
| R-3 | `P-ready` takes effect at the **completion** of the converting instruction (§8.6.1), and never earlier | "do not establish `P-ready` before the applicable successful conversion boundary" |
| R-4 | Option A is written into the text. Option B is kept in the record | Option A was approved in principle |
| A-K1 | **Amendment after revision 2 (K-3 final decision, K-R2).** Rule 2 gains one exception: an instruction to which the K-3 paragraph (E-K3) applies leaves `P-ready` unchanged. Rule 6 loses its N = 0 `MMA` example. The "can rely on" condition, the §4 note, §7, §8 and the metadata note follow. Nothing else in E11 changes | owner decision K-R2: `P-ready` preserved for an N = 0 `MMA`; ordering write classification does not clear it. Consistency review: `../k3-mma-n0-clarification.md` §8 |

## 1. Definitions (new §2.1 paragraph). Unchanged from revision 1

> *Full tile; per-row vector (E11).*
> - A tile is **full** when its valid region is its whole tile shape (§2.2): `[T_M, T_K]` for INP, `[T_K, T_N]`
>   for WGT, `[T_M, T_N]` for ACC (one slot), `[T_M, T_V]` for a 2-D VEC tile, and `[T_S, T_S]` for STATE.
> - A **per-row vector of M rows** is a 2-D VEC tile whose valid region is `(M, 1)`. Element `(r, 0)` holds the
>   value for row r.
> - In §5.3, `vec[r]` denotes element `(r, 0)` of a per-row vector.

The location (column 0) and the `(M, 1)` region are new statements. §2.2 says only "one value per ACC row". The
`fa_nkv` goldens fill per-row vectors as `(64, 1)`, and both target models write `(M, 1)`. That is evidence, not
the basis.

## 2. OD-3: the destination of the row operations (new §6.6). Unchanged from revision 1

> **6.6 Per-row results (E11).**
> - The `dst` of `VROWMAX`, `VROWSUM` and `VEXP2.SUM` is a 2-D VEC tile.
> - The instruction writes the result for row r into element `(r, 0)`, for each row r of the valid region of `src`
>   (or `t`). When `src` (`t`) is full, `dst` becomes a per-row vector of `T_M` rows.
> - The `dst` of `VEXP2.SUM` is neither `t` nor `vec`.
> - The `vec` operand of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC` and `VEXP2` is a per-row vector with at
>   least as many rows as the valid region of the in-place operand.
> - Row tiles in these roles, and other source valid regions, are not specified in v0.1 (TS-2, TS-4).

## 3. TS-1: `P-ready` (addition to §6.3), revision 2

> *P-ready transitions (E11).* `P-ready` is an attribute of an ACC tile (one slot). In these rules, an instruction
> **names a tile as a destination** when §5 gives it that tile as an operand it writes: a `dst`, an `acc`, or an
> in-place operand (`src` of the in-place VEC operations, `t`). For a `wide` operand, each of its four slots is
> named. The data effect and the attribute effect are separate (§2.1).
>
> 1. **Successful in-place conversion.** `VCVT t, t, bf16.inplace` sets `P-ready` on `t` (§6.3). The attribute
>    takes effect at the instruction's completion (§8.6.1), and not earlier. An instruction that reads `t` as an A
>    operand observes it only if the `VCVT` happens-before it (§8.6.3), which §8.2 obligation 1 already requires.
>    Converting an already `P-ready` tile sets `P-ready` again. Its BF16 payload is then not specified, because
>    the FP32 values were destroyed (§6.3).
> 2. **Other successful destination writes.** Every other instruction that names an ACC tile as a destination
>    clears its `P-ready` at the instruction's completion. This applies to any queue and any extent, and whether
>    the instruction writes all, some or none of the tile's elements. Among others, it covers:
>    - `MMA`, `MMA.T` and `MMA.MASKED` into that tile, accumulating or not;
>    - the in-place VEC and SFU operations;
>    - `VSCALE_ACC`, `VGATE`, `VMASK`, `VCOPY` and non-in-place `VCVT` into that tile;
>    - `LOAD.IDX` into ACC;
>    - `VFILL` into ACC, if AT-7 is accepted.
>
>    **Exception (A-K1).** An instruction to which the paragraph "`MMA` with no output columns" (§5.4, E-K3)
>    applies does not change `P-ready`. That it names `acc` as a destination, and is a writer of `acc` for §8.2
>    and §8.4, does not clear the attribute.
> 3. **Read-only operations.** An instruction that names the tile only as a source does not change `P-ready`.
>    Examples are an A operand of `MMA`, `src` of `VROWMAX`/`VROWSUM`/`VCOPY`/`VTOPK`/`VCVT` (`dst ≠ src`),
>    `src` of `STORE.2D` and `VGATE`, and an ACC mask of `MMA.MASKED`. A `P-ready` tile may be used as an A
>    operand any number of times. A reader of the FP32 values of a `P-ready` tile observes values that are not
>    specified (§6.3: "destroyed").
> 4. **Refused operations.** An instruction that does not complete because it faults (§10: a decode fault, a
>    hardware fault, or, in the reference simulator, a simulator-only fault) sets and clears nothing by these
>    rules. Hardware faults stop all queues (§10). A simulator-only fault makes the run non-conformant (§8.4). In
>    either case the program continues no further. After the fault, the `P-ready` attribute of every tile is not
>    specified, as the contents are not (§8.6.5).
> 5. **Faulted or partially completed writes.** An instruction that faults after writing some elements of an ACC
>    tile has not completed (§8.6.1). Rule 4 applies. Neither the elements it may have written nor the tile's
>    `P-ready` is specified, and nothing is rolled back.
> 6. **Metadata-only writes.** An instruction that names an ACC tile as a destination and writes no element of
>    it, but writes its valid region or names it as written, is a destination write under rule 2 and **clears**
>    `P-ready`. Example: `LOAD.IDX` into ACC with `nrows = 0` or `cols_valid = 0`. This matches E4: the tile
>    checks are on references, not on bytes. An `MMA` with N = 0 is not a case of this rule: it writes neither
>    elements nor the valid region, and the rule 2 exception applies to it (A-K1).
>
>    *History (not part of the rule).* Revision 2 at `780c53f` gave "an `MMA` with N = 0 into an ACC `acc`
>    (E12)" as an example of clearing. Under owner decision K-R2 the K-3 clarification keeps the data, the valid
>    region and `P-ready` of `acc` unchanged (`../k3-mma-n0-clarification.md` item 4, §8), so the example is
>    removed.
> 7. **Interpretation of converted data.** `P-ready` certifies that the low 16 bits of each element of the valid
>    region hold the BF16 rounding written by the most recent in-place `VCVT` of that tile.
>    - No v0.1 instruction changes that interpretation without naming the tile as a destination.
>    - Every change of the tile's contents or valid region is a destination write, and clears `P-ready` (rule 2).
>    - No other event sets `P-ready`. In particular, no target behaviour, no default and no attribute inherited
>      from an earlier program sets it. Whether `P-ready` persists across programs is not specified (§8.6.6
>      scope).

**What a conformant program can rely on.** The compiler's rule ("`VCVT` in place is the last write of S before the
PV MMA") is conformant under these rules and under Option B. A tile is `P-ready` for an A operand read exactly when
all of these hold:
- an in-place `VCVT` of it has completed;
- that `VCVT` happens-before the read;
- no destination write of the tile that clears `P-ready` (rules 2 and 6) intervenes in happens-before order. An
  `MMA` with N = 0 under E-K3 does not clear it (A-K1).

**Option B, kept in the record.** After any other write, `P-ready` is *unspecified*. A conformant program does not
use the tile as A until a new in-place `VCVT`, and the checking simulator treats it as not `P-ready`. Option B
admits the same conformant programs as A. It is not proposed, because A was approved in principle and is
deterministic for a checking simulator.

**Basis.** Neither option is derived from the target models. That both models clear `P-ready` on every write is
recorded as evidence (RF-8).

| Rule | Existing text it rests on | New content |
|---|---|---|
| 1 | §6.3 sets `P-ready`; §8.6.1 completion; §8.6.3 | the moment the attribute takes effect, stated; re-conversion |
| 2 | none (TS-1) | **newly established**: clearing |
| 3 | §6.3 "still an FP32 tile for every other consumer … destroyed" | reads do not clear |
| 4, 5 | §10, §8.4, §8.6.5 | the attribute after a fault is not specified, which extends §8.6.5's wording on contents to the attribute |
| 2 (exception A-K1) | E-K3 (K-3 clarification, proposed) | an N = 0 `MMA` under E-K3 leaves `P-ready` unchanged |
| 6 | E4, §8.6.1 | **newly established**: metadata-only writes clear |
| 7 | §6.3 | nothing else sets `P-ready` |

## 4. TS-2, minimum portion: full-tile closure, NC-10 (addition to §2.1). Unchanged from revision 1

> *Valid regions for full tiles and per-row vectors (E11).* These rules hold where the operands named are full or
> are per-row vectors. Other valid regions remain unspecified (TS-2).
> 1. `VSUB`, `VMUL`, `VADD`, `VMAX`, `VNEG`, `VEXP2` (fused forms included), `VRCP`, `VLOG2`, `VSIGMOID`,
>    `VSCALE_ACC` (`wide = 0`) and in-place `VCVT` leave the valid region of their in-place operand unchanged.
> 2. `VCOPY dst, src` sets the valid region of `dst` to that of `src`.
> 3. `VROWMAX`, `VROWSUM` and `VEXP2.SUM` follow §6.6.
> 4. `MMA` and `MMA.T` with `row0 = 0` and `wide = 0`, with `a` and `b` full (and `acc` full if
>    `accumulate = 1`), leave `acc` full (`[T_M, T_N]`). For `MMA.T` this rule needs T_K = T_N (§5.4).

Item 4 is the minimum TS-3 portion. `row0 ≠ 0` keeps §5.4. `VNEG` keeps E9. An `MMA` with N = 0 has no full `b`
and is not covered by item 4. Its `acc` is governed by the K-3 clarification (E-K3: data, valid region and
`P-ready` unchanged), not by E11. (Revision 2 said "E12 leaves its `acc` valid region at TS-3"; E12 is
superseded.)

**What stays unresolved:**
- partial in-place operands;
- `VGATE`, `VMASK`, `VSEL`, `VTOPK` and `LOAD.IDX`;
- non-in-place `VCVT`;
- `wide`;
- `VFILL`, which goes through AT-7 (`../vfill-clarification-proposal.md` §7) and is not part of E11.

## 5. NC-9: `MMA.T` (addition to §5.4). Unchanged from revision 1

> *`MMA.T` (E11).*
> - When T_K = T_N, `MMA.T acc, a, b, accumulate` computes acc[i, j] (+)= Σ_{k < K} a[i, k] · b[j, k] for i < M
>   and j < N.
>   - `(M, K)` is the valid region of `a`.
>   - `(N, K)` is the valid region of `b`. Its columns must equal K (§6.2).
>   - Numerics are as for `MMA` (§9, E1, E5, E6).
> - When T_K ≠ T_N, the shapes `MMA.T` accepts are not specified in v0.1.
> - `MMA.T` has no `wide` and no `row0` operand (§12).
> - An A operand from ACC requires `P-ready` (§6.3).

This adds no field and no instruction form, and it does not generalize to T_K ≠ T_N.

## 6. What M2-B-0 gets, and what stays open

| M2-B-0 step | E11 fact used |
|---|---|
| S = `MMA.T` q, k (full) | §5: index meaning. §4 item 4: S full. §3 rule 2: S not `P-ready` |
| `VMUL S, imm` | §4 item 1: S stays full |
| `VROWMAX m, S` | §2: m is a per-row vector of 64 rows |
| `VEXP2.SUM S, rowsum, vec = m` | §2 (OD-3): rowsum is a per-row vector, and `vec[r]` = (r, 0). §4: S stays full |
| `VCOPY`, `VMAX`, `VSUB`, `VEXP2`, `VMUL`, `VADD`, `VRCP` on per-row vectors | §4 items 1–2 |
| `VSCALE_ACC O, α` (`wide = 0`) | §4 item 1. §3 rule 2: O is not `P-ready`, and is never needed as A |
| `VCVT S, S, inplace` | §3 rule 1: `P-ready` at its completion. §4 item 1: S stays full |
| `MMA O, S, v` | §3 rules 1 and 3: `P-ready` observed through the VEC→MMA token, and kept by the read. §4 item 4: O full |
| next `MMA.T` into S | §3 rule 2: clears `P-ready` of S |

**Left open:** partial tiles, masks, `wide`, `row0`, addressing (G-4), row-tile roles, T_K ≠ T_N, and `VFILL`
(AT-7).

## 7. Normative impact

| Change | Class | Who could become non-conformant |
|---|---|---|
| Per-row vector at column 0, region `(M, 1)` | newly established | an implementation that places per-row values elsewhere. No conformant program is invalidated, because none could rely on a location before |
| OD-3: `VEXP2.SUM dst` ∈ VEC 2-D, distinct from `t` and `vec` | newly established domain | streams with another `dst`. These had no specified meaning before |
| `P-ready` set at the completion of in-place `VCVT` | clarification of §6.3 with §8.6.1 | none |
| `P-ready` cleared by every other destination write, metadata-only included (rules 2, 6), except an N = 0 `MMA` under E-K3 (A-K1) | **newly established** | a stream that uses a tile as A after an intervening destination write. Such a stream had no specified meaning before. An implementation or checker that keeps `P-ready` across such a write |
| Reads keep `P-ready` (rule 3) | clarification | none |
| After a fault the attribute is not specified (rules 4, 5) | clarification, consistent with §8.6.5 | none |
| Full-tile and per-row valid regions | newly established, narrow | implementations that change the valid region in these cases |
| `MMA.T` index meaning (T_K = T_N) | clarification of "read transposed" | none |

Encoding, edges and defaults are unchanged.

**Metadata after acceptance (not done now).** In `isa_semantics.json`, `p_ready` would become established:
- `clear` on every ACC destination operand, except the E-K3 case (A-K1). That case depends on N, which is derived
  from the runtime valid region of `b`, not from an instruction field. It is not expressible as an instruction-field
  predicate and is not to be encoded as one (SC-10, `../s1c-review-package.md`);
- `set` on in-place `VCVT`;
- unchanged on sources.

TS-2, TS-3 and TS-4 would gain the full-tile cases, and OD-3 would close. This follows the S1-c route after S1-c
acceptance.

## 8. Proposed §16 row

> | E11 | (date) | clarification establishing minimum tile-state semantics (§2.1, §5.4, §6.3; new §6.6). No instruction, opcode, field, edge or encoding change | Defines full tiles and per-row vectors (column 0, region `(M, 1)`). The destination of `VROWMAX`/`VROWSUM`/`VEXP2.SUM` is a 2-D VEC tile (closes OD-3). `P-ready` is set by in-place `VCVT` at its completion. It is cleared at completion by every other instruction that names the ACC tile as a destination, whether it writes elements or only the valid region, except an `MMA` with N = 0 under E-K3, which leaves it unchanged. It is unchanged by reads, and not specified after a fault (TS-1). Valid regions are stated for full tiles and per-row vectors under the elementwise VEC/SFU ops, `VCOPY`, in-place `VCVT` and non-`row0` MMA (part of TS-2/TS-3). The index meaning of `MMA.T` is stated when T_K = T_N. Partial tiles, masks, `wide`, `row0` addressing and T_K ≠ T_N remain open. |
