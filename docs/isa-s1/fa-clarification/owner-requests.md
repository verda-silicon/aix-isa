# Owner requests: architecture numerical-profile decisions, RTL feasibility, compiler handoff

**Revision 2.** Revision 1 is the text at `12555b5`. This revision adds:
- the correspondence with `aix-arch` `1c709d64` (`online_softmax_v1` r0, proposed; r1 not available);
- the K-3 disposition (E12);
- E11 revision 2;
- the VFILL revision 3 handling decision.

From `aix-isa`. Nothing here modifies another repository.

**Pins, read only:**
- `aix-compiler` `973888d`;
- `aix-rtl` `7ddd252` (numerics) and `0641809` (K-3);
- `tcta` `701d777`;
- `aix-arch` `1c709d64`.

**Unchanged:**
- Architecture A is normative; Architecture B (B56/S24) is experimental.
- NPD-1..NPD-6 are untouched.
- No numerical default changes.

## 1. Architecture owner (`aix-arch`)

**Profiles and guarantees.** A numerical realization profile is not an ISA accuracy guarantee.
- A profile may state properties the ISA leaves open.
- An implementation may claim correspondence to a named profile only once the evidence that profile requires
  exists (r0 §7, specification against qualification).
- Profile names are architectural. They are not taken from tools.

r0 accepts all three points (§5: "an implementation's name is never a profile name").

| # | Request (revision 1) | r0 answer (proposed, not in force) | ISA position | Still needed |
|---|---|---|---|---|
| AP-1 | VEC elementwise rounding (NC-7) | FAD-5: binary32 RNE, subnormals kept, one rounding, no contraction; NaN payload free | consistent. **Kept as a profile requirement.** Candidate erratum assessed in `architecture-r0-review.md` §3.1, not applied (D-5) | acceptance of FAD-5; prerequisites in §3.3 |
| AP-2 | `VCVT` rounding (NC-8) | FAD-6: RNE, sign kept, overflow to ∞, subnormals kept, NaN to a quiet NaN | the same (§3.2) | acceptance of FAD-6 |
| AP-3 | Row-reduction order and rounding (NC-5) | FAD-7: the source fixed; the order a named deterministic profile field, with E1 as reference | matches option 2 of the E10 §4 placeholder | acceptance of FAD-7; then the ISA decision D-4 |
| AP-4 | binary32 SFU properties | NPF-7 to NPF-9, by profile only. ISA 9 not extended (§2 Q4) | consistent with E10 "not covered" | — |
| AP-5 | Chain kind and Architecture A (X-7) | §2 Q1–Q2: consistent with Architecture A, and not part of it | no ISA question | — |
| AP-6 | Architecture A accumulate addition RNE | §2 Q2: the combination is binary32 per ISA E1. The block bits come from the MMA profile (NPF-2) | E1 says "added once, in binary32", with no mode. **Still unstated in the ISA** | the architecture owner to confirm whether NPF-2 fixes the mode |
| new | Findings F-1 to F-7 on r0, F-3 substantive (the bound on `l` omits rescale compounding) | — | `architecture-r0-review.md` §4 | r1 |
| new | After E10 Z1: NPF-10's `VMAX` tie becomes fixed by the ISA (F-7) | — | — | r1 |

## 2. RTL owner (`aix-rtl`): feasibility evidence and K-3

Each item asks for evidence that the v1 core meets the proposed text, or a statement that it does not.
- The pointers are what a static reading suggests.
- **They are not accepted as semantics, and existing RTL behaviour is not legalized by them.**
- Nothing was run here.

| # | Proposed text | Evidence requested | Static pointer (unverified) |
|---|---|---|---|
| RF-1 | E10 cutoff: +0 for SFU inputs ≤ −127, applied to the fused input | the cutoff test is on the post-subtraction value, and the sign of the zero | `vec_unit.sv:325–326` |
| RF-2 | E10 A2 over every BF16 input, reference R1 (D-1); x = −126.5 included | per-function conformance. "Row-relative 2⁻¹⁰" is a different metric | `sfu.sv`, `README.md` |
| RF-3 | E10 §9.1 (overflow rows on BF16 inputs only) | each row | `sfu.sv` header |
| RF-4 | fused input = `VSUB` result | the same adder and rounding as `VSUB` | `vec_unit.sv:290–292` |
| RF-5 | `VEXP2.SUM` sums the binary32 values written, as stored | which values feed the reduction, and the order | `vec_unit.sv:338–396` |
| RF-6 | N1 (NaN propagates); Z1 (`VMAX` tie +0); NaN payload D-3 | NaN propagation and payload for `VROWMAX`/`VMAX`. **Reconcile the two tie comments** | `vec_unit.sv:141–163`, `f32_misc.sv` |
| RF-7 | (for D-5) VEC arithmetic and `VCVT` rounding, NaN payload | the binary32 adder, the multiplier, and the BF16 rounder | `rtl/fp/` |
| RF-8 | E11 §3 rules 1–7 | every destination write clears `P-ready`, **metadata-only writes included** (`LOAD.IDX` into ACC with an empty extent; `MMA` N = 0 into ACC); only in-place `VCVT` sets it, at completion | `vec_unit.sv:376–396`, `mma_unit.sv:429–432`, `dma_load.sv:215` |
| RF-9 | E11 §1–§4 | per-row vectors at column 0, `(M, 1)`; full-tile closure | `vec_unit.sv:376–396` |
| RF-10 | VFILL revision 3 (§7) | the tier 1 immediates bit for bit; what the extent check at `:554` does on violation (feasibility of V-6 H-b) | `vec_unit.sv:221–235, 519, 554` |
| **RF-11** | **E12 (K-3)** | **The ISA does not prohibit N = 0, and E12 states it legal with zero-work semantics. K3-1 violates §5.4 for the following `MMA`, so K-3 stays an open correctness blocker under the ISA.** The fix is the RTL owner's. The ISA imposes nothing on its form. Regression: the preregistered FP-4 | `corrective-results.md` §5 |
| RF-12 | §8.4 with E4: metadata-only writes are writes | C-10: until the debug checker models them, its verdicts on streams with empty extents are not §8.4 verdicts (K3-3 TC1 is a false rejection; SP-10 shows the false-acceptance direction) | `corrective-results.md` §5, §9 |
| RF-13 | §8.6.1 completion is effect-based | H-R6 (no stray reads after `done`) is an RTL requirement, stricter than the ISA. Keep it, or drop it, as the RTL owner decides | — |

