# Non-author re-review of S1-c corrective candidate revision 2 (delta `deacba0` → `b549a50`)

## 1. Header

**Independence.** I am the same reviewer instance that wrote `review-record.md` (CRV-1 to CRV-19) in this directory. I
wrote nothing in revision 2. Limitation, as before: same model family as the author. This is not human sign-off.

**Rules followed.**
- Read only.
- Nothing from the package was executed or imported.
- Every script was run with `python3 -I` on copies of JSON files held in this directory.

**Pins (verified).**

| Item | Value |
|---|---|
| Candidate | `b549a50f71f9af1e880df9c98d9f23ea53dbe73a`, HEAD of `isa-s1/s1c-corrective-e9` in the worktree; `git status --short` is empty |
| Delta reviewed | `git diff deacba0 b549a50`: README (§10 added, §2 RVF-28, header), `apply_corrections_r2.py`, `applied-edits-r2.tsv` (78 lines), `apply_schema_changes.py` docstring, `review-record-correction.md`, `isa_semantics.json`, `metadata.schema.json` |
| Unchanged in the delta | `semantics.py`, both test files, `generated/`, `isa_encoding.json`: `git diff --stat deacba0 b549a50` over these paths is empty |
| Candidate hashes | `isa_semantics.json` `3339a6aa…f276`, `metadata.schema.json` `b8b841a5…1942`, `semantics.py` `2581ac85…a84a3`, `test_s1c_semantics.py` `99d2500e…c629ae`, `test_s1c_spec_consistency.py` `5d701aca…b51a4dd`. All equal README §10.4 in full |
| VB-4 values | `isa_encoding.json` `1db05dbf…b096c3`, `aix_isa_pkg.sv` `31bbb21b…f9e7b0`, `aix_isa.h` `d11e6bb7…3211328fc`. Current files equal the §10.4 values in full |
| Embedded review | `review-record-correction.md` is byte-identical to my `review-record.md` (`cmp`) |

**Basis.** v0.1.0-E9 only, as in the first review.

---

## 2. Results

### (1) CRV dispositions (README §10.1)

| CRV | Disp. | Verdict | Evidence / remark |
|---|---|---|---|
| 1 | C (record) | **answered** | §10.3 pins the cwd, `PYTHONPATH=python`, the interpreter and every command. Residual points: R2-1, R2-2 |
| 2 | C (data) | **answered; no over-correction** | All 30 read-operand `valid_region: not-applicable` facts → `unresolved` OQ-6. VCVT src, which is also written in place, gets OQ-6 and TS-2. OQ-6 is well-founded: §2.1 does not say that a read leaves the valid region unchanged, and no other clause does. `$defs.status` and consumer rule (1) now define `not-applicable`. The 21 remaining `not-applicable` facts are all P-ready of operands whose established domain excludes ACC (script: no suspect remains). The P-ready **value** `not-applicable` (VCVT dst default) remains: editorial R2-4 |
| 3 | C (data) | answered | The TS-2 note now says that only VNEG's valid region is stated (E9). It points to XP-1 and G-4. The note no longer makes a claim about VCVT |
| 4 | C (data) | answered | The TS-1 note covers reads. Keeping the title is justified, because TS-1 is defined by the E9 decision record |
| 5 | C (data) | answered | The STORE notes say what §4 states (the qualifiers and the f4.r16 quantization). The VRCP, VLOG2 and VSIGMOID notes no longer mention VEXP2. The VEXP2 note keeps its VEXP2 rule reference, which is correct (§9) |
| 6 | C (schema text) | answered | The `index-rows` definition now matches §6.1 lines 225-232: rows 0..nrows-1, columns [0, cols_valid), skipped rows zero-filled, rows nrows..T_M-1 undefined |
| 7 | C (data) | **answered; no over-correction** | The VCVT `dst.extent` row0 case → unresolved XP-2. XP-2 is well-founded: an `operand in` atom tests only the scratchpad, and "taller" compares a destination shape (T_S or an ACC shape) with T_M, which no atom or constraint kind expresses. The established `row0-taller-destination` described constraint is kept. The predicate language is not extended |
| 8 | C (data) | answered | `[r present true, step eq 0]` and `[r present false, n eq 0]`. `r` is the form-r field (opt `loop_r`), so the predicates now name the form |
| 9 | R | acceptable | The scope gap is recorded and an owner decision is requested. RVF-12 and RVF-14 are now explicitly open, with no owner decision yet |
| 10 | R | answered | The limitation now includes the descriptor-layout point, and S1-D8 is named as its destination |
| 11 | R (policy text) | answered in §10.1; §4 text not edited | R2-3 (editorial) |
| 12 | C (schema text, description) | answered | The MQ-1 limit is stated in `element_semantics`, `numerics` and the export `description`. The residual open `value` is recorded for S1-D11. The TS-4 premise is qualified |
| 13 | R | acceptable | Left to the owner; nothing is claimed |
| 14 | C (data) | answered | §3 is added to 31 bases, and §3 supports them (DRAM operands are region descriptors). Still interpretive, as disclosed. This is the only change to an **established** fact in revision 2: `tools/newest.py` against `deacba0` lists exactly these 31 `dram` facts |
| 15 | C | answered | |
| 16 | C (record) | answered | §10.4 gives the full values, which I verified |
| 17 | C (record) | answered | README §2 RVF-28 is reworded |
| 18 | C (schema text) | answered | §5.7 is cited for the tile-reference claim |
| 19 | R | acceptable | The reason given is correct: E6 records v0-core behaviour for unimplemented formats and attributes nothing to an illegal destination |

