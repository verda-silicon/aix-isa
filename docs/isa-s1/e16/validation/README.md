# E16 (E-S1D9) validation ledger

**Revision 2b: EV-1R to EV-4R all met (§R2 below).** The revision-1 record that follows is kept unchanged as
history: its EV-2 failure stands, and its EV-3 and EV-4 are non-counting.

## Revision 1 (historical; unchanged)

This ledger is separate from the E14 and E15 ledgers. **E16 is not integrated.** Main stays at `d9b7f86` (v0.1.0-E15).

| Pin | Value |
|---|---|
| Reviewed candidate `C` | `b6e5f543018abefa8d9bee2f0d13d0759ca7d97e` (revision 1 with its static review, `../E16-candidate.md` §6) |
| EV-1 commit `C+1` | `6e333cab49073567997806c08f8a856f97214f4e` (draft export only) |

| # | Run (UTC) | On | Result | Criterion |
|---|---|---|---|---|
| EV-1 | 2026-12-20T13:01:38Z | `C` | exit 0. Only the draft export changed. New SHA-256 `ee319432a89c4c17cb4f7349bb45ef017bc87ddc1fe565b0414155079bffdb21`, **exactly the predicted value** | met |
| EV-2 | 2026-12-20T13:01:49Z | `C+1` | **exit 2: `1 failed, 169 passed`**. The failing test is `test_e16_closes_ts1_and_od3_and_marks_representation_limits`, with `KeyError: 'basis'` at `tests/test_s1c_semantics.py:418` | **NOT MET: stop** |
| EV-3 | 2026-12-20T13:01:50Z | `C+1` | `make check-gen` exit 0 | ran after the stop condition (see below); **not counted** |
| EV-4 | 2026-12-20T13:01:50Z | `C+1` | 48 PASS, 0 FAIL, `EV-4: PASS`, exit 0 | ran after the stop condition (see below); **not counted** |

## Cause of the EV-2 failure (static diagnosis; nothing was re-run)

The defect is in the new E16 test, not in the candidate's data.
- Line 418 builds `{… for c in r["constraints"] if "E16" in c["basis"]}`. It assumes every constraint has a `basis`.
- Schema 0.2.0 requires `basis` only for established facts. Four constraints that predate E16 are unresolved or
  contradictory and have none:
  - `LOOP` `static-count-zero` and `step-zero` (OQ-3);
  - `SETBASE` `immediate-width` (OQ-1);
  - `VCVT` `inplace-same-tile` (OQ-2).
- So the test raises before it reaches its last assertion block, the 25 E16 constraints.
- Every assertion of that test before line 418 passed. The other two E16 tests and all 167 pre-existing tests passed.
- **The fix** would be `c.get("basis", [])` on that line. It changes a test blob, so it needs a candidate revision 2,
  a delta review and a new EV-1 to EV-4 budget. None is authorized ("No retry or budget expansion is authorized"
  applied to the previous lane; this one has only the single executions).

The non-author review did not catch it (ERV16-11 examined the new tests' strength, not their robustness). The author
replica in `../E16-candidate.md` §3.3 was a static count only.

## Procedural deviation (disclosed)

- EV-2, EV-3 and EV-4 were run in **one shell invocation**. EV-3 and EV-4 therefore ran after EV-2 had already met
  the stop condition, instead of not being run.
- Their results are recorded above for completeness. They are **not counted** toward any acceptance and authorize
  nothing.
- No check was re-run.

## Not done because of the stop

- No merge to main.
- No grant is retired: PA-1, PA-2 and PA-3 stay in force, provisional. PZ-1 is unchanged.
- No E16 handoff to the compiler or RTL owners. Their pins stay at main `d9b7f86`.


## R2. Revision 2b: EV-1R to EV-4R, each executed once

| Pin | Value |
|---|---|
| Reviewed candidate `C2` | `9be37fbdbfc6c9183dbf730d1b8b6f32c0713c1f` (revision 2b with its delta review, gate yes; `../E16-candidate.md` §8) |
| EV-1R commit `C2+1` | `50801896d7f8689213e84b45adb17eb7ad629d90` (draft export only) |

| # | Run (UTC) | On | Result | Criterion |
|---|---|---|---|---|
| EV-1R | 2026-12-20T13:53:55Z | `C2` | exit 0. Only the draft export changed, from `ee319432…db21` to `d4cb82d4d4b131f448924b7a2368e7fb1b60bd031b4152033a13ff1b70228b8f`, **exactly the predicted value** | met |
| EV-2R | 2026-12-20T13:54:04Z | `C2+1` | exit 0; `170 passed`; no other result class | met |
| EV-3R | 2026-12-20T13:54:13Z | `C2+1` | `make check-gen` exit 0 | met |
| EV-4R | 2026-12-20T13:54:18Z | `C2+1` | 48 PASS, 0 FAIL, `EV-4R: PASS`, exit 0 | met |

How the runs were made:
- Each check ran in its **own** `bash` invocation, with its exit status captured.
- Each next check was launched only after the previous log had been read and its criterion found met.
- Nothing was retried. The logs were written outside the repository and copied here afterwards.

Encoding identity is unchanged: `isa_encoding.json` blob `aab12627…`, encoding version 1, `ISA_VERSION` 0.1.0. The
schema (0.2.0) and the SV and C views are byte-identical to `d9b7f86` and `aaa21e95`.
