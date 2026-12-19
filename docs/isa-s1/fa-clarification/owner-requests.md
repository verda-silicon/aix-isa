# Owner requests: architecture numerical-profile decisions, RTL feasibility, compiler handoff

From `aix-isa`. Nothing here modifies another repository.

**Pins, read only:**
- `aix-compiler` `973888d`;
- `aix-rtl` `7ddd252`;
- `tcta` `701d777`.

**Unchanged:**
- Architecture A is normative; Architecture B (B56/S24) is experimental.
- NPD-1..NPD-6 are untouched.
- No numerical default changes.

## 1. Architecture owner (`aix-arch`): numerical realization decisions

**Profiles and guarantees.** A numerical realization profile is not an ISA accuracy guarantee.

- A profile may state properties the ISA leaves open.
- An implementation may claim correspondence to a named profile only once the evidence that profile requires
  exists.
- Profile names are architectural. They are not taken from the tools that implement them: not "tcta", "numpy",
  "rtl" or "sim".

| # | Decision requested | Why | ISA text waiting on it |
|---|---|---|---|
| AP-1 | Rounding of VEC elementwise arithmetic: `VSUB`, `VMUL`, `VADD`, `VSCALE_ACC` (vec and imm), and the fused subtraction of `VEXP2`. Also: subnormals kept or flushed, NaN and ∞ behaviour, and whether the rule is ISA-level or profile-level | §5.3 describes each operation (`acc[r, :] *= vec[r]` …) but establishes no rounding. **`VSCALE_ACC` binary32 RNE multiplication is not established by §5.3.** The dequant RNE rule (§4, §9) belongs to dequantization only and is not a candidate by analogy | NC-7; E10 §5 C2 |
| AP-2 | `VCVT` BF16 conversion: rounding mode, NaN, overflow (to ∞ or saturated), subnormals | §6.3 says "the BF16 rounding" without a mode | NC-8 |
| AP-3 | Row reductions (`VROWSUM`, `VEXP2.SUM`): is the E1 order normative, or implementation-defined and deterministic per configuration? Is each addition an IEEE binary32 addition, and in which mode? | E1 fixes the reference simulator's order as "a clarification (no semantic change)", and §9 has no VEC-reduction rule | E10 §4; E10 §5 C5 |
| AP-4 | Whether any profile states properties of `VEXP2`/`VRCP` for binary32 inputs outside the BF16 domain (sign, range, monotonicity, a bound) | E10 states no ISA accuracy there and does not introduce a binary32 bound. M2-B-0's SFU inputs are all of this kind | E10 §5 C4, and the upper bound for a finite `l` |
| AP-5 | (Unchanged from the compiler's X-7) whether the compiler's `online_softmax` chain kind neither falls under nor contradicts Architecture A | Architecture A defines MMA products only | — |
| AP-6 | Whether, under Architecture A, the binary32 addition of the previous accumulator value (E1, E5 "applied in binary32") is round-to-nearest-even | The D-1 sign-of-zero statement depends on it (§3) | — |

## 2. RTL owner (`aix-rtl`): feasibility evidence for the proposed contract

Each item asks for evidence that the v1 core meets the proposed text, or a statement that it does not. The
pointers are what a static reading at `7ddd252` suggests. **They are not accepted as semantics, and existing RTL
behaviour is not legalized by them.** No simulation, formal or synthesis run was made here; any run is the RTL
owner's to authorize.

| # | Proposed text | Evidence requested | Static pointer (unverified) |
|---|---|---|---|
| RF-1 | E10 cutoff: +0 for SFU inputs ≤ −127, applied to the fused input | that the cutoff test is on the post-subtraction value, and the sign of the zero | `vec_unit.sv:325–326` (`le_m127`, `POS_ZERO`) |
| RF-2 | E10 guarantee for BF16-domain inputs, metric A2 (or A1) | per-function conformance over every BF16 input in the domain. The README's "row-relative 2⁻¹⁰" is a different metric and is not evidence for the guarantee | `sfu.sv` (table plus interpolation), `README.md` test table |
| RF-3 | E10 §9.1 special values | each table row | `sfu.sv` header comment |
| RF-4 | E10 fused subtraction is the `VSUB` result | that the same adder and rounding as `VSUB` produce the SFU input | `vec_unit.sv:290–292` |
| RF-5 | `VEXP2.SUM` sums the values written to `t` | which values feed the reduction (after the cutoff, as written), and the order | `vec_unit.sv:338–396` |
| RF-6 | maximum: NaN rule N1 or N2; `VMAX` tie Z1 or Z2 | NaN propagation, and the ±0 tie for `VMAX` and for `VROWMAX` | `vec_unit.sv:141–163` (`max_from_diff`, comment "NaN propagates") |
| RF-7 | (after AP-1 and AP-2) VEC arithmetic and `VCVT` rounding | rounding of the binary32 adder and multiplier and of the BF16 rounder | `rtl/fp/`, `vec_unit.sv` lane ALUs |
| RF-8 | E11 §3 `P-ready` (Option A) | that every write path clears `P-ready` (VEC, MMA, `LOAD.IDX` into ACC, `VFILL`) and only in-place `VCVT` sets it | `vec_unit.sv:376–396`, `mma_unit.sv:429–432`, `dma_load.sv:215` |
| RF-9 | E11 §1–§4: per-row vectors at column 0 with region `(M, 1)`; full-tile closure | the metadata writes for `VROWMAX`/`VROWSUM`/`VEXP2.SUM` and the in-place ops | `vec_unit.sv:376–396` |
| RF-10 | VFILL bounded proposal (`../vfill-clarification-proposal.md` §6) for the golden subset | that the immediate is written bit for bit, the extent and region, and how out-of-domain destinations are handled | `vec_unit.sv:221–235, 519, 554` |

## 3. Compiler owner (`aix-compiler`): updated handoff

This supersedes C-8 of `../owner-handoffs.md` where they differ.

1. **Explicitly peeled source remains the accepted direction** (D-1). The source is written peeled by the user. Its
   equivalence domain is no NaN scores, every row maximum > −1e30, and n ≥ 1.
2. **Automatic sentinel or `VFILL` elimination remains unauthorized.** The compiler must not rewrite a
   VFILL-initialized online softmax into a peeled one, or the reverse.
3. **The signed-zero exception is conditional on the applicable reference realization.** "The peeled stream equals
   the VFILL form except the sign of a zero in O" holds only if all of these do:
   - `VFILL` writes the immediate's bits, so `0.0` is +0 (AT-7, `../vfill-clarification-proposal.md` §6);
   - the `VEXP2` cutoff returns +0 (E10, M-8);
   - `VSCALE_ACC` computes +0 · +0 = +0 (AP-1);
   - the Architecture A accumulate addition +0 + (−0) gives +0 (AP-6).

   Until then the exception is a statement about the reference realization, not an ISA fact.
4. **General binary32 SFU accuracy remains profile-defined.** §9, and E10 if accepted, bound `VEXP2`/`VRCP` only
   over the BF16 input domain. M2-B-0's scaled scores, score differences, α arguments and row sums are binary32
   values outside it.
   - The meaning of `#aix.numerics<arch_a, sfu = target>` must not read "within §9" for those inputs.
   - Suggested wording: "the target's SFU result; §9 applies only to BF16-domain inputs; otherwise no ISA bound".
5. **`VSCALE_ACC` rounding is not established by the ISA.** The compiler's citation "§5.3: `VSCALE_ACC` is fl32(O·α)"
   is an assumption pending AP-1. So are `VMUL` (scale, l·α), `VADD` (l + rowsum) and `VSUB` (m_old − m_new).
6. **`VEXP2.SUM` row-sum and non-zero properties require clarification.**
   - The SFU input, the values summed and the destination are proposed in E10 and E11. They are not yet normative.
   - The order is AP-3.
   - `l > 0` is not established: it needs C2, C4 and C5 of `proposed-E10-sfu.md` §5.
7. **The `VCVT` rule stays.** The last-write-before-MMA rule remains correct under both E11 TS-1 options.
   `VCVT` rounding is AP-2.
8. **`MMA.T`.** The meaning holds for T_K = T_N, with no `wide` and no `row0`. Check T_K = T_N from the descriptor.
9. **Preconditions for the bounded domain.** These are compiler preconditions, not instruction restrictions, and
   must not be generalized into ISA rules.
   - **Preconditions:** every Q, K and V value is finite; every S and S′ element is finite; the scale is finite;
     there is no mask; tiles are full; n ≥ 1.
   - **What they exclude:** NaN and ∞ in `VROWMAX`/`VMAX`; ∞ − ∞ in the fused subtraction.
   - **Conditional exclusion:** `VEXP2` overflow is excluded only if the fused difference S′ − m ≤ 0. That holds
     for any IEEE-rounded subtraction (AP-1).
   - **Not excluded:** the `VMAX` ±0 tie (zeros occur in finite data); every rounding question (AP-1..AP-3);
     binary32 SFU accuracy (AP-4).
10. **M2-B P1 through P6 remain gated** on the owner decisions listed in the compiler's §7. No ISA acceptance in
    this release unblocks them.
11. **Architecture.** A is normative; B56/S24 is experimental.
