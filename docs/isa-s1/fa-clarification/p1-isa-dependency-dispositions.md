# M2-B P1: ISA dispositions of the E10/E11 dependencies, and the smallest provisional authorization

> **Later (semantic errata closure):** PA-1, PA-2 (with the PV `MMA` extension), PA-3 and PA-5 are granted as recorded
> in `../closure/p1-provisional-authorization.md`. PA-4 stays declined; G-4 stays unauthorized.

**Status. ISA-owner review for final wording and owner-contract review. Nothing here is applied to the
specification, and no authorization below is in force until the ISA owner grants it.** Documentation and static
reading only.

**Inputs, read with `git show`, not modified:**

| Input | Revision | Read |
|---|---|---|
| Compiler P1 entry assessment | `aix-compiler` `0fcf7c5` (`m2b/p1-entry-assessment`), `docs/m2b-p1-entry-assessment.md` | whole; §3 lowering map LM-0 to LM-14, §8 dependency matrix and PA-1 to PA-4, §10 blockers, §12 OD-C1 to OD-C8, §13 HO-2 |
| Architecture r1.1 | `aix-arch` `cbb0f476` (`arch/fa-online-softmax-v1-r1-1`), `docs/147` | whole; §8 PEG-A to PEG-C, §9 E10/E11 applicability, OHR-20 |
| Architecture r1 | the same revision, `docs/146` | as cited by `docs/147` |
| Normative ISA | v0.1.0-E9 (main `6783f6a`) | §5.1, §5.3, §5.4, §6.3, §8.6, E1, E6 |
| ISA proposals | this branch: E10 revision 2, E11 revision 2 with A-K1, VFILL revision 3, K-3 revision 2 | — |

**Revision skew.** The compiler reviewed `12555b5`. E11 §1, §2, §4 and §5 are "unchanged from revision 1", so its
PA-1 to PA-3 references remain valid against revision 2. E11 §3 (`P-ready`) and E10 changed in revision 2. The
compiler needs neither for the unfused stream (§2). Its pin is E8 (`6931515`); E9 changes none of the clauses used
here.

## 1. Short answer

- **Smallest authorization: three provisional authorizations, PA-1, PA-2 and PA-3** (§3). Each is a strict
  subset of proposed E11 text, bounded to the M2-B-0 stream, and lapses when E11 (or a replacement) is accepted or
  rejected.
- **PA-2 is extended by one item** the compiler did not list: the full-tile closure of the PV `MMA` (A from ACC).
  Without it, the valid region of O is TS-3, and `VSCALE_ACC` and `STORE.2D` of O have no specified region.
- **PA-4 (fused `VEXP2.SUM`) is not granted.** The unfused form is sufficient. The fused form waits for E10.
- **Nothing is granted for** E10 (cutoff, accuracy, maximum), `VCVT` rounding, VEC rounding, row-sum order or
  `P-ready`. Each is either already sufficient in E9 for this stream, or profile-level, or excluded by a runtime
  precondition.
- **One further dependency is found:** LM-0b uses `LOAD.2D` with `row0 = 128j`. `row0` addressing is
  unspecified (G-4). It is **not** authorized. An established alternative exists (§2, D-P1-9).
- **Alternative to PA-1 to PA-3:** accept E11 normatively. Recommended order: grant the PAs now, accept E11 on its
  own review.

## 2. Dispositions

**Columns.** "E9 sufficient?" asks whether the stream's use is specified by E9 alone. "ISA action for P1" is the
smallest ISA step the bounded stream needs.

