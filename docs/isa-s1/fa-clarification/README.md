# FlashAttention numerical interface: clarification release submission

**Status: stopped for normative wording and owner-contract review.** Branch `isa-s1/implementation`; the starting
submission was `1c687d6`.

- Documentation and static assessment only.
- **Not merged to main.** S1-d and S1-e have not begun.
- **Unchanged in this release:**
  - `spec/aix-isa-v0.1.md`;
  - `python/aix_isa/data/*.json`, the schema and every Python module;
  - `generated/` (including `generated/draft/`);
  - encoders and numerical defaults.

## Submission index

| Requested item | Where |
|---|---|
| Versioned M-8 disposition proposal | `proposed-E10-sfu.md` §1–§2, §6–§7 |
| Exact proposed NC-1 to NC-10 wording | NC-1 to NC-6: `proposed-E10-sfu.md`; NC-9, NC-10: `proposed-E11-s1d9.md`; NC-7, NC-8 and the NC-5 order are left to the architecture owner (`owner-requests.md` §1) |
| Clause-by-clause NC decision record | `nc-decision-record.md` §2 |
| S1-D9 clarification package (OD-3, NC-10, TS-1, TS-2) | `proposed-E11-s1d9.md` |
| Updated contradiction register proposal (M-8 kept, original clauses kept) | `nc-decision-record.md` §3; `proposed-E10-sfu.md` §1 |
| Updated VFILL semantic proposal, with the exact golden subset | `../vfill-clarification-proposal.md` §6 |
| Architecture numerical-profile decision requests | `owner-requests.md` §1 (AP-1 to AP-6) |
| RTL feasibility handoffs | `owner-requests.md` §2 (RF-1 to RF-10) |
| Updated compiler handoff | `owner-requests.md` §3 |
| Corrections to the accepted assessment | `nc-decision-record.md` §4 |
| Remaining S1-c review obligations | below |
| Explicit normative-impact assessment | below; details in `proposed-E10-sfu.md` §6 and `proposed-E11-s1d9.md` §7 |

## Normative-impact assessment

| Proposal | Class | Normative effect if accepted | Binary / encoding | Owner gate |
|---|---|---|---|---|
| E10: M-8 | resolves a contradiction; **not editorial** | the cutoff is kept and excluded from the guarantee; the cutoff zero is +0 (new); a `VEXP2` returning −0 at x ≤ −127 becomes non-conformant | unchanged | ISA wording review |
| E10: NC-1 | clarification | BF16 input domain, reference value, unit and metric defined; **no bound for other binary32 inputs** | unchanged | ISA; metric A1 or A2 |
| E10: NC-3, NC-4, NC-6 | newly established (approved in principle) | special values; fused input = `VSUB` result; NaN rule for the maximum; `VMAX` tie as an explicit ruling | unchanged | ISA wording, choices N1/N2 and Z1/Z2; RTL RF-3, RF-4, RF-6 |
| E10: NC-5 structure | clarification | the row sum adds the values written to `t` | unchanged | ISA; order is AP-3 |
| E11: OD-3, NC-10, TS-1, minimum TS-2/TS-3, NC-9 | newly established, narrow | `VEXP2.SUM dst` domain; per-row vector location; valid regions for full tiles and per-row vectors; `P-ready` transitions; `MMA.T` meaning when T_K = T_N | unchanged | ISA wording; option A or B; RTL RF-8, RF-9 |
| VFILL revision 2 | newly established coverage (AT-7) | domain ACC/VEC; immediate written as bits; region; illegal forms as a diagnostic | unchanged; goldens unchanged | ISA decisions in §6.3; RTL RF-10 |
| AP-1 to AP-6 | numerical-profile decisions | none until the architecture owner decides | — | architecture |

**What stays as it is:**
- E10 and E11 change no instruction, opcode, field, token edge, encoding version (1), `ISA_VERSION` (0.1.0) or
  default.
- Every stream that encodes today encodes identically.
- Revisions v0.1.0-E9, -E8 and the pre-E8 text keep their meanings.
- Architecture A is normative; B56/S24 is experimental; NPD-1..6 are untouched.

**What changes for implementations:**
- **Possible new non-conformance**, if accepted: an implementation that differs on the cutoff sign, the special
  values, the maximum's NaN rule or tie, the per-row vector location, or the `P-ready` transitions.
- **No existing conformant program loses its meaning.** Each newly established rule covers a case that had no
  specified meaning before.

## Remaining S1-c review obligations (separate; this release does not accept S1-c)

| # | Obligation |
|---|---|
| S1-D7 | decide whether to tighten the Python decoder before S1-e |
| S1-D8 | authority of `isa_encoding.json` in scope; the spec's provenance sentence at merge |
| S1-D9 | now carried by `proposed-E11-s1d9.md` (wording review) |
| S1-D10 | rulings on M-1..M-6, Q-1, and now M-8 (`proposed-E10-sfu.md`) |
| S1-D11 | schema review before 1.0; the schema stays draft 0.1.0, not frozen |
| compatibility | the metadata source, schema, `generated/draft/aix_isa_metadata.json`, `tests/baseline/*` and the generated SV/C views are preserved unchanged. The public-compatibility obligations of `../s1c-metadata-and-schema.md` stand |
| follow-up after acceptance | E10 and E11 metadata updates through the S1-c route (`proposed-E10-sfu.md` §6, `proposed-E11-s1d9.md` §7), not before S1-c acceptance |
| S1-d, S1-e | not started |

## Execution ledger (this release)

| Action | Result |
|---|---|
| Reading at the pins | `aix-compiler` `973888d` (contract resolution, FA kernel, `lower.py`, goldens); `aix-rtl` `7ddd252` (`vec_unit.sv`, `sfu.sv`); `tcta` `701d777` |
| Static decode | the 12 goldens of `973888d`, copied to the session scratchpad with `git show` and decoded with this repository's `aix_isa.encoding.decode` under `python -I`. Result: 3 `VFILL`s in each of the 3 FA goldens and none elsewhere |
| Tests | **not re-run**: this release is documentation only, and no code, data or generated file changed. The last recorded result is 142 passed with generated files current (`1c687d6`) |
| Simulation, formal, synthesis, remote CI, installs | none. Every commit is `[skip ci]` |
