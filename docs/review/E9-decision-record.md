# Erratum E9 — access-table reconciliation: decision record (ISA-S1, stage S1-a)

Status: **accepted and applied** as specification revision **v0.1.0-E9**, on top of v0.1.0-E8
(`6931515`, which keeps its meaning). No instruction, opcode, field, token edge, encoding version or
`ISA_VERSION` changed; `python/` and `generated/` are untouched. Source of the dispositions: owner
decision S1-D2 on the ISA-S1 assessment (`7c246d7`, `docs/assessment/isa-s1-instruction-semantic-inventory.md` §2).

## 1. Dispositions as applied

| # | Owner decision | Kind | Clause basis | Specification change |
|---|---|---|---|---|
| AT-1 | VEC → WGT, `VCVT` only | clarified existing permission | §5.3 `VCVT` ("dst ∈ INP/WGT"); provenance line, v0.1.3 "ACC→WGT/INP move"; §15 KDA finding | §1 VEC row; §2.2 WGT "written by" |
| AT-2 | LOAD → ACC, `LOAD.IDX` only; `LOAD.2D`/`3D` → ACC stays illegal | clarified existing permission | §5.1 `LOAD.IDX` ("dst ∈ INP/WGT/ACC/VEC"; "an ACC/VEC destination keeps FP32"); provenance, v0.1.2 "f32 gathers into ACC" | §1 LOAD row; §2.2 ACC "written by" |
| AT-3 | STATE ← LOAD for `LOAD.2D`/`3D` | clarified existing permission | §1 (already listed); §5.1 `LOAD.2D` "dst ∈ INP/WGT/VEC/STATE" | §2.2 STATE "written by"; §1 LOAD row annotation |
| AT-4 | VEC ← COMM for `RECV` | clarified existing permission | §1 (already listed); §5.5 `RECV` "dst ∈ INP/WGT/VEC" | §2.2 VEC "written by" |
| AT-5 | COMM accesses defined, not implemented in v1 | clarified existing permission | §5.5; E6 (`SEND`/`RECV` are `BAD_OPCODE` until COMM exists) | notes under §1 and §2.2 tables |
| AT-6 | E7 distinguishes architectural permissions from physical mapping | clarification of E7 | E7 text; the assessment's finding that "12 + 12 pairs" counts RTL clients | amendment note on the E7 row; E9 row |
| AT-7 | `VNEG`: ACC/VEC in place | **newly established** | encoded opcode 16 (§12); domain by owner decision; *negate* is the IEEE 754 operation of that name | §5.3 row |
| AT-7 | `VFILL`: not yet normative | recorded as open | encoded opcode 27 (§12) | §5.3 row marking it encoded-undocumented |
| AT-8 | `row0`/`col0` exist; no addressing semantics invented | recorded as open | §12 field map | notes under §5.1, §5.2 |
| AT-9 | v1 MMA reads VEC for masks only | editorial | §5.4 (no scale operand; `MMA.MX` reserved, §13) | §1 MMA row; §2.2 VEC "read by" |
| — | §2.2 table split by a paragraph | editorial | — | table rejoined, paragraph moved after it |

**VNEG confirmation.** The approval was "subject to confirming the complete applicable numerical and
tile-state semantics". Confirmed and written: domain, in-place read-write, element operation (IEEE 754
negate: sign bit inverted, other bits unchanged, NaN and ±0 included, exact), valid region unchanged.
**Not confirmed and left open:** the effect on the `P-ready` attribute of an ACC tile, because v0.1 does
not state when `P-ready` is cleared by *any* write (open item TS-1, below). Evidence consistent with the
written text, used as evidence only: the v1 VEC unit inverts bit 31 (`aix-rtl` `462245c`
`vec_unit.sv:306`) and writes `pready = 0` on every VEC metadata write (`vec_unit.sv:376–383`); the TCTA
functional model negates in float32 over the valid region and keeps it (`tcta` `701d777`
`machine.py` `_op_VNEG`).

## 2. Open items recorded by E9 (not decided)

| # | Item | Where |
|---|---|---|
| TS-1 | When is `P-ready` cleared? §6.3 says when it is set and that A-from-ACC requires it; no clause says that a later write clears it. (The v1 RTL and TCTA clear it on every write; evidence only.) | general; affects every writer of ACC |
| Q-1 | Legal qualifier for `LOAD.IDX` into ACC: §4 lists no ACC destination, §5.1 permits ACC | §4 note |
| G-4 / AT-8 | addressing meaning of `row0`/`col0` on `LOAD.2D`/`3D`/`STORE.2D` | §5.1, §5.2 notes |
| AT-7 | `VFILL` operand domain, extent and state effects | §5.3; proposal in `docs/isa-s1/vfill-clarification-proposal.md` |

Found while preparing the S1-c records and **not** changed by E9, because no decision covers them:

| # | Prose / encoding mismatch | Clauses |
|---|---|---|
| M-1 | `STORE.IDX` operands list `row_bytes`; the encoding has `cols_valid` and no `row_bytes` | §5.2 vs §12, `FIELD_SPECS` |
| M-2 | `SEND` operands list `dst_tref`, `nbytes_valid`; the encoding has `chip`, `tag` | §5.5 vs §12 |
| M-3 | `RECV.ANY` writes register `r`; the encoding has no register field | §5.5 vs §12 |
| M-4 | `VMASK` "band width … come[s] from `vec`"; the encoding has a `width` field and `q_off`/`k_off` | §5.3 vs §12 |
| M-5 | `BAD_OPCODE` is used by E6 and the decoder but is not in the §10 fault table | §10 vs E6 |
| M-6 | §6.1 requires block-scaled `LOAD.IDX` formats to carry their scales in the row; E6 and §4 `f8.b32`/`f4.b32` place scales in a separate grid | §6.1 vs §4, E6 |
| M-7 | `VTOPK` `src ∈ ACC` while router scores are described as VEC row tiles (§2.2) | §5.3 vs §2.2 |

Each appears in the S1-c metadata as `contradictory` or `unresolved`, never as an established fact.

## 3. Compatibility

- Binary: unchanged. Every stream that encoded before encodes identically.
- Permissions: AT-1 to AT-5 change no legal stream; they make the summary tables agree with §5.
- AT-7 makes `VNEG` on ACC/VEC normative. A `VNEG` on another scratchpad was never specified and is
  now outside the domain.
- E7 (AT-6): an implementation is no longer described by a fixed count of physical pairs.
- Implementation conformance is not claimed: generated or documented tables do not show that the RTL or a
  simulator implements them.
