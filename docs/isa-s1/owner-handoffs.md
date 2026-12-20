# ISA-S1 — compiler, RTL, simulator and checker-owner handoffs

From `aix-isa`. Nothing here modifies another repository. Static readings at `aix-rtl` `462245c`, `tcta`
`701d777`, `aix-compiler` `a1e8172`.

## 1. Compiler owner (`aix-compiler`)

| # | Item | Detail |
|---|---|---|
| C-1 | Specification identity | Current revision **v0.1.0-E9** (main `6783f6a`), which includes E8 (`6931515`). Encoding version 1, `ISA_VERSION` 0.1.0, unchanged. Pre-E8 is `773075f`. |
| C-2 | Access-table changes (E9) | WGT ← VEC by `VCVT` only; ACC ← LOAD by `LOAD.IDX` only, `LOAD.2D`/`3D` into ACC illegal; STATE ← LOAD by `LOAD.2D`/`3D`; VEC ← COMM by `RECV`; COMM defined, not implemented in v1; v1 MMA reads VEC for masks only; `VNEG` ∈ ACC/VEC in place, IEEE negate, valid region unchanged; `VFILL` encoded-undocumented. `aixc/passes/lower.py` already matches C-2 for the opcodes it emits. **`aixc` emits `VFILL`** (`lower.py:59`, FA kernel fills of ACC and VEC): it relies on an instruction whose semantics are not specified. Proposal: `docs/isa-s1/vfill-clarification-proposal.md`. |
| C-3 | Transitive tile ordering | The E8 contract (§8.2, §8.6.3) admits tile accesses ordered through a chain of edges. The reference simulator and the RTL debug checker accept only a direct-edge `POP` (§3 below). The compiler **may** keep emitting direct tile synchronization as a temporary compatibility policy; that is compiler policy, not an ISA requirement. |
| C-4 | Draft metadata | `generated/draft/aix_isa_metadata.json` (schema 0.1.0, **draft, not frozen**), format and policy in `docs/isa-s1/s1c-metadata-and-schema.md`. Consume only `established` facts. Do not rely on its shape before S1-c acceptance. |
| C-5 | Explicitly unresolved fields | TS-1 `P-ready` clearing; TS-2 valid-region effect of most VEC ops and of `LOAD.IDX`; TS-3 MMA result valid region at row 0; TS-4 VEC kind requirements; OD-1 to OD-4 (`VGATE acc`, `VMASK acc`, `VEXP2.SUM dst`, `RECV.ANY dst`); G-4 `row0`/`col0` and `LOAD.3D` addressing; AT-7 `VFILL`. Contradictions: M-1 `STORE.IDX` row width; M-2 `SEND`; M-3 `RECV.ANY`; M-4 `VMASK` width; M-5 `BAD_OPCODE`; M-6 block-scaled `LOAD.IDX` scales; Q-1 `LOAD.IDX` → ACC qualifier. |
| C-6 | Planned native codec | C++17, header-only, no dependencies, `Result<T>` and pointer/length views (plan §2). Python `aix_isa.encode` remains the authority; M0's `aix-encode` path stays valid. |
| C-8 | FlashAttention numerical interface (`973888d`). **Superseded by `fa-clarification/owner-requests.md` §3 (revision 2)** | `docs/isa-s1/fa-numerical-interface-assessment.md` §6. §9 gives no SFU bound for any binary32 SFU input in the M2-B-0 chain. Fused-subtraction, fused-sum, VEC rounding and `VCVT` rounding are assumptions, not §5.3 facts. `VEXP2.SUM dst` has no domain (OD-3). X-3 is confirmed. |
| C-9 | M2-B P1 (`0fcf7c5`) | **`fa-clarification/p1-isa-dependency-dispositions.md`**: dispositions D-P1-1 to D-P1-14; proposed provisional authorization PA-1 to PA-3 (PA-2 extended to the PV `MMA` closure), for the ISA owner to grant; PA-4 declined; `LOAD.2D row0` (G-4) not authorized, per-block descriptors the established alternative. Supersedes `owner-requests.md` §3 item 10 on K-3 |
| C-10 | Provisional authorization (semantic errata closure) | **`closure/p1-provisional-authorization.md`**: PA-1, PA-2 (PV `MMA` extension), PA-3, PA-5 granted for the bounded stream; PA-4 declined; non-zero `row0`/`col0` not authorized, per-K/V-block descriptors handed off; A0 needs none |
| C-11 | Pinned authorization (errata application) | **`application/pinned-authorization-record.md`**: PA-1, PA-2 (PV extension), PA-3, PA-5 confirmed against `online_softmax_v1-r1.1` (`3aa8d1ba`); PZ-1: zero `row0`/`col0` add no offset, bounded stream only; non-zero offsets and the rest of G-4 open; TIE-2 reasoning of D-P1-3 withdrawn |
| C-12 | Authorization labels in `aix-arch` docs/155, docs/156 | **`application/reconciliation-docs153-docs155.md` §3**: XOM-10 "E11" is the S1-D9 package (E-S1D9), not the applied K-3 E11; PA lapse is at merge to main or rejection; PA-1, PA-2, PA-3, PA-5 and PZ-1 in force; RCN-1 asks re-confirmation of the E-RR 10.4 narrowing |
| C-13 | **E13 integration (current)** | **Main `01f24a3` is v0.1.0-E13** (E10, E11 = K-3, E12 = `VFILL`, E13). Encoding version 1, `ISA_VERSION` 0.1.0 unchanged; encoding and views byte-identical. **PA-5 is superseded by E10 §5.3**; PA-1, PA-2 (incl. (c)), PA-3 and PZ-1 stay provisional with their own gates (E-S1D9, G-4); PA-4 still declined. Draft metadata v0.1.0-E13 under schema 0.2.0, not a compiler basis. Supersedes C-1 and C-4 where they differ: **`release-prep/compiler-handoff-after-e13.md`** |
| C-14 | **E14 applied (current)** | **Main `153e077` is v0.1.0-E14** (E14 = E-RR, §10.1 to §10.5; branch `isa-s1/e-rr-candidate` `040802f` `release-prep/e-rr/integration-record.md`). The encoding version (1), `ISA_VERSION` (0.1.0), the encoding and the views are unchanged, so the compiler needs no encoding re-pin. E14 changes no instruction semantics a compiler uses. PA-1 to PA-3 and PZ-1 keep their gates; E14 discharges none of them. |
| C-15 | **E15 applied (current); E-S1D9 not applied** | **Main `d9b7f86` is v0.1.0-E15** (W-F1, an informative correction of E5). No `MMA` result, encoding or metadata semantics changed; encoding version 1 / `ISA_VERSION` 0.1.0; no re-pin. Do not cite E5's superseded E1-relative bound. PA-1 to PA-3 and PZ-1 are unchanged: E-S1D9 is stopped at a local schema blocker (`isa-s1/e15-candidate` `fc509b1`) and will be E16 or later. Record: `isa-s1/wf1-e5-correction` `docs/isa-s1/release-prep/wf1/integration-record.md` WA-1 to WA-6. |
| C-16 | **`fixed48` window ruling (interpretation; no erratum)** | `numerics/fixed48-window-ruling.md` FW-1 to FW-4 at main `d9b7f86`: "48-bit" is the width of each per-level accumulator, which cannot overflow for K ≤ 128; the combined value is exact (up to 57 bits signed) and rounded once. No compiler action; numerics stay §9, E1, E5, E6. Separately: the W-F1 reviewer's ~108,000 exact-arithmetic cases are accounted for in `isa-s1/wf1-e5-correction` `84a3a8f` `release-prep/wf1/review-evidence/README.md` as review evidence, not qualification evidence |
| C-7 | Not in `aix-isa` | MLIR dialects, interfaces, op granularity, transformation and allocation policy remain the compiler's. The export contains no MLIR construct and none will be generated here. |

