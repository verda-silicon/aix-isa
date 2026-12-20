# FlashAttention numerical interface: clarification release, revision 2 (final wording review)

**Status: stopped for final wording review.** Branch `isa-s1/implementation`. Revision 1 was `12555b5`.

- Documentation and static assessment only.
- **Not merged to main.** S1-d and S1-e have not begun.
- **Unchanged in this release:**
  - `spec/aix-isa-v0.1.md`;
  - `python/aix_isa/data/*.json`, the schema and every Python module;
  - `generated/` (including `generated/draft/`);
  - `tests/`;
  - encoders and numerical defaults.
- **No normative change is applied.** E10, E11 and E12 are proposals.

## Submission index

| Requested item | Where |
|---|---|
| Exact revised E10 wording (M-8, metric, special values, maximum, fused forms) | `proposed-E10-sfu.md` revision 2 (§0 changes, §2.1 metric review) |
| Exact revised E11 wording (OD-3, NC-10, `P-ready` rules 1–7, `MMA.T`) | `proposed-E11-s1d9.md` revision 2 |
| Option mapping (A2, N1, Z1, Option A) and remaining decisions | `option-mapping.md` |
| VFILL revision 3 | `../vfill-clarification-proposal.md` §7 |
| Updated normative-impact assessment | below; detail in E10 §6, E11 §7, E12 §6 |
| K-3 legality disposition | `proposed-E12-mma-empty-product.md` |
| Review of the architecture proposal `online_softmax_v1` r0 (`aix-arch` `1c709d64`; r1 not available); NC-7/NC-8 as candidate errata | `architecture-r0-review.md` |
| Updated owner handoffs | `owner-requests.md` revision 2; `../owner-handoffs.md` pointer |
| NC dispositions of this review; corrections A-6 to A-9 | `nc-decision-record.md` §5 |
| S1-c independent schema and migration review package (separate) | `../s1c-review-package.md` |
| **Later:** E11 amendment A-K1 (K-3 `P-ready` exception) | `proposed-E11-s1d9.md` §0, §3 rule 2 |
| **Later:** M2-B P1 dispositions (compiler `0fcf7c5`, architecture r1.1 `cbb0f476`); proposed PA-1 to PA-3 | `p1-isa-dependency-dispositions.md` |

## Normative-impact assessment (revision 2)

| Proposal | Class | Normative effect if accepted | Binary / encoding | Gate |
|---|---|---|---|---|
| E10: M-8 | **resolves a contradiction** | the cutoff is kept, applies to every SFU input ≤ −127, returns +0 (newly established), and is excluded from the guarantee | unchanged | D-1 |
| E10: NC-1 (A2) | clarification | BF16 input domain, reference, unit and metric defined; normal, subnormal, zero, overflow and exceptional cases stated; **no binary32 bound** | unchanged | D-1 (R1/R2) |
| E10: NC-3 | newly established | §9.1 special values. Overflow rows only on BF16 inputs (correction A-6) | unchanged | D-3; RF-3 |
| E10: NC-4, NC-5 structure | clarification | fused input = the `VSUB` result; the row sum adds the binary32 values written | unchanged | NC-5 order (D-4); RF-4, RF-5 |
| E10: NC-6 | newly established | N1 (NaN propagates); `VMAX` tie +0 (Z1, a new ruling) | unchanged | D-3; RF-6 |
| E11: OD-3, NC-10, NC-9 | newly established, narrow | `VEXP2.SUM dst` domain; per-row vectors `(M, 1)` at column 0; full-tile valid regions; `MMA.T` for T_K = T_N | unchanged | RF-9 |
| E11: TS-1 | newly established | `P-ready` set at in-place `VCVT` completion; cleared by every other destination write, **metadata-only included**; kept by reads; not specified after a fault | unchanged | RF-8 |
| E12: K-3 | **makes a non-prohibited form explicit**; prohibits nothing | `MMA` with N = 0 legal, with zero-work semantics; not an exception to any rule; empty loads are writes for §8.2/§8.4 | unchanged; E6 unchanged | D-6; RTL fix RF-11 |
| VFILL revision 3 | newly established coverage (AT-7) | tier 1 = the goldens' three forms, bits exact; row tiles, INT32 and zero extents outside the domain; no new fault code | unchanged; goldens unchanged | V-2, V-6, V-7; RF-10 |
| NC-7, NC-8 | **not proposed** as ISA text in this release | profile requirements of r0 (proposed). Candidate errata assessed: they would restrict implementations | — | D-5 |

**What stays as it is:**
- No instruction, opcode, field, token edge, fault code, encoding version (1), `ISA_VERSION` (0.1.0) or default
  changes.
- Every stream that encodes today encodes identically.
- v0.1.0-E9, -E8 and the pre-E8 text keep their meanings.
- Architecture A is normative; B56/S24 is experimental; NPD-1..6 are untouched.

**What changes for implementations, if accepted:**
- **Possible new non-conformance:**
  - the cutoff sign;
  - §9.1 special values;
  - NaN suppression in the maximum;
  - a `VMAX` tie other than +0;
  - per-row vector placement;
  - `P-ready` kept across a destination write;
  - an N = 0 `MMA` that disturbs a later instruction. The v1 RTL is affected (K-3), and under the
    legal-by-absence reading it already was.
- **No conformant program loses its meaning.** Each newly established rule covers a case that had no specified
  meaning before. E12 gives an existing, non-prohibited form an explicit basis.

**Kept distinct throughout:**

| Layer | Examples |
|---|---|
| ISA guarantee (proposed) | E10 A2, cutoff, §9.1, N1/Z1; E11 rules; E12 |
| Architecture-policy requirement (r0, proposed, not in force) | FAD-5 (NC-7), FAD-6 (NC-8), FAD-7 (NC-5 order), NPF-7 to NPF-13, OSV-4, l ≥ 1 (OSV-9) |
| Runtime precondition | OSV-4 |
| Target evidence | TCTA, `aix-rtl` readings marked [T] |
| Unresolved | D-1, D-3 to D-6, V-2, V-6, V-7; partial tiles, masks, `wide`, `row0`, T_K ≠ T_N, M = 0, TS-3 beyond full tiles; finiteness of `l` (F-3) |

## Remaining S1-c review obligations (separate; this release does not accept S1-c)

S1-D7, S1-D8, S1-D10 and S1-D11 are kept separate, with the review package in `../s1c-review-package.md`.
- S1-D9's content is in E11.
- Compatibility obligations are unchanged. The metadata source, schema, generated export, baselines and generated
  SV/C views are preserved unchanged.
- The metadata follow-ups of E10–E12 go through the S1-c route after S1-c acceptance.

## Execution ledger (this release)

| Action | Result |
|---|---|
| Reading at the pins (`git show`, no checkout, no modification) | `aix-arch` `1c709d64` (docs/145). `aix-rtl` `0641809` (`docs/rtl-e8/corrective-results.md`, `corrective-plan.md`, `results-item1.md`). `tcta` `701d777` (`machine.py` `_op_MMA`, `pready`). `aix-isa` spec at `6931515` and `6783f6a` (git diff of the K-3 clauses: none touched) |
| Remote read | `git ls-remote origin` in `aix-arch`, to check for r1: none. No fetch |
| Static computation | SHA-256 of the S1-c artifacts (`../s1c-review-package.md` §2). Short `python -I` reads of `isa_semantics.json` (MMA and LOAD.2D records, open items), with no write |
| Tests | **not re-run**: no code, data or generated file changed. The last recorded result is 142 passed with generated files current |
| Simulation, formal, synthesis, remote CI, installs | none. Every commit is `[skip ci]` |
