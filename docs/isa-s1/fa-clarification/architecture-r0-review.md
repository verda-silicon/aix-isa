# ISA-owner review of `online_softmax_v1` r0 (`aix-arch` `1c709d64`), and NC-7 / NC-8 as candidate errata

**Status.** This is a review from the ISA side, for coordination with the architecture owner. It decides nothing
for the architecture owner and changes no ISA text.

- **Read.** `aix-arch` `1c709d64`
  (`docs/145-flashattention-online-softmax-v1-numerical-profile-contract.md`), with `git show`, not modified.
- **r1 disposition.** Not available. The branch `arch/fa-online-softmax-profile-contract` is at `1c709d64`
  locally and on `origin`; this was checked with `git ls-remote`, without a fetch. Everything below is against
  r0, and must be re-read when r1 appears.
- **Labels.** As `../fa-numerical-interface-assessment.md`: [E] established, [T] target, [P] profile or proposal,
  [U] unresolved.

## 1. Three layers, kept distinct

| Layer | What it is | Status now | Who may rely on it |
|---|---|---|---|
| **ISA guarantee** | text of `spec/aix-isa-v0.1.md`. Proposed: E10, E11, E12 | E9 in force. E10–E12 proposed, not applied | every implementation and program, once accepted |
| **Architecture-policy requirement** | r0 clauses OSV-1..12 and fields NPF-1..13: requirements a *named profile* must meet for `online_softmax_v1` | proposed (FAD-1..11), **not in force** | a compiler result bound to a profile, once the implementation is qualified (r0 §7) |
| **Target evidence** | TCTA and `aix-rtl` behaviour by static reading | [T] | nobody, as a basis |

An r0 decision on NC-5, NC-7 or NC-8 is a profile requirement. **It does not become ISA text by being decided.**
r0 says so itself (§3: "They are not ISA text"; FAD-11 "optional").

## 2. Correspondence of r0 with the ISA proposals

| r0 item | ISA proposal | Consistent? | Note |
|---|---|---|---|
| FAD-8: cutoff exception, +0, for all binary32 inputs | E10 §2 cutoff | **yes** | the scope "every SFU input ≤ −127" is the E9 clause's own. It is a value rule, not an accuracy extension |
| NPF-8: exp2(±0) = 1 exactly; outputs ≥ +0 and finite for inputs ≤ 0 | E10 gives only A2 at ±0 (bf16(y) ∈ [1 − 2⁻⁶, 1 + 2⁻⁶]) | **compatible**. NPF-8 is stricter, and is a profile field | not proposed as ISA text |
| NPF-8: subnormal-output handling in (−127, −126) "named" | E10 A2 covers the one BF16 input there, x = −126.5 (ref = 91·2⁻¹³³) | **compatible, with a constraint** | a profile's handling must still meet A2 at x = −126.5 (finding F-5) |
| §2 Q4: "exact-f64-rounded-f32 is a function only if the binary64 exp2 is specified" | E10 D-1 (reference R1 exact, or R2 correctly rounded binary64) | **supports R1** | the ISA reference should not depend on a binary64 library |
| FAD-5 (NC-7), FAD-6 (NC-8) | not in E10/E11 | — | assessed as candidate errata in §3 |
| FAD-7 (NC-5 numerical part) | E10 §4 placeholder | **matches option 2** of the placeholder | still pending |
| NPF-10: `VMAX` tie "named"; selection fixed | E10 Z1 (+0), N1 | **compatible** | r0 leaves the tie to the profile. Under E10 Z1 it becomes ISA, and the profile field is then fixed by the ISA |
| NPF-11: NaN results "named or unspecified"; FAD-5/6 "payload not specified" | E10 D-3 | **compatible** with D-3 P1 | — |
| OSV-6, item 9: `VCVT` is the last write before the PV MMA | E11 §3 rules 1–3 | **yes** | conformant under Option A and Option B |
| OSV-2: descriptor gives T_K = T_N = 128 | E11 §5 | **yes** | — |
| OSV-4 runtime preconditions | E10 §5 C7 | **yes** | runtime, not ISA |
| §4.3 l ≥ 1 | E10 §5 C1–C7 | **yes, as a contract consequence** | not an ISA guarantee |
| §4.3 upper bound 128·n·(1 + e) | E10 §5 C8 | **no**: see F-3 | — |
| K-3 | E12 | not affected | full tiles; no N = 0 |

## 3. NC-7 and NC-8 as candidate ISA errata

The architecture owner offers both for transfer (FAD-11). They are assessed here as erratum candidates. **They
are not drafted into E10 or E11, and nothing is applied.**

### 3.1 NC-7: VEC elementwise arithmetic

**Candidate text, for assessment only:**

> *VEC arithmetic (candidate).* On FP32 elements, `VSUB`, `VMUL` and `VADD` (per-row and immediate forms),
> `VSCALE_ACC` (`wide` included) and the fused subtraction of `VEXP2`:
> - compute the IEEE 754 binary32 operation of their operands, rounded once to nearest, ties to even;
> - keep subnormal operands and results;
> - contract no two instructions into one rounding;
> - give infinities and signed zeros as IEEE 754 specifies for the operation under that rounding.
>
> A NaN result is a NaN (D-3). INT32 elements are not covered.