**New claims.** No data change in revision 2 introduces a new established fact or a new legality, fault, data-effect or
numerical claim. Every change is one of these:
- a move from established or not-applicable to unresolved;
- an added basis clause;
- a note, description or definition.

The new items OQ-6 and XP-2:
- exist and are kind `unresolved`;
- are cited only by unresolved facts;
- are declared in every record that uses them.

No E10–E13 or PA/PZ material appears in the delta.

### (2) Replay

I placed copies of the `deacba0` `isa_semantics.json` and `metadata.schema.json` in `replay2/` and ran a copy of
`apply_corrections_r2.py` there. The results are **byte-identical** to the committed `isa_semantics.json`,
`metadata.schema.json` and `applied-edits-r2.tsv` (78 lines: CRV-2 33, CRV-14 31, CRV-5 5, CRV-8 2, CRV-12 2, and
CRV-3, CRV-4, CRV-6, CRV-7 and CRV-18 1 each). So there is no unlogged edit.

### (3) Schema validation

My own validator (`tools/check.py`) reports:
- **0 errors** for the revision 2 data against `$defs.semantics` of the 0.2.0 schema;
- `x-schema-version` is still `0.2.0`;
- every keyword used is supported.

One `$ref` now has a sibling, `description` on `instruction.element_semantics`. Both `schema_validate` and my validator
ignore siblings of `$ref`. A description is documentation, so nothing is lost (R2-5, editorial).

The cross-check replica reports no findings: no undeclared item, no declared-but-unused item and no status/kind
mismatch.

### (4) Expected results (§10.4)

- **Status counts.** I get established **285**, unresolved **203**, contradictory **10**, not-applicable **21**, as
  claimed. The arithmetic: 30 not-applicable → unresolved (CRV-2) and 1 established → unresolved (CRV-7).
- **Completeness.** 6 / 26 / 7 / 1, unchanged.
- **Access summary.** The replica equals the E9 export `e186642c…`. No domain or effect changed, so
  `KNOWN_TABLE_BROADER` holds.
- **Tests: 162.** Both test files are unchanged by hash, so the static count is unchanged. Every data-dependent
  assertion replicated in `tools/check.py` still holds. I checked each test that touches a fact revision 2 changed:
  - **`test_tile_state_effects…`**: it asserts VCVT dst `p_ready.cases[0]` and VNEG `valid_region`, and both are
    unchanged.
  - **`test_no_extent_is_established_beyond_its_clause`**: it counts only extents whose own status is established.
    VCVT dst's top-level extent was already unresolved, so the changed case does not enter that set, which stays the
    5 entries.
  - **`test_records_with_unspecified_cases_are_not_complete`**: LOOP `open` is still `["OQ-3"]`.
  - **`constraint_fault_not_in_record`**: VCVT `constraints[1]` is still `row0-taller-destination`.
  - **`test_the_export_states_the_consumer_rules`**: all three required substrings are still in `description`.
  - **The policy-terms test**: no term occurs.
- **Verdict.** **No test asserts a fact that revision 2 changed in a way it would reject.** I predict 162 passed after
  VB-1.

### (5) Commands (§10.3)

