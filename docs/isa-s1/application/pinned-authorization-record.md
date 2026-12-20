# Pinned ISA authorization record for the compiler owner: bounded M2-B-0 stream (PA-1, PA-2, PA-3, PA-5; PZ-1)

**To:** the compiler owner (`aix-compiler`). **From:** the ISA owner (`aix-isa`, branch `isa-s1/implementation`).
**Status. In force as a provisional ISA authorization; not ISA text; changes no normative main.** It establishes no
implementation's conformance and extends to nothing beyond the stream of §2.

## 1. Pins

| Object | Pin |
|---|---|
| Contract | `online_softmax_v1@r1.1` = annotated tag **`online_softmax_v1-r1.1`** (tag object `378f3c7931b4523d0278f1f6e687eef59ef0215c`) on `aix-arch` commit **`3aa8d1ba92495db9b9b9b1e6ed56cf24cab13c6f`**, verified read-only. Blobs: `docs/146` `8c6f894f692762a38457f9d2419f00891a6656dc`, `docs/147` `476a178b42dabc3925b71b2bdf8d3f44853688b0`, `docs/148` `ac141f2249d87b379cd0522dcf96dab3653a7f48` (`docs/151` FRZ-2) |
| Architecture decisions | `aix-arch` `555ac006` (`docs/151`: FRZ-1 to FRZ-8, OEC-1 to OEC-8) |
| Compiler submissions answered | `aix-compiler` `d9b033d` (addendum: PA-5 request, HO-2) and `a127fbd5` (A0 record: HO-A2, revised descriptor plan) |
| Normative ISA | main `6783f6a` (v0.1.0-E9) |
| ISA application candidate (not merged) | `isa-s1/implementation`: E10 `6371210`, E11 `fd9dd86`, E12 `ec0aca6`, E13 `d82792a` (v0.1.0-E13) |
| Grant record | `../closure/p1-provisional-authorization.md` (`145a809`), confirmed and pinned here |

## 2. The bounded stream (unchanged from the grant)

One function, one head, one 64-row Q tile, d = 128, f32 output; K and V blocks of 128 rows; n ∈ {1, 2, 4, 8},
static (OEC-1); full tiles, no mask; the peeled source as `docs/151` OEC-3 to OEC-7 fix it (block-0 PV and every QKᵀ
block into `linalg.fill(-0.0)`, `accumulate = 0`; −inf row-maximum init by bit pattern; `aix.sfu.exp2`,
`aix.sfu.rcp`, `aix.row_sum`; explicit BF16 RNE); **unfused** `VSUB`/`VEXP2`/`VROWSUM`; T_M = 64, T_K = T_N = 128;
`row0 = col0 = wide = 0` everywhere; instructions `LOAD.2D`, `MMA.T`, `MMA` (A from ACC), `VMUL`, `VROWMAX`, `VCOPY`,
`VMAX`, `VSUB`, `VEXP2`, `VROWSUM`, `VADD`, `VSCALE_ACC`, in-place `VCVT`, `VRCP`, `STORE.2D`, `PUSH`/`POP`. No
`VFILL`, no N = 0 `MMA`, no `LOAD.IDX`.

## 3. Confirmation against the frozen r1.1 contract

| # | Statement (text as granted) | r1.1 clause it serves | Confirmed | Lapses when |
|---|---|---|---|---|
| PA-1 | per-row vectors at `(r, 0)`, region `(64, 1)`; `VROWMAX`/`VROWSUM` `dst`; `vec` operands read at `(r, 0)` | OSV-5 per-row m, r, l, α, q; PGR-4 ("over the summed columns") | **yes** | E-S1D9 §6.6 and §2.1 definitions are applied and merged to main, or rejected |
| PA-2 (a), (b) | full-tile closure of the listed in-place ops; `VCOPY` copies the region | OSV-5 elementwise steps on full tiles; OSV-3 full tiles | **yes** | E-S1D9 §2.1 closure applied and merged, or rejected |
| PA-2 (c) | **PV extension:** `MMA.T` (`a` in INP, non-accumulating) and `MMA` (`a` in ACC, `P-ready`; non-accumulating, or accumulating onto a full `acc`) leave `acc` full | OSV-5 block products; OEC-2 (O_0 = B_0, non-accumulating); OSV-7 | **yes** | as PA-2 (a) |
| PA-3 | `MMA.T` with T_K = T_N = 128, non-accumulating, full operands: acc[i, j] = Σ_k a[i, k]·b[j, k] | OSV-5 S_j = MMA.T(Q, K_j) for every block (OEC-4) | **yes** | E-S1D9 §5.4 `MMA.T` applied and merged, or rejected |
| PA-5 | `VMAX`: non-NaN larger operand, {+0, −0} → +0, NaN propagates; `VROWMAX`: NaN propagates; NaN sign, payload, quietness unspecified | OEC-6 route (b); OSV-5 m update; NPF-10 tie | **yes** | E10 is accepted and merged to main (its §5.3 rows then govern, with identical content for this stream), or rejected |

