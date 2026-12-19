# NC-1 to NC-10: clause-by-clause decision record, and contradiction register proposal

**Status.** This is a record of the dispositions given in the "FlashAttention Numerical Interface Acceptance and
Clarification Release", together with the proposed wording that implements them.

**This is not blanket approval of normative wording.** The wording in `proposed-E10-sfu.md` and
`proposed-E11-s1d9.md` is submitted for review and is not applied.

## 0. Accepted, within its reported scope

`../fa-numerical-interface-assessment.md` (`1c687d6`) is accepted as documentation only.

Recorded at that submission, and not repeated:
- 142 tests passed;
- `generated/aix_isa_pkg.sv` and `aix_isa.h` are byte-identical to main.

Corrections to that assessment are listed in §4. The original text is kept unchanged.

## 1. Categories

| Code | Category |
|---|---|
| **F** | Existing normative fact (v0.1.0-E9) |
| **C** | Proposed normative clarification (ISA owner), subject to wording review |
| **P** | Numerical-profile decision (architecture owner). The ISA owner does not decide it |
| **R** | RTL feasibility requirement: evidence needed before acceptance. It is not a source of semantics |
| **O** | Unresolved owner decision (a choice still open in the wording) |

## 2. Dispositions

| # | Subject | Disposition given | Existing fact (F) | Proposed clarification (C) | Profile (P) | RTL (R) | Open choices (O) | Wording |
|---|---|---|---|---|---|---|---|---|
| NC-1 | SFU bound: scope and metric | direction approved (with M-8) | §9 bound over the BF16 input domain | BF16 input domain, reference value (RNE, measurement only), unit, guarantee; no accuracy outside the domain; no binary32 extension | any binary32 property (AP-4), profile-level only | RF-2 | metric A1 or A2 (A2 recommended) | E10 §2 |
| NC-2 | M-8 and the cutoff zero | resolution direction approved | cutoff ≤ −127; no NaN for −∞ | the cutoff is kept and excluded from the guarantee; result +0; `VEXP2` only, not `VRCP` | — | RF-1 | — | E10 §2 |
| NC-3 | `VEXP2`/`VRCP` special values | approved in principle | −∞ → 0 (`VEXP2`) | the §9.1 table | — | RF-3 | each table row | E10 §2 (§9.1) |
| NC-4 | Fused subtraction | approved in principle | `exp2(t − vec[r])`, mathematical only | SFU input = the `VSUB` result; cutoff and guarantee apply to it | the rounding of `VSUB` (AP-1) | RF-4 | — | E10 §3 |
| NC-5 | `VEXP2.SUM` row sum | structure: clarification; order: **architecture owner** | "fuses `VROWSUM`" | sums the values written to `t`; `dst` per E11 §6.6; binary32 | order and rounding of the additions (AP-3) | RF-5 | AP-3 text | E10 §3, §4 |
| NC-6 | Maximum | approved in principle | non-NaN max (reading); `VROWMAX` +0 > −0 (E6) | NaN rule; `VMAX` ±0 tie as an explicit ruling | — | RF-6 | N1/N2 (NaN); Z1/Z2 (`VMAX` tie) | E10 §3 |
| NC-7 | VEC elementwise rounding | **architecture owner** | none: §5.3 describes the operations only, §2.3 defines the f32 type only | none (the ISA owner does not draft it) | AP-1 | RF-7 | — | `owner-requests.md` §1 |
| NC-8 | `VCVT` BF16 rounding | **architecture owner** | "the BF16 rounding" (§6.3), mode unstated | none. Dequant RNE (§4, §9) is **not** extended | AP-2 | RF-7 | — | `owner-requests.md` §1 |
| NC-9 | `MMA.T` | approved in principle | domains; "read transposed"; no `wide`/`row0` (§12) | index meaning when T_K = T_N; T_K ≠ T_N stated as unspecified | — | — | — | E11 §5 |
| NC-10 | Full-tile closure | direction approved | §2.1, §6.2, `row0` (§5.4), in-place `VCVT` (§6.3), `VNEG` (E9) | full tiles, per-row vectors, OD-3, minimum TS-2/TS-3 | — | RF-9 | — | E11 §1–§4 |
| TS-1 | `P-ready` clearing | exact disposition requested | set by in-place `VCVT`; required by MMA A-from-ACC | Option A (any other write clears; reads do not) or B | — | RF-8 | A or B | E11 §3 |

## 3. Contradiction register proposal

The table extends the register of `docs/review/E9-decision-record.md` §2. It goes into main only with the reviewed
merge. **M-8 stays in the register after resolution, with its original clauses** (`proposed-E10-sfu.md` §1).

| # | Mismatch | Clauses | State |
|---|---|---|---|
| M-1 | `STORE.IDX` `row_bytes` (§5.2) against `cols_valid` (§12) | §5.2, §12 | open (S1-D10) |
| M-2 | `SEND` `dst_tref`, `nbytes_valid` against `chip`, `tag` | §5.5, §12 | open |
| M-3 | `RECV.ANY` writes `r`; the encoding has no register field | §5.5, §12 | open |
| M-4 | `VMASK` band width from `vec`, against the `width`, `q_off`, `k_off` fields | §5.3, §12 | open |
| M-5 | `BAD_OPCODE` is not in §10 | §10, E6 | open |
| M-6 | block-scaled `LOAD.IDX` scales: in the row, against a separate grid | §6.1, §4, E6 | open |
| M-7 | `VTOPK` `src ∈ ACC` against VEC router-score row tiles (a question) | §5.3, §2.2 | open |
| **M-8** | `VEXP2` must return exactly 0 for inputs ≤ −127, while for BF16 inputs in (−134, −127] the 2-ulp guarantee requires a non-zero subnormal (2⁻¹²⁷ at −127, 64 × 2⁻¹³³ from 0) | §9 against §9 | **accepted as a genuine contradiction; resolution proposed (E10), pending wording review** |

## 4. Corrections to the accepted assessment (`1c687d6`)

The original text is preserved. These corrections supersede it where they apply.

| # | Assessment text | Correction |
|---|---|---|
| A-1 | N-3: "The guarantee that `l > 0` … holds only under the reading 'the bound applies to the difference'", followed by three conditions | Incomplete. The conditions omitted that every other term is non-negative (C4, not established for binary32 inputs) and that the reduction is monotone (C5, AP-3). `l > 0` is **not** claimed. See `proposed-E10-sfu.md` §5 |
| A-2 | NC-6 listed "`maximum` (… −0 < +0, consistent with E6's tie rule)" as a candidate for both instructions | The `VMAX` tie is a separate explicit ruling (Z1/Z2). E6 does not imply it |
| A-3 | NC-1 recommended the reading "converted to BF16 (RNE)" | Kept as metric A2. The RNE there defines a measurement only. It is not the `VCVT` rounding and not an extension of the dequant rule |
| A-4 | N-6 / NC-7 "candidate binary32 RNE" | That is a candidate for the architecture owner (AP-1), not an ISA clarification. §5.3 does not establish it by describing `*=` |
| A-5 | §4 "Sign-of-zero note" | Stated more precisely in `owner-requests.md` §3: the exception is conditional on the reference realization |
