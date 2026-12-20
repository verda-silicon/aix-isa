# E16 (E-S1D9) integration record

| Item | Value |
|---|---|
| Main | **`46b8ceefdca73dd6294efae8153d6ae19cf47aff`** = v0.1.0-E16. A `--no-ff` merge of `isa-s1/e16-candidate` `f21319d` (C2+2) onto `d9b7f86`; the tree equals C2+2 |
| Spec | blob `8511158d3c6287a45750115bd073a7ae82b695f3`, SHA-256 `43f139fd…e445`. The E14 span (`f8949df2…4987`), the E5 row and the E15 §9 bullet are byte-identical |
| Metadata | `isa_semantics.json` blob `34324811…`, SHA-256 `4b1e1ebd…948e`. Draft export SHA-256 `d4cb82d4…8b8f`. Schema 0.2.0 unchanged |
| Encoding | version 1, `ISA_VERSION` 0.1.0, `isa_encoding.json` blob `aab12627…`; the SV and C views unchanged |
| Validation | revision 2b: EV-1R to EV-4R each met (`validation/README.md` §R2). Revision 1: the EV-2 failure is kept; its EV-3 and EV-4 do not count |
| Owner approvals | ES-4 (§5.3 `VNEG` row); the R2-1 test correction; ERV16-1 in the restricted consumer scope; PA1-I (`E16-candidate.md` §7) |

## 1. Grant dispositions (each checked individually: `E16-candidate.md` §4 and §7.4)

| Grant | Disposition at `46b8cee` | Applied basis |
|---|---|---|
| PA-1 | **retired** | §6.6 (bullets 1, 2, 4); §2.1 definitions and item 1; §5.3 (E10) for `VEXP2`/`VRCP`; **PA1-I** for clause (v) of `VSUB`/`VMUL`/`VADD`/`VMAX` only |
| PA-2 (a), (b) | **retired** | §2.1 items 1 and 2 |
| PA-2 (c) | **retired** | §2.1 item 4, with its parenthetical "(and `acc` full if `accumulate = 1`)" as the condition on `acc` |
| PA-3 | **retired** | §5.4 `MMA.T` (erratum E16), T_K = T_N |
| PA-4 | **still declined** | the fused forms stay deferred (E10) |
| PA-5 | **superseded** by E10 §5.3 (unchanged) | — |
| PZ-1 | **provisional**, unchanged | G-4 is not resolved |

**PA1-I, as recorded.**
- **The reading.** For an otherwise legal `VSUB`, `VMUL`, `VADD` or `VMAX` whose in-place operand is an established
  2-D VEC per-row vector with valid region `(M, 1)`, the row-broadcast elementwise operation applies at `(r, 0)` for
  each valid row, using its legal per-row source or immediate operand, and the valid region stays `(M, 1)`.
- **What it covers.** The bounded PA-1 workload, with its original operand and shape restrictions.
- **What it does not establish.** General partial tiles, additional aliasing permissions, rounding rules or arbitrary
  written extents.

## 2. Applicability limits

| # | Limit |
|---|---|
| EA-1 | The 19 `P-ready` facts (XP-3: 16 reads; XP-4: 3 `MMA` accumulators) and the `VCVT dst` case `inplace = true` (XP-5) are **machine-unresolved**: no value, no permission. The semantics are in GR-11 to GR-13, GR-4 (narrowed) and the described constraints `acc-p-ready` and `inplace-p-ready`. See `consumer-applicability.md`, CA-1 to CA-7 |
| EA-2 | `P-ready = set` may be relied on only for a legal ACC in-place `VCVT` with `dst = src`, as established by the consumer's own verified reasoning. If identity is unknown or the tiles differ, conclude nothing. The `dst ≠ src` form (OQ-2) is unsupported; no legality is stated for it |
| EA-3 | Valid-region and §6.6 statements hold only for full tiles and per-row vectors. They are carried as described constraints; the `valid_region` facts stay TS-2 / TS-3. Partial tiles, zero extents, addressing (G-4), `wide` (beyond named slots), `row0`, masks, T_K ≠ T_N and row-tile roles stay open |
| EA-4 | Known minors, not fixed: ERV16-3 (the TS-3 note omits T_K = T_N for `MMA.T`) and ERV16-4 ("n-zero-zero-work applies" in `full-tile-closure` means where E11 applies) |
| EA-5 | No implementation's conformance is established. RTL and compiler conformance are their owners' to show |