## 3. Compiler owner (`aix-compiler`): updated handoff

This supersedes C-8 of `../owner-handoffs.md` and revision 1 of this section where they differ.

1. **Explicitly peeled source remains the accepted direction** (D-1). Its equivalence domain is: no NaN scores,
   every row maximum > −1e30, and n ≥ 1.
2. **Automatic sentinel or `VFILL` elimination remains unauthorized**, in both directions.
3. **The signed-zero exception is conditional on the reference realization.** It holds only if all of these do:
   - `VFILL` writes the immediate's bits (revision 3 tier 1: `0x00000000` is +0);
   - the `VEXP2` cutoff returns +0 (E10);
   - `VSCALE_ACC` gives +0 · +0 = +0 (NC-7: a profile requirement under r0 FAD-5, not ISA);
   - the accumulate addition gives +0 + (−0) = +0 (AP-6: still unstated in the ISA).

   r0 §2 Q3 adds a correction: on TCTA, class Z cannot occur.
4. **binary32 SFU accuracy is profile-defined.** §9 and E10 bound `VEXP2`/`VRCP` only over the BF16 input domain.
   `#aix.numerics<…, sfu = target>` must not read "within §9" for M2-B-0's inputs.
5. **`VSCALE_ACC` rounding is not established by the ISA.**
   - "§5.3: `VSCALE_ACC` is fl32(O·α)" is a contract requirement of r0 (FAD-5) if that is accepted, and not ISA
     text. The same holds for `VMUL`, `VADD` and `VSUB`.
   - Mark the dependent rows as depending on `online_softmax_v1` until it is accepted (r0 §8).
6. **`VEXP2.SUM` row sum.**
   - E10 proposes that the SFU input is the `VSUB` result, and that the summed values are the binary32 values
     written.
   - E11 proposes the destination.
   - The order is the architecture owner's (FAD-7).
   - **Neither non-zero nor finite `l` is an ISA property.** Positivity l ≥ 1 is a consequence of the r0 contract
     under OSV-4. Finiteness additionally needs the premise of finding F-3 (E10 §5 C1–C8).
   - Print OSV-4 as an assumption of every result (r0 §8).
7. **`VCVT` and `P-ready`.**
   - The last-write-before-MMA rule is correct under E11 revision 2. `P-ready` takes effect at the completion of
     the in-place `VCVT`, and the VEC→MMA token orders the read after it.
   - Any destination write, an empty one included, clears `P-ready`.
   - The `VCVT` rounding is FAD-6, as a profile requirement.
8. **`MMA.T`.** The meaning holds for T_K = T_N only. Take T_K = T_N from the descriptor (r0 OSV-2).
9. **Preconditions for the bounded domain** are compiler and runtime preconditions, not instruction restrictions.
   - r0 OSV-4 states them as runtime preconditions: no NaN and no +∞ in S′, a finite block-0 maximum, and c
     finite.
   - **Not excluded by them:** the `VMAX` ±0 tie (Z1 now settles it in the ISA, if accepted); every rounding
     question; binary32 SFU accuracy.
10. **K-3 (information only).** N = 0 is not prohibited (E12). Until the RTL fixes K-3, the v1 core corrupts an
    `MMA` issued within about 16·`n_cg` cycles after an N = 0 `MMA` with a different A operand. That is a target
    defect, not an ISA rule. M2-B-0 contains no N = 0 `MMA`.
11. **VFILL.** The reference kernels' three fills are tier 1 of revision 3. Do not emit row-tile, INT32 or
    zero-extent `VFILL`s. They are outside the domain and not conformant.
12. **M2-B P1 through P6 remain gated** on the owner decisions in the compiler's §7. No ISA proposal in this
    submission is in force, and r0 is not in force.
13. **Architecture.** A is normative; B56/S24 is experimental.