| # | Dependency (compiler step) | E9 text | E9 sufficient? | Proposed text | ISA action for P1 | Disposition |
|---|---|---|---|---|---|---|
| D-P1-1 | **Explicit unfused `VSUB` / `VEXP2` / `VROWSUM`** (LM-5 to LM-8a; OD-C8) | §5.3: `VSUB src, vec` row broadcast; `VEXP2 t` in place; `VROWSUM dst, src` "per-row sum"; E1 names the reference reduction order | **partly.** The instructions and their order are specified. Missing: the meaning of `vec[r]` and of `dst` (OD-3), and the valid regions of the in-place results | E11 §1, §4 items 1–3, §6.6 | **PA-1, PA-2** | Unfused lowering is the ISA-preferred form for P1. It needs no E10 text: no fusion, so E10 C1 and the fused-row-sum text are not used. `VSUB` rounding is profile-level (NC-7 candidate, PGR-1). The `VROWSUM` association is profile-level (NPF-6, BWC-4); E1 is the reference order, not a guarantee the compiler relies on |
| D-P1-2 | Fused `VEXP2 t, vec` / `VEXP2.SUM` (LM-5 to LM-7 fused) | "optionally fuses `VSUB` … and `VROWSUM`"; rounding of the fused input unstated (X-5) | no | E10 §3 (C1, fused row sum) | **none: not authorized** | PA-4 is declined. Granting it would establish fused semantics for one workload ahead of E10 review. OD-C8's recommendation (unfused until E10 §3 is accepted) is the ISA position |
| D-P1-3 | **`VMAX` signed zero and NaN** (LM-3, LM-4; OD-C4) | `VROWMAX`: tie +0 over −0 (E6). `VMAX`: "max", tie unstated. NaN unstated for both | **yes for non-zero, non-NaN operands** (the selection is determined). The ±0 tie of `VMAX` is unspecified. NaN is excluded by RPC-3 | E10 §3: N1, Z1 | **none** | No authorization. OD-C4: lowering `arith.maximumf` to `VMAX` is legal. Until Z1 is accepted, m may differ from `maximumf` in a zero's sign on a ±0 tie; r1.1 TIE-2 shows l, P, O and the output are bit-identical within one realization pair. The compiler records this, as its OD-C4 recommendation already says. Z1 is **not** granted provisionally: m is architectural state, and the tie rule is E10's decision (r1.1 TIE-4 agrees). NaN behaviour is outside the domain (RPC-3); no N1 authorization is needed |
| D-P1-4 | **`VCVT` rounding** (LM-9) | §5.3, §6.3: "the BF16 rounding", mode unstated | the operation, `P-ready` and the 16-bit placement are specified. The rounding mode is not | NC-8, a candidate held at profile level (ISA D-5) | **none** | Profile-level (NPF-5, PGR-7, AP-2). No provisional ISA RNE statement. The source's `roundingmode = to_nearest_even` corresponds to the emitted `VCVT` only under a profile that states RNE; the compiler's claim is profile-level, as its §5 already says |
| D-P1-5 | **Full-tile closure** (every VEC step; LM-10, LM-11 for O) | §2.1, §6.2 partial; TS-2, TS-3 open | **no** | E11 §4 items 1, 2, 4 | **PA-2, extended** | Granted narrowly, for the exact operations of the stream (§3). **Extension:** the PV `MMA o, s, v` with full `s` (A from ACC, `P-ready`) and full `v` leaves `o` full. E11 §4 item 4 covers it; the compiler's PA-2 and PA-3 did not |
| D-P1-6 | **`P-ready` transitions** (LM-9 to LM-11) | §6.3: in-place `VCVT` marks `P-ready`; A from ACC requires it. §8.6.1: a tile attribute written is observable at completion. Clearing unstated (TS-1) | **yes.** The compiler rule (in-place `VCVT` is the last write of S before its PV `MMA`, ordered by the VEC→MMA token) needs only setting and observation, both in E9. It never relies on clearing | E11 §3 rules 1–7, with A-K1 | **none** | No authorization. The rule is conformant under E9, under E11 Option A (with A-K1) and under Option B. The K-3 exception (A-K1) does not touch the stream: it has no N = 0 `MMA` |
| D-P1-7 | **`MMA.T` semantics** (LM-1) | §5.4: "`b` is read transposed"; shapes for T_K ≠ T_N unstated | the transposition is stated; the index meaning is not written out | E11 §5 (NC-9) | **PA-3** | Granted for T_K = T_N = 128 only, as E11 §5 states it. The equal-shape restriction is kept: T_K ≠ T_N gets nothing. `MMA.T` has no `row0` and no `wide` |
| D-P1-8 | Per-row vector layout (LM-3, LM-4, LM-7, LM-8) | §2.2: "one value per ACC row" | no | E11 §1, §6.6 (OD-3) | **PA-1** | Granted narrowly: column 0, region `(64, 1)`, for the roles of the stream only |
| D-P1-9 | **K/V block addressing** (LM-0b: `LOAD.2D` with `row0 = 128j`) | §5.1: `row0` and `col0` of `LOAD.2D` exist; their addressing meaning is not specified (G-4) | **no** | none | **none: not authorized** | Not authorized, here or by inheritance from M1: a provisional G-4 ruling would be broader instruction semantics granted for one workload. **Established alternative:** address each K and V block by its own `region` (descriptor) with `row0 = col0 = 0`. `region` addressing is specified (§5.1). With n ≤ 8 this needs at most 16 block descriptors. Which to use is the compiler owner's decision |
| D-P1-10 | `VEXP2` / `VRCP` accuracy and cutoff (LM-6, LM-8a, LM-12) | §9: 2 ulp over BF16-domain inputs; cutoff "exactly 0" (M-8) | yes for emission | E10 §2 | **none** | Profile-level (NPF-7 to NPF-9, PGR-2, PGR-5). The lowering depends on no accuracy or cutoff value. M-8 stays for E10 |
| D-P1-11 | `VSCALE_ACC`, `VMUL imm`, `VADD`/`VMUL vec` rounding (LM-2, LM-8b, LM-8c, LM-13) | §5.3 operations; rounding unstated | yes for emission | NC-7, profile level | **none** | Profile-level (PGR-1, AP-1). The order of the two roundings in LM-8b is a source property fixed by one instruction per source op |
| D-P1-12 | Non-accumulating block-0 PV `MMA` (LM-10; OD-C2) | §5.4 `acc (+)= a × b`; E1: the previous value is added only when accumulating | yes | — | **none** | ISA-neutral. Whether zero-fill folding realizes OSV-5 block 0 is the architecture owner's confirmation (HO-1) |
| D-P1-13 | `VFILL` | encoded, undocumented (AT-7) | n/a | VFILL revision 3 | **none** | Not in the peeled stream. AT-7 stays an independent obligation (P1B-6a) |
| D-P1-14 | K-3 (`MMA` with N = 0) | unspecified (E9) | n/a | K-3 revision 2 | **none** | Not in the stream (N = 128). Kept independent |

