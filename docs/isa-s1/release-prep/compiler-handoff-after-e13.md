# Compiler handoff after the E13 integration

**For the compiler and release owners.** This states what changed. It authorizes nothing in `aix-compiler`, and
no pin there is edited from here. It supersedes the hypothetical section 3 of `compiler-pin-consequences.md`, which
is kept, where they differ.

## 1. Exact applied revision on main

| Subject | Applied text on main `01f24a3` (v0.1.0-E13) |
|---|---|
| **E10**: SFU accuracy measurement, `VEXP2` cutoff, §9.1 special values, `VMAX`/`VROWMAX` NaN (N1) and signed-zero (Z1) rules | §5.3, §9, §9.1, as applied at `6371210`. **E10-R1 is deferred**: the rounding of the fused subtraction and the values `VEXP2.SUM` adds are not specified |
| **K-3 = E11**: `MMA` with no output columns | §5.4 "MMA with no output columns", as applied at `fd9dd86` |
| **VFILL = E12**: bounded `VFILL`, formerly AT-7 | §5.3 row and the "`VFILL` (erratum E12)" paragraph, as applied at `ec0aca6`. Row-tile, INT32 and zero-extent forms stay unspecified (AT-7 narrowed) |
| E13: cross-queue tile-write ordering, access classification by reference | §8.2 obligation 5, "Tile accesses for ordering", §8.4, as applied at `d82792a` |
| Encoding | version 1, `ISA_VERSION` 0.1.0; encoding and views byte-identical to the previous main |

## 2. Provisional authorizations (pinned record `a5ba351c` §3 and §4; grant `145a809f`)

| Grant | Lapse rule as granted | Status after the E13 integration |
|---|---|---|
| **PA-5** (`VMAX`, `VROWMAX` maximum semantics) | "E10 is accepted and merged to main" | **Superseded.** E10 is accepted (AC-1) and merged (`01f24a3`). The E10 §5.3 `VMAX` and `VROWMAX` rows govern, with content identical for the bounded stream (pinned record §3). The `maximumf` correspondence (OEC-6) now rests on E10 §5.3 |
| PA-1 (per-row vectors at column 0) | E-S1D9 §6.6 and §2.1 applied and merged, or rejected | **In force, provisional.** Not affected: E-S1D9 is not applied |
| PA-2, including (c) (full-tile closure, the P·V `MMA` extension) | E-S1D9 §2.1 closure applied and merged, or rejected | **In force, provisional.** Not affected |
| PA-3 (equal-shape `MMA.T` index meaning) | E-S1D9 §5.4 `MMA.T` applied and merged, or rejected | **In force, provisional.** Not affected. E11 states `MMA.T` N = 0 only; it does not state the index meaning |
| PZ-1 (zero `row0`/`col0` add no offset, bounded stream only) | no E10 to E13 trigger; G-4 open | **In force, provisional, bounded.** Not affected |
| PA-4 (fused `VEXP2`, `VEXP2.SUM`) | — | **Still declined** (E10-R1 deferred) |

**PA-1 to PA-5 are not collectively discharged.** Only PA-5 is superseded, because its own lapse rule is met. Each
of the following keeps its own application gate:
- **E-S1D9:** PA-1, PA-2, PA-3, `P-ready`, the valid-region clauses (TS-1, TS-2, OD-3);
- **G-4:** PZ-1 and non-zero `row0`/`col0`.

## 3. What the compiler owner would do (their decision)

- Re-pin `semantic_pins.json` `isa` to `01f24a3`.
- Record PA-5 as superseded by E10 §5.3. Keep `145a809f` and `a5ba351c` as the record of PA-1 to PA-3 and PZ-1. The
  not-authorized list is unchanged.
- `pins.json` (executable, `6931515` E8): main now carries the S1-b `encoding.py` and `model.py`. Binary
  compatibility is S1-b's evidence; a re-pin and any re-run are the compiler owner's choice.
- **E12:** the bounded `VFILL` domain is now normative. Whether S5's class-Z treatment may rely on it is for the
  compiler and architecture owners (`aix-arch` `docs/159` XST-15).
- **E13 obligation 5:** cross-queue write-write ordering is a normative obligation on emitted streams.
- **Metadata:** compiler adoption of the draft metadata stays unauthorized.