| Aspect | Assessment |
|---|---|
| Compatibility, FlashAttention | supplies C2 of E10 §5 as ISA rather than as contract. The compiler's `VSCALE_ACC = fl32(O·α)` citation would become an ISA fact |
| Compatibility outside FlashAttention | the same instructions are used by the KDA triangular-solve macro (`VSUB`, Appendix B), MoE gating and scaling (`VMUL`), and MLA decode (`VSCALE_ACC` on `wide`). Those programs gain a fixed rounding. **No stream changes encoding or meaning.** Each result that was implementation-defined becomes fixed |
| Implementations | an implementation that flushes subnormals, truncates, or fuses a multiply-add **becomes non-conformant**. This restricts future targets, an ASIC that wants FTZ for example. Static evidence for both current targets is consistent [T]: TCTA uses NumPy float32; `aix-rtl` `f32_add`/`f32_mul` claim RNE with subnormals. Not verified (RF-7) |
| Interactions | §9's whole-kernel tolerance is unchanged. E5 and Architecture A are unaffected, because MMA is not covered. `VGATE` (`decay` especially), `VMASK` and `VSEL` are not covered and need their own decisions. Dequant RNE (§4, §9) is unrelated and is not extended |
| NaN payload | must stay D-3. The targets differ [T] |
| Class if adopted | **newly established numerical semantics; restricts implementations; not editorial**; no encoding change |

### 3.2 NC-8: `VCVT` binary32 → BF16

**Candidate text, for assessment only:**

> *`VCVT` conversion (candidate).* Converting a binary32 value to BF16, `VCVT` performs the IEEE 754 conversion to
> a format with binary32's exponent range and 8 significand bits:
> - it rounds to nearest, ties to even;
> - the sign is kept, zeros included;
> - a value whose rounding exceeds the largest finite BF16 gives an infinity of its sign;
> - subnormal results are kept;
> - a NaN gives a NaN (D-3).
>
> This applies to every `VCVT` with a BF16 result: `bf16.inplace`, and into INP or WGT.

| Aspect | Assessment |
|---|---|
| Compatibility, FlashAttention | fixes P_bf16 (r0 OSV-6) |
| Compatibility outside FlashAttention | `VCVT` is the device-computed-operand path for every kernel: MoE (SwiGLU output to INP), MLA, KDA (state halves with `row0`). All gain a fixed rounding. No encoding change |
| Implementations | an implementation that truncates or saturates becomes non-conformant. Static evidence: both targets use the bias-and-carry RNE [T]. NaN handling differs: TCTA keeps the payload, while the RTL emits `0x7fc0` [T]. So the payload must stay D-3 |
| Not covered | `STORE.2D` conversion to BF16 on egress (its rounding is also unstated: a separate question, recorded here and not decided); LOAD dequant (already RNE, §9) |
| Class if adopted | **newly established; restricts implementations; not editorial** |

### 3.3 Recommendation

Keep NC-7 and NC-8 as **profile requirements** for now. Take them up as ISA errata only after all of these:
1. the architecture owner accepts FAD-5 and FAD-6, so r0, or r1, is in force;
2. the RTL owner provides RF-7 evidence;
3. the owners of the KDA, MoE and MLA kernels confirm that nothing relies on another rounding;
4. the ISA owner decides that binding every implementation, not only profiles, is intended. FAD-11 makes this
   optional.

The FlashAttention package (E10–E12) does not depend on them.

## 4. Findings for r1 (to the architecture owner)

| # | Finding | Severity | Requested |
|---|---|---|---|
| F-1 | FAD-8's "all binary32 inputs" is consistent with E10, as a value rule. It should not be read as an accuracy statement | wording | none, or a one-line note |
| F-2 | §2 Q4's observation supports E10 reference choice R1 | information | — |
| **F-3** | **§4.3 item 3 and NPF-9: the bound l ≤ 128·n·(1 + e) omits the rescale.** When the maximum changes, α = exp2(m − m_new) may be up to 1 + e, so the deviations compound. The sound bound is of order 128·(1 + e)·((1 + e)ⁿ − 1)/e, before rounding factors (1 + 2⁻²⁴)^k. The VRCP domain [1, 128·n·(1 + e)] of NPF-9 inherits the error. **Finiteness of `l` (OSV-9) needs a premise relating e and the maximum n.** Positivity (l ≥ 1) is unaffected | **substantive** | restate the bound, and state the premise |
| F-4 | "e, the profile's exp2 upper deviation over [−127, 0]" is not defined as relative or absolute. For a function profile e is finite (a finite domain). For a bound profile it must be stated | wording | define e |
| F-5 | NPF-8 "subnormal-output handling in (−127, −126) named": for the BF16 input −126.5 the ISA A2 bound applies, so a profile may not choose freely there | minor | note it |
| F-6 | §4.5 records the max-tie comments disagreeing, and canonical against kept NaN. That supports E10 D-3 staying open and RF-6 | information | — |
| F-7 | NPF-10 leaves the `VMAX` tie to the profile. If E10 Z1 is accepted, the field is fixed by the ISA | coordination | adjust NPF-10 after E10 |

## 5. Positive and finite row-sum premises (coordination)

r0 §4.3 establishes l ≥ 1 from premises C1–C7 (E10 §5), of which only C1, C3 (positivity) and C6 are ISA.
- **Positivity** is therefore an architecture-contract property, under the OSV-4 runtime preconditions.
- **Finiteness** additionally needs F-3's premise.

Neither follows from "exp2(0) exact, outputs non-negative, cutoff to +0" alone. Those cover C3 (as contract), C4
and the cutoff case. They do not cover:
- the subtraction (C2);
- the reduction's monotonicity (C5);
- the selection of the maximum (C6);
- the runtime preconditions (C7);
- an upper bound (C8).