## 3. Proposed provisional authorization (for the ISA owner to grant or decline)

> **ISA provisional authorization for the bounded M2-B-0 P1 stream (PA-1 to PA-3).**
>
> **Bound.** This authorization applies only to instruction streams that `aix-compiler` emits for the M2-B-0
> domain: one head, one 64-row Q tile, d = 128, K and V blocks of 128 rows, n ∈ {1, 2, 4, 8} static, full tiles,
> no mask, f32 output, the peeled source form, the unfused instruction selection, T_M = 64, T_K = T_N = 128,
> `row0 = 0` and `wide = 0` on every instruction that has them, and no `VFILL`. It applies to no other stream,
> workload, target description or tool.
>
> **PA-1, per-row vectors.** The `dst` of `VROWMAX` and `VROWSUM` is a 2-D VEC tile, and the value for row r,
> r < 64, is written at element `(r, 0)`; the resulting valid region is `(64, 1)`. The `vec` operand of `VSUB`,
> `VMUL`, `VADD`, `VMAX` and `VSCALE_ACC` is such a per-row vector, read at `(r, 0)`. When the in-place operand of
> `VSUB`, `VMUL`, `VADD`, `VMAX`, `VEXP2` or `VRCP` is itself a per-row vector, the operation applies to element
> `(r, 0)` of each row r < 64.
>
> **PA-2, full-tile closure.** With every operand full (a `[64, 128]` ACC tile, a `[128, 128]` WGT tile, a
> `[64, 128]` INP tile) or a per-row vector of 64 rows:
> - (a) `VMUL` (immediate or `vec`), `VSUB`, `VADD`, `VMAX`, `VEXP2`, `VRCP`, `VSCALE_ACC` (`wide = 0`) and
>   in-place `VCVT` leave the valid region of their in-place operand unchanged;
> - (b) `VCOPY dst, src` sets the valid region of `dst` to that of `src`;
> - (c) `MMA.T acc, a, b` (`accumulate = 0`) with `a` in INP, and `MMA acc, a, b` with `a` in ACC and `P-ready`,
>   `accumulate` 0 or 1 (`acc` full if 1), leave `acc` full, `[64, 128]`.
>
> **PA-3, `MMA.T` index meaning.** With T_K = T_N = 128, `MMA.T acc, a, b, accumulate = 0`, with `a` and `b` full,
> computes acc[i, j] = Σ_{k < 128} a[i, k] · b[j, k] for i < 64 and j < 128, with the numerics of `MMA` (§9, E1,
> E5, E6).
>
> **Not authorized:** fused `VEXP2 t, vec` and `VEXP2.SUM`; any `MMA.T` shape with T_K ≠ T_N; `row0`/`col0`
> addressing (G-4); partial tiles; masks; `wide`; `VFILL`; any `VMAX` ±0 or NaN rule; any rounding mode; any SFU
> accuracy; any `P-ready` clearing rule; `MMA` with N = 0.
>
> **Status and lapse.**
> - The authorization is provisional and is not ISA text. It changes no specification, encoding, metadata,
>   schema, generated file, simulator or numerical default.
> - It makes no implementation conformant and no target result a reference.
> - It lapses for each item when E11 (or its replacement) is accepted, which then governs, or is rejected. If the
>   accepted text differs from an item, the compiler re-pins and re-checks against the accepted text.
> - It is no precedent for any other workload.