## 2. RTL owner (`aix-rtl`)

| # | Item | Detail |
|---|---|---|
| R-1 | E9 versus the client sets | `SP_WRITERS` gives the VEC write client INP, WGT, ACC, VEC, STATE and the LOAD client ACC for all forms (`aix_pkg.sv:119–125`). Architecturally WGT ← VEC is `VCVT` only and ACC ← LOAD is `LOAD.IDX` only. Request: state whether the v1 core refuses `LOAD.2D` → ACC and non-`VCVT` VEC writes to WGT (for example `VFILL WGT`), and if not, whether it should. E9 does not treat the client set as permission. |
| R-2 | E7 reading | E7 now means (scratchpad, queue) permissions; the 12 + 12 client pairs are an implementation fact, not an ISA invariant. |
| R-3 | `VNEG`, `VFILL` evidence | the static readings in `E9-decision-record.md` §1 and the VFILL proposal §2. Confirm or correct. |
| R-4 | S1-d correspondence | when S1-d exists, compare `ARCH_READS` / `ARCH_WRITES` with the client sets. No consumption required. Table equality is not execution conformance. |
| R-5 | E-RR candidate (G-1b) | `release-prep/E-RR-candidate.md`: after any hardware fault, `TOKEN_TIMEOUT` included, the architectural stop and the status persist until reset. No change of an internal counter and no `start` before reset clears them or permits new dispatch, issue, `PUSH`/`POP` retirement or a successful `FINISH`. Draining work issued before the fault stays separate (10.4). **How the halt is held is an RTL design obligation; no internal signal is made normative** (`aix-arch` `docs/161` RRH-2: latched by the fault, not derived from the counter). Candidate only: not applied, not merged; no RTL conformance claimed |
| R-6 | **E14 applied; G-1b disposed** | Pin: main `153e077`, spec blob `1fc3bf85…`, span SHA-256 `f8949df2…4987`. The G-1b ruling and RH-1 to RH-5 are in `isa-s1/e-rr-candidate` `040802f` `release-prep/e-rr/integration-record.md` §2 and §3. Persistent architectural stop until reset; draining and the return of a pre-fault fetch are separate (a returned word is neither dispatched nor executed, nor observable after reset). No RTL signal is normative. FL-1 and reset-implementation conformance remain separate RTL qualification. No RTL conformance claimed. |
| R-7 | **NF-1 ruling (NF-R1)** | Applies at main `153e077`, §9 and §9.1 (E10, unchanged since `6371210`). E10's guarantee applies to `VRCP(±2¹²⁷)`: ref = ±2⁻¹²⁷, ulp 2⁻¹³³, bound 2 ulp. There is no cutoff or §9.1 exception. A ±0 result would violate it. Predicted RTL non-conformance, pending targeted execution evidence. The repair is the RTL owner's. No ISA change. Full clauses: `isa-s1/followups-after-e14` `docs/isa-s1/followups/nf-1-vrcp-disposition.md` §5. |
| R-8 | **E14 accepted; FL-1 may start** | The owner accepted main `153e077` (v0.1.0-E14), VR-1 to VR-4 and the G-1b ruling. No further joint-review gate stands before the RTL owner's previously authorized FL-1 campaign. H-4 was closed by an owner conditional authorization based on r7, not by an Architecture confirmation. |
| R-9 | **E15 (W-F1) applied** | Pin: main `d9b7f86`, spec blob `be29da4c…`. W-F1 is confirmed; E5's informative bound is superseded. The §9 bullet gives the truncation bound on the pre-conversion sum, the conversion rounding and the exclusions as informative derivations, not requirements. RTL bit-exactness is recorded as an implementation claim. AD-3/Q-5 qualification, W-8 and NF-1 (R-7) stay the RTL owner's. WA-1 to WA-6 in `isa-s1/wf1-e5-correction` `docs/isa-s1/release-prep/wf1/integration-record.md`. |
| R-10 | **`fixed48` window ruling (interpretation; no erratum; accepted by the project owner 2026-12-20)** | `numerics/fixed48-window-ruling.md` at main `d9b7f86` (E5, E6 authority; no implementation consulted). FW-1: `acc0`, `acc1` are exact level sums, \|acc0\| ≤ 65025·2^31 < 2^47, \|acc1\| < 2^46; no wrap or saturation is defined or can occur. FW-2: `acc0·2^9 + acc1` is not limited to 48 bits (< 2^56) and is rounded once; a 48-bit combined value or a double rounding does not implement E5 (witness in §3). FW-3: only E5's operand truncation discards bits. FW-4: any bit-exact datapath. Checking the RTL datapath against FW-1 to FW-4 is the RTL owner's; no conformance claim is made. Open, not decided: FW-N1 (signed truncation), FW-N2 (sign of a zero result), FW-N3 (block maxima). The ~108,000 W-F1 reviewer cases (`84a3a8f`) are review evidence only. Do not apply the 48-bit limit to the combined value; this is not RTL numerical qualification |
| R-5 | Unchanged E8 items | directed DRAM RAW / WAR / WAW / transitive vectors; attached-memory visibility requirement; unit completion confirmation (`docs/review/E8-owner-handoffs.md` R-1 to R-6). |
| R-7 | SFU / VEC numerics evidence (now RF-1 to RF-10 in `fa-clarification/owner-requests.md` §2, revision 2) | Feasibility confirmations for NC-2, NC-3, NC-4, NC-6, NC-7, NC-8 (`fa-numerical-interface-assessment.md` §6). These are evidence, not a source of semantics. |
| R-6 | X-8 | running the corpus streams through the RTL harness is the RTL owner's obligation. |
| R-8 | K-3: `MMA` with N = 0 (`aix-rtl` `0641809`; closure release `f2f5f2a` read) | **Repair gate released and in effect: `k3-rtl-handoff.md` (RQ-1 to RQ-7 with RQ-2a ordering classification and RQ-4a `P-ready` preserved; repair obligation bounded to established forms; static note on R-A's metadata write); wording `k3-mma-n0-clarification.md` revision 2.** Reset and recovery (R-2, R-4): `reset-recovery-coordination.md`; proposed erratum `closure/reset-recovery-erratum-proposal.md`. B-1 and C-10: `closure/checker-handoff-b1-c10.md`. Earlier: standalone disposition `k3-mma-n0-disposition.md` (unspecified; clarification proposed; repair requirements RQ-1 to RQ-5; architecture decisions D-K1 to D-K4). Earlier text: `fa-clarification/proposed-E12-mma-empty-product.md`. N = 0 is not prohibited, and is proposed legal with zero-work semantics. K3-1 violates §5.4 for the following `MMA`. Requests RF-11 to RF-13 are in `fa-clarification/owner-requests.md` §2. |

## 3. Checker owners: transitive tile ordering (simulator and RTL debug checker)

**Contract (unchanged, normative):** a tile read or overwrite is legal when the conflicting access
happens-before it by queue order and matched tokens, transitively (§8.2 obligations 1 and 2, §8.6.3).

**Existing restriction, recorded as an implementation compatibility limitation:**

| Checker | Rule implemented | Source |
|---|---|---|
| TCTA functional model | read: legal only if `last_pop_t[(writer, reader)] ≥ write_t`; write: legal only if, for every other reader, `last_pop_t[(reader, writer)] ≥ read_t`, and the edge must exist | `tcta` `701d777` `sim/tcta/machine.py:271–293` |
| v1 RTL debug checker | the same, per slot, under `TOKEN_CHECK` | `aix-rtl` `462245c` `rtl/token_check.sv` header |

Consequence: a stream that orders a tile access only through a third queue (for example MMA writes ACC,
MMA → VEC token, VEC → STORE token, STORE reads ACC with no MMA → STORE pop) is conformant under §8.2 and
is reported `UNTOKENED_READ` by both checkers. There the direct edge MMA → STORE exists, so the compiler
can avoid the problem. Where no direct edge exists, the checkers reject **every** legal ordering: a
`SEND` that reads an INP or VEC tile which a later `LOAD` overwrites needs COMM → LOAD, which is not in
§8.1; the only legal orderings are transitive (COMM → MMA → LOAD, COMM → VEC → LOAD), and both checkers
report `UNTOKENED_WRITE` because the edge is absent (`machine.py:278`). COMM is not implemented in v1, so
no current stream hits this, but it shows the restriction is not only a matter of compiler style.

Request: replace the direct-edge test by happens-before, with the vector clocks already specified for
`UNORDERED_DRAM_ACCESS` (`docs/review/E8-owner-handoffs.md` S-1), so one mechanism serves tiles and DRAM.
Required tests: a tile RAW ordered only through a third queue (pass); the same stream with the chain
broken (fault); a `POP` immediately followed by a `PUSH` in the chain (pass); every existing negative
test unchanged. Until then, the restriction is a known incompatibility, and the compiler's direct-edge
policy (C-3) is the workaround.

## 4. Simulator owner

| # | Item |
|---|---|
| S-1 | §3 above (transitive tile checks). |
| S-2 | Future consumer of the metadata export: the effect and domain records could replace `cycle.py` `_access` and the per-handler domain checks. Only after schema acceptance. |
| S-3 | `VNEG` / `VFILL`: the model accepts `VFILL` into any scratchpad and `VNEG` on any `src`; E9 restricts `VNEG` to ACC/VEC; `VFILL` is pending. |
| S-4 | Unchanged E8 items: `UNORDERED_DRAM_ACCESS`, config-C token-timing assessment, reference-simulator location (`aix-sim` empty) — `docs/review/E8-owner-handoffs.md` S-1 to S-5. |

## 5. Architecture owner (`aix-arch`)

| # | Item | Detail |
|---|---|---|
| A-1 | Numerical-profile decisions raised by FlashAttention (now AP-1 to AP-6 in `fa-clarification/owner-requests.md` §1; r0 answers at `aix-arch` `1c709d64` reviewed in `fa-clarification/architecture-r0-review.md`) | NC-7 (VEC elementwise rounding), NC-8 (`VCVT` rounding), the order part of NC-5 (row-sum order), and any future binary32-input SFU bound (N-2). This is input to compiler X-7 / D-3. Nothing here changes Architecture A, B56/S24 or NPD-1..6. Source: `fa-numerical-interface-assessment.md`. |
| A-2 | **`fixed48` window interpretation (accepted by the project owner, 2026-12-20)** | `numerics/fixed48-window-ruling.md` at main `d9b7f86`, on E5 and E6 only: the 48-bit width applies to each per-level accumulator (`acc0`, `acc1`; \|acc0\| < 2^47 for K ≤ 128, consistent with E6); the combined value `acc0·2^9 + acc1` may need 57 bits signed and is not limited to 48 bits; it is rounded once. A specification interpretation, not RTL numerical qualification; no erratum and no numerical behaviour change. Open for Architecture, not decided here: FW-N1 (truncation of negative values: sign-magnitude toward zero, as "truncated toward zero" reads, versus an arithmetic shift), FW-N2 (sign of a zero `fixed48` result), FW-N3 (which block defines `ea_max`/`eb_max`) |