The commands are correct and sufficient for the four executions:
- **Interpreter.** `python3` resolves to `/Users/kevinli/miniconda3/bin/python3`, and the Makefile's `PYTHON ?=
  python3` uses the same one.
- **VB-1** with `PYTHONPATH=python` imports the worktree package. Its `git status --short` should show only
  ` M generated/draft/aix_isa_metadata.json`, because the tree is clean now.
- **VB-4.** `git diff --stat 64b5e7d -- <three files>` is empty now.

Two gaps in how the commands are recorded (R2-1, R2-2) are minor and do not change any execution.

### (6) SC verdicts

See §4.

---

## 3. Findings (revision 2 delta)

**R2-1 (minor). §10.3 does not say how the "full log" of §7 is captured.**
- **What is missing:**
  - the log destination, which must be outside the worktree, or VB-1's `git status` rule is disturbed;
  - how exit codes are kept. With `| tee`, use `set -o pipefail` or record `$?` / `PIPESTATUS`.
- **Fix:** state both before running. This does not change the executions.

**R2-2 (minor). §10.3 names the interpreter but the commands use a bare `python3`.**
- **What is wrong:** §10.3 names `/Users/kevinli/miniconda3/bin/python3`, but the commands use `python3` from PATH.
- **Fix:** record `command -v python3` and `python3 --version` in the VB log, or use the absolute path. The SRV-10
  identity claim could not be verified by me.

**R2-3 (editorial). §4 is not amended in place.**
- **What is wrong:** §10.1 says "§4 is amended" (CRV-11), but the §4 text is unchanged. The `check_version` docstring
  (`semantics.py:291-292`) still says only "tolerates unknown members".
- **Mitigation:** §10 governs by the header rule. Consider aligning the docstring after acceptance.

**R2-4 (editorial). `not-applicable` exists both as a status and as a P-ready value.**
- **What is wrong:** the double encoding raised in CRV-2 (status vs the `p_ready_value` `not-applicable`, used by the
  VCVT dst default) is not explicitly dispositioned.
- **Assessment:** both meanings are now defined consistently ("no P-ready attribute in that case"), so no
  contradiction remains.

**R2-5 (editorial). A `description` sibling of `$ref` is ignored by the validator.**
- **Location:** `instruction.element_semantics`.
- **Assessment:** harmless, informational.

**Counts:** blocking 0 · significant 0 · minor 2 (R2-1, R2-2) · editorial 3 (R2-3, R2-4, R2-5).

**Still open for the owner (not defects of revision 2):**
- CRV-9: the destination of RVF-12 and RVF-14;
- CRV-13: the SETSCALE and SETMASK immediates.

---

## 4. Updated SC verdicts

| # | Verdict | Reason |
|---|---|---|
| SC-1 | **AGREE** | `not-applicable` is defined in the schema and the consumer rules. It is used only for P-ready of operands that cannot be in ACC (21 facts, verified). The read-operand valid regions fail closed (OQ-6) |
| SC-5 | **AGREE** | The CRV-11 policy and the envelope/encoding consistency gap are recorded as a known gap before 1.0. Editorial R2-3 |
| SC-8 | **AGREE** | TS-1's note covers reads; `clear` is still unused |
| SC-9 | **AGREE** | The STORE and SFU notes are corrected. The MQ-1 limit is stated in the schema (`element_semantics`, `numerics`) and in the export `description` |

---

## 5. Gate

**Yes.** §7 may run with the commands of §10.3 on `b549a50`:
- no blocking or significant finding;
- the CRV-1 condition is met;
- revision 2 changes no test, code, encoding or generated view;
- the data validate, and all 162 tests are predicted to pass after VB-1.

R2-1 and R2-2 should be settled in the run record before VB-1 starts: the log destination outside the worktree, the
exit-code capture, and `command -v python3` / `python3 --version`. They add no execution and change no candidate
artifact.

**Predicted results:**
- VB-1 changes only `generated/draft/aix_isa_metadata.json`;
- VB-2: 162 passed;
- VB-3: exit 0;
- VB-4: the three §10.4 hashes and an empty `git diff --stat`.

## 6. Not checked

- Nothing was executed.
- Unchanged parts of revision 1 were not re-reviewed beyond the replicas above.
- The SRV-10 interpreter identity was not verified.
- Identifier collisions for OQ-6 and XP-2: none on any aix-isa branch other than this one; the other seven repositories
  were not searched.
- Helper files for this re-review are in this directory, all read-only analysis:
  - `replay2/`;
  - `tools/r2/`;
  - `tools/r1_sem.json`.