**`maximumf` correspondence (`docs/151` OEC-6).** With PA-5 in force, `arith.maximumf` → `VMAX` (LM-4) and
`linalg.reduce {maximumf}` → `VROWMAX` (LM-3) correspond exactly for the stream on every input, NaN payloads
unspecified on both sides. RDC-1 (the RPC-3 fallback) is not needed while PA-5 or applied E10 is in force; the
compiler may still print it. **The reasoning of `43ec4e0` D-P1-3 that relied on TIE-2 is withdrawn**; the ISA basis
for the tie is PA-5 (and E10 §5.3 once merged), never TIE-2. This closes the cross-owner discrepancy `docs/151` §2.4
records and the compiler's HO-A2 tie item.

**Unchanged:** PA-4 (fused `VEXP2 t, vec`, `VEXP2.SUM`) stays **declined**. E10 as applied defers the fused
semantics (E10-R1), so no fused selection has an ISA basis in this release.

## 4. PZ-1 resolved: zero `row0` and `col0`

> **Later: PZ-1 retired at main `881e4aa` (v0.1.0-E17).** Every authorized instance is covered by §6.7. See
> `../g4/pz1-retirement-check.md`. The text below is kept as the record of the grant.

> **ISA confirmation (PZ-1), within the bounded M2-B-0 authorization only.** For `LOAD.2D` and `STORE.2D` with
> `row0 = 0` and `col0 = 0`, the fields introduce **no address offset**: the instruction accesses exactly the
> elements the named `region` descriptor and `rows_valid`/`cols_valid` select, as if the fields were absent.

**Not authorized and not closed:**
- any non-zero `row0` or `col0` (the compiler's former LM-0b, `row0 = 128j`, stays unauthorized);
- any other G-4 obligation: the general addressing meaning of `row0`/`col0` of `LOAD.2D`, `LOAD.3D` and
  `STORE.2D`, and the `LOAD.3D` third dimension, stay open (E9 AT-8, §8.6.4);
- use of PZ-1 outside the stream of §2.

**Applied to the compiler's revised plan (`a127fbd5` §6).** Per-block descriptors with base = tensor base + 32768·j,
shape `[128, 128]`, bf16, stride `[256, 2]`, `row0 = col0 = 0`; one descriptor each for Q and O; at most 18
descriptors for n = 8 against 256 ids. Under PZ-1 each `LOAD.2D` reads exactly its block. **Consistent.** The A0
verifier's refusal of non-zero `row0`/`col0` matches the authorization. The oracle's reading of the VFILL-form
goldens' `row0` as a row offset is the reference compiler's convention, labelled as such, and is not covered by PZ-1.

## 5. What remains outside this record

| Item | Status |
|---|---|
| Profile values (VEC and `VCVT` rounding, SFU functions, row-sum tree) | profile-level (P1B-3, PLG-A1; `docs/151` PQB-1 to PQB-4) |
| A0 work | needs none of PA-1 to PA-5 or PZ-1 (confirmed in `145a809` §5; `docs/151` §2.5 agrees) |
| Release of A1 or any execution | not the ISA owner's to give here; compiler and release owners |
| Target conformance or qualification | none established |

## 6. Re-pin instruction to the compiler

Cite this record (`isa-s1/implementation`, the commit that adds it) together with `145a809`. After E10 and E-S1D9
are merged to main, re-pin to the merged revision; each PA then lapses as §3 states, and the merged text governs.
