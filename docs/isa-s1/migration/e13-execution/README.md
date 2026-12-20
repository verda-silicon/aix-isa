# E9-to-E13 metadata migration: execution record and preregistration

**Status. Budget spent once. VB-1, VB-2 (165 passed) and VB-3 as preregistered; VB-4 FAILED (not executed as
preregistered: the author's shell error; no valid comparison; preserved). The owner accepted VB-1 to VB-3 in scope and
authorized one corrective VB-4-R, which **passed** (36 / 36; `vb4r-preregistration.md`, `validation/vb4r.log`).**
Integration to main follows (`integration-record.md`). Preregistered with amendment A1 after the non-author review (§6).
Nothing is merged; main stays `6783f6a`. Authorized by the owner in this round: execute migration plan
revision 2 (`../E9-to-E13-metadata-migration-plan.md`) on `isa-s1/implementation`, with INT-1, MIG-1, MIG-2, MIG-3
and the four-execution budget VB-1 to VB-4. Corrective S1-c acceptance: `../../s1c-review/corrective-acceptance-record.md`.
Prefix `MEX-` (migration execution), checked against every branch of the eight repositories.

Not in scope: E-S1D9 and E-RR (prepared separately, `../../release-prep/`), S1-b changes (SBF-1, SBF-2), schema
vocabulary changes, codec or encoding changes, S1-d, S1-e, compiler metadata adoption, merge to main, remote CI.
E10-R1 stays deferred. PA-1, PA-2, PA-3, PA-5 and PZ-1 stay provisional and bounded, and are not metadata facts.

## 1. Ancestry and artifact correspondence (checked before any edit)

Log: `validation/int1-preconditions.log`.

| # | Check | Result |
|---|---|---|
| MEX-1 | coordination revision `f4380312` is `origin/isa-s1/implementation` and an ancestor of the work | yes |
| MEX-2 | accepted corrective head `aaa21e95` is `origin/isa-s1/s1c-corrective-e9`; `64b5e7d`, `b549a50` and `3db37f9` are its ancestors | yes |
| MEX-3 | E10 `6371210`, E11 `fd9dd86`, E12 `ec0aca6`, E13 `d82792a` are ancestors of the implementation branch; the last "Specification revision" line is v0.1.0-E13 | yes |
| MEX-4 | merge base of the two branches is `64b5e7dc`; the implementation branch changed only `spec/aix-isa-v0.1.md` (and `docs/`) since then, the corrective branch only `python/`, `tests/`, `generated/draft/` and `docs/isa-s1/s1c-corrective/`; **no path in common** | yes |
| MEX-5 | at `aaa21e95` the accepted artifacts have their accepted hashes (`isa_semantics.json` `3339a6aa…`, schema `b8b841a5…`, draft `0baece55…`) and the encoding and views are `1db05dbf…`, `31bbb21b…`, `d11e6bb7…` | yes |
| MEX-6 | main and `origin/main` are `6783f6a0` | yes |

## 2. Commits made (none validated individually)

| Step | Commit | Content |
|---|---|---|
| acceptance | `320de49` | corrective acceptance record, S1-b follow-up, SRQ-1 (docs only) |
| INT-1 | `27232fe` | `git merge --no-ff aaa21e95`: no conflict. After the merge, every corrective file equals `aaa21e95` and the specification equals `f4380312` (blob comparison). Not validated |
| MIG-1 | `be21aff` | `isa_semantics.json` only, by `apply_migration.py` (asserts every baseline value it replaces and the baseline SHA-256); 53 edits logged in `applied-edits.tsv` |
| MIG-2 | `ee3dfe5` | `tests/test_s1c_semantics.py`, `tests/test_s1c_spec_consistency.py` (TC-1 to TC-4, TN-2 to TN-4) |
| records | this commit | this preregistration and `../../release-prep/` (docs only) |
| MIG-3 | after VB-1 | the regenerated draft export only, committed as produced |

### 2.1 Where the execution departs from the plan text (all fail-closed or editorial; for the reviewer)

| # | Plan | Executed | Reason |
|---|---|---|---|
| MEX-D1 | R2-5: `VEXP2` `t` extent `established` `operand-valid` | the same default, **plus a case** `when [{field: vec, present: true}]` `unresolved` TS-2 | R2-5's own reason is "fail closed for fused forms". `VEXP2 t, vec` is a fused form (§5.3: "optionally fuses `VSUB`"), and the E10 sentence "applied to each element of the valid region of `t`" is stated for the unfused row. TC-4 asserts the case |
| MEX-D2 | MG-V-1 changes `specification_revision` only | also the parenthetical of the top-level `description`: "corrective revision against v0.1.0-E9" → "…, migrated to v0.1.0-E13" | the description would otherwise contradict `specification_revision`. The consumer rules are unchanged |
| MEX-D3 | TN-3: "the only numerals allowed are clause references and the signed zeros" | the allowlist also admits identifiers that contain digits (`BF16`, `FP32`, `binary32`, `f4.r16`, `VEXP2`, `N1`, `Z1`), hyphenated item ids (`NPD-1`) and "IEEE 754" | existing baseline strings contain them (`VNEG`, `STORE.*`, `MMA*`, `VCVT`). Without them TN-3 fails on unchanged data. Any free-standing numeral, superscript digit, "ulp", "toleran" or "threshold" fails the test |
| MEX-D4 | MG-E12-9: "the 32-bit pattern of imm" | "the binary32 bit pattern of imm" | §5.3 row wording; keeps TN-3 free of a numeral |
| MEX-D5 | MG-E11-1 statement | E11 item 1's own scope sentence ("establishes nothing for `MMA.MASKED`, for a `row0` other than 0, for `wide = 1`, … beyond the case N = 0 of a form that is otherwise established"), prefixed "Conditional (E11):" | MQ-2: a conditional described fact only |
| MEX-D6 | MG-E10-3, MG-E10-4 statements | each adds "The sign, payload and quietness of a NaN result are not specified." | E10 (§16 row) states it; without it the statement could be read as specifying the NaN |
| MEX-D7 | MG-E12-3 domain note | begins "ACC: one slot." | E12 *Domain* |

Declared after the review (A1, MRV-4, MRV-5; no data change):

| # | Plan | Executed | Reason |
|---|---|---|---|
| MEX-D8 | MG-E12-11 statement | adds "(E12)" and "A dst in INP, WGT or STATE, or an extent beyond the tile shape, is illegal." | E12 *Illegal forms* |
| MEX-D9 | MG-E11-2, MG-E11-3 notes; AT-7 note (MG-E12-13); `VMAX` statement (MG-E10-3) | the E11 notes name the constraint `n-zero-zero-work` and add "N is runtime-derived and is not a predicate (SC-10)"; the AT-7 note adds "Narrowed in place by E12 (MQ-3)"; the `VMAX` statement follows the E10 row order | cross-reference and traceability only |
| MEX-D10 | MG-E11-1 condition: E11 item 1 "its semantics are established by the other provisions of this specification" | "its effects are established by other facts of this record" | **a narrower condition** (MRV-5): with `acc` `p_ready` unresolved (TS-1) in the three MMA records it is not met from the metadata alone. Fail-closed: it asserts less than E11, never more. Restoring the clause wording needs a later authorized round |

No other departure. Every value added is in the closed vocabularies of schema 0.2.0 (`write`, `valid-fields`,
`clear`, `replace`/`fields`, `none`); the schema file is not edited.

## 3. Input artifacts at the budget (exact)

| File | SHA-256 | Changed by |
|---|---|---|
| `python/aix_isa/data/isa_semantics.json` | `87ae68f9444651b237015298e60dfba0246aef912990dc2f747672138a6c9ae5` | MIG-1 |
| `tests/test_s1c_semantics.py` | `421bf3d11e3804f8d6f4e62746cd7034aaf8b25b56f3bec397a7cdbed7c9b02d` | MIG-2 |
| `tests/test_s1c_spec_consistency.py` | `08ced84f2742245211faba4412a94408220e3ce4fe7557c97e1a027cb330e99a` | MIG-2 |
| `python/aix_isa/data/metadata.schema.json` (0.2.0) | `b8b841a5b8f964e2a3741a22e898a03e83139ec2458223046ae5bf9ae1163942` | unchanged |
| `python/aix_isa/semantics.py` | `2581ac85391916c2d0060ac5de4d792f5bb4b6c07b22f58c243f1e1521af84a3` | unchanged |
| `generated/draft/aix_isa_metadata.json` (before VB-1) | `0baece5537bb19b0935244bc62af5f34f95b4ba8477556c0b59ff211e5f9f650` | VB-1 regenerates it |
| `python/aix_isa/data/isa_encoding.json` | `1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3` | must not change |
| `generated/aix_isa_pkg.sv` | `31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0` | must not change |
| `generated/aix_isa.h` | `d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc` | must not change |

Every other file under `python/`, `tests/` and `generated/` is byte-identical to `aaa21e95`.

**Data after MIG-1** (counted by the author's scratch lint over `instructions`): established 306 (baseline 285),
unresolved 197 (203), contradictory 10 (10), not-applicable 21 (21). Completeness: complete 6, partial 27,
contradictory 7, encoded-undocumented 0 (baseline 6 / 26 / 7 / 1). The differences are exactly the edits: +13
`VFILL`, +3 `n-zero-zero-work`, +1 `VMAX` rule, +4 SFU extents established; −7 `VFILL` AT-7 facts, +4 zero-extent
cases, −4 SFU TS-2 extents, +1 `VEXP2` fused case. The derived access summary is unchanged
(`KNOWN_TABLE_BROADER` unchanged).

## 4. Budget (four executions, once each; preregistered)

Environment: `/Users/kevinli/miniconda3/bin/python3`, Python 3.11.4, pytest 9.2.0; cwd the repository root;
worktree clean before VB-1. Logs are written outside the worktree during the runs (so `git status` is not disturbed)
and copied to `validation/` afterwards. Exit codes are captured directly, without a pipe.

| # | Command (exact) | Expected | Stop if |
|---|---|---|---|
| VB-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0; `git status --short` shows only ` M generated/draft/aix_isa_metadata.json`. Its new hash is recorded, not predicted (computing it would be an execution) | non-zero exit, any other changed or new path, or no change to the draft |
| MIG-3 | `git add generated/draft/aix_isa_metadata.json && git commit` | commit of the draft as produced | — |
| VB-2 | `make test` | exit 0, and the last line of pytest output matches `^165 passed in [0-9.]+s$`, with no `failed`, `error`, `skipped`, `xfailed`, `xpassed`, `warning` or `deselected` count anywhere in the log (A1, MRV-3) | any other outcome |
| VB-3 | `make check-gen` | exit 0 | non-zero exit |
| VB-4 | `shasum -a 256` of the three files in §3; `git diff --stat 6783f6a -- generated/aix_isa_pkg.sv generated/aix_isa.h` (the two views against main, as plan §7; `isa_encoding.json` does not exist at main, S1-b added it); `git diff --stat aaa21e95 --` and `git diff --stat 64b5e7d --` of all three files (A1, MRV-1) | the three hashes of §3; all three diffs empty | any hash differs or any diff is non-empty |

**Stop rule.** At the first outcome that differs from this table, work stops. The remaining executions are not run
and are recorded as not run. No retry, no in-budget repair, no test edit, no scope expansion. A failure is recorded
as found. A corrective round needs a new owner authorization with its own budget.

## 5. Author's static checks before the budget (scratch; not evidence; import nothing from `aix_isa`)

- an independent JSON-Schema subset validator over the source against schema 0.2.0, encoded-field checks for every
  predicate atom and constraint field, and the TN-3 pattern: clean; negative controls (an open vocabulary value, an
  unknown field, "within 2 ulp") are each caught;
- the corrective lint (vocabularies, statuses, open items, completeness, attributed faults, derived summary,
  policy terms): clean, summary unchanged;
- a replica of TC-2, TC-3, TC-4, TN-2, TN-3, TN-4 and nine unchanged S1-c tests over the JSON and the specification:
  all pass;
- static test count: `test_s1c_semantics.py` 55 → 58, `test_s1c_spec_consistency.py` 10 → 10, all other test files
  byte-identical to `aaa21e95` (162 measured there), so **165**.

## 6. Review gate

**Review record:** `review-record.md` (MRV-1 to MRV-9). Gate "no" on MRV-1 (blocking: the VB-4 diff against main
over three files could not be empty). **Amendment A1** (docs only; no change to the data, the tests or the §3 input
hashes): VB-4 diffs only the two views against main, plus all three files against `aaa21e95` and `64b5e7d` (MRV-1);
the VB-2 expectation is restated as a pattern (MRV-3); MEX-D8 to MEX-D10 are declared (MRV-4, MRV-5); the worktree is
committed clean before VB-1 (MRV-2). Known limitations recorded, not changed inside this budget: MRV-6 (TN-2's atom
half is implied by the schema and `cross_check`; TN-3's identifier allowlist lets alphanumeric tokens such as "A2"
through), MRV-7 (`outside-domain` does not list the zero-extent forms, carried by the AT-7 cases), MRV-8 (`acc`
`effect` has no N = 0 note), MRV-9 (editorial: §9.1 is special values, not accuracy; "P-ready" without "for acc in
ACC"; GR-1's E11 sentence unconditional, as the §2.1 parenthetical). The delta confirmation of A1 is in
`review-record.md` §A1.


A non-author review of this preregistration, of the MIG-1 and MIG-2 diffs against plan revision 2 and of the
departures in §2.1 is recorded in `review-record.md` before VB-1. The reviewer is an agent of the same model family:
internal non-author review, not human sign-off.

## 7. Submission (artifact identities)

| Artifact | Identity |
|---|---|
| Candidate commit (MIG-3) | `154e9e37cb2150a087c09d99f285505fc68c88ca` on `isa-s1/implementation` |
| `isa_semantics.json` (v0.1.0-E13) | `87ae68f9444651b237015298e60dfba0246aef912990dc2f747672138a6c9ae5` |
| `generated/draft/aix_isa_metadata.json` (VB-1 output) | `ee8ca1b91ac28e78e521a4d7d4bf26ae3a6e4cb856268c2c5017181947624721` |
| tests | `test_s1c_semantics.py` `421bf3d1…c9b02d`, `test_s1c_spec_consistency.py` `08ced84f…e99a` |
| schema 0.2.0, `semantics.py` | `b8b841a5…163942`, `2581ac85…a84a3` (unchanged) |
| encoding and views | `1db05dbf…96c3`, `31bbb21b…f7b0`, `d11e6bb7…28fc`: VB-4 failed (preserved); **confirmed by VB-4-R** |
| Results | VB-1 as expected; VB-2 `165 passed in 0.69s`; VB-3 exit 0; VB-4 failed (preserved); VB-4-R 36 / 36 PASS |