**Each item is a subset of E11 revision 2:**

| PA item | E11 revision 2 text | Narrower in |
|---|---|---|
| PA-1 | §1, §6.6 | `VEXP2.SUM` omitted (unfused); rows fixed at 64; roles of the stream only |
| PA-2 (a), (b) | §4 items 1, 2 | listed operations only; `VNEG`, `VLOG2`, `VSIGMOID` omitted |
| PA-2 (c) | §4 item 4 | `MMA.T` non-accumulating with `a` in INP; `MMA` with `a` in ACC only; shapes fixed |
| PA-3 | §5 | shapes fixed; accumulate 0 |

## 4. Architecture r1.1 §9: ISA record (OHR-20)

The ISA owner records the applicability mapping of `docs/147` §9 as follows. No row changes an ISA proposal.

| r1.1 §9 row | ISA disposition |
|---|---|
| E10 C1 (fused input is the `VSUB` result) | noted; not used by P1 (D-P1-2) |
| E10 C2 (subtraction RNE) | agreed: profile requirement under ISA D-5, not ISA |
| E10 C3, A2 at ±0 ("exactly 1" is the contract's) | **agreed.** The ISA gives only a 2-ulp bound at BF16 inputs. It does not state E(±0) = 1 exactly, and E10 will not be read as stating it |
| E10 C4 (other terms ≥ +0, finite) | agreed: contract (PGR-2); §9 not extended |
| E10 C5 (monotone reduction) | agreed: contract (PGR-3); D-4 = AP-3 |
| E10 C6 (maximum is a selection) | agreed. "Over the summed columns" follows at ISA level only with E11 §6.6 and full-tile closure, or PA-1/PA-2 for P1 |
| E10 C7 (runtime preconditions) | agreed: not ISA |
| E10 C8, ISA F-3, F-4 | agreed: resolved in r1 by PGR-2's bound 1 |
| E10 cutoff +0 (M-8), F-1 | agreed: a value rule |
| E10 A2 at −126.5, F-5 (RXE-6) | agreed: a target claiming both must meet both; they are compatible |
| E10 N1, Z1, D-3 | agreed. N1 is outside the domain; Z1 fixes NPF-10's tie if accepted; no payload rule is requested. The ISA keeps the `VMAX` clarification (TIE-4) |
| E10 D-1 | agreed: an ISA measurement basis only |
| AP-6 (NPF-2 fixes RNE accumulate) | noted as answered by the architecture owner; no ISA change |
| E11 §6.6, NC-10, `(M, 1)` | agreed; PA-1/PA-2 for P1 |
| E11 `P-ready` rules 1–7 (Option A) | agreed: OSV-6 conformant. It stays conformant with amendment A-K1 (K-3 exception), which the stream does not exercise |
| E11 NC-9 | agreed; PA-3 for P1 |
| E12 (K-3) "not addressed in this round" | **updated:** E12 is superseded by the K-3 clarification revision 2 (`../k3-mma-n0-clarification.md`). Not used by M2-B-0 (N = 128). No architecture action is requested for P1 |
| ISA D-5 | agreed |

**PEG-A's ISA condition.** `docs/147` §8 makes "the ISA owner's release of its own gate" a condition of PEG-A. The
ISA gate for the bounded stream is released by **either** a grant of PA-1 to PA-3 **or** acceptance of the
corresponding E11 text. Nothing else is required from the ISA. The ISA release does not release PEG-A: P1B-1 (the
r1.1 freeze), P1B-3 and the compiler's own gates remain.

## 5. Handoffs

| # | To | Item |
|---|---|---|
| HP-1 | ISA owner | Grant or decline PA-1 to PA-3 as worded (§3). Confirm PA-4 declined and D-P1-9 (G-4) not authorized |
| HP-2 | compiler owner | Dispositions D-P1-1 to D-P1-14. Re-pin from `12555b5` to the accepted revision. Two items new to the assessment: the PA-2 (c) extension for the PV `MMA`, and D-P1-9 (`LOAD.2D row0` is G-4; per-block descriptors are the established alternative). OD-C4 and OD-C8 stand as the compiler recommends |
| HP-3 | architecture owner | §4 recorded (OHR-20). No ISA objection to RXD-1 to RXD-6. The reset/recovery coordination is separate (`../reset-recovery-coordination.md`) |

**Not done:** no specification application, no encoding, metadata, schema or generated-file change, nothing
executed. K-3, E10/E11, VFILL and S1-c stay separately reviewable.
