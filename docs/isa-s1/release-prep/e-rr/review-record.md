# E-RR candidate (E14): independent internal non-author review record

**Reviewer limits.** An agent of the same model family as the author: internal non-author review; not human
sign-off; not independent-toolchain verification. The review was read-only: nothing was run through `make`, pytest
or `aix_isa`, and the package was not imported. Standard-library scratch checks were run with `python3 -I` under the
scratchpad, and none of them is validation evidence:
- a word diff of the basis against the applied text;
- a replica of the new test's strings and the `_section()` lookups;
- a replay of `apply_e_rr.py` on copies of the `01f24a3` inputs.

The report is recorded as returned, reformatted for this file.

## Revision 1 (`9c1462f`)

**Inputs.**
- `aix-isa` main `01f24a3` (v0.1.0-E13) and candidate `9c1462f`.
- `E-RR-candidate.md` and `apply_e_rr.py`.
- `reset-erratum-reconciled.md` §1, §3, §5 and §6.
- `aix-arch` `44a9dd77` `docs/161` §6.
- At `9c1462f`: the spec (§1, §7, §8.6.1, §8.6.5, §8.6.6, §10, §16), the tests, `semantics.py`, the schema and the
  Makefile.

**Checks that hold.**
- The replay reproduces all four edited files byte for byte, and the base SHA-256 `944d8eff…0eb3` matches.
- The encoding and the two views have identical blobs at `aaa21e95`, `01f24a3` and `9c1462f`, and their SHA-256
  values match the record. `generated/` is not touched.

| # | Severity | Location | Problem | Consequence | Fix |
|---|---|---|---|---|---|
| ERV-1 | **blocking** | 10.2 item 2 | Synchronization is excluded only as "no `PUSH` or `POP` retires". §8.6.1 gives `PUSH` a separate publication event and `POP` a separate consumption event, both before retirement. `PUSH` and `POP` have no issue event, and the draining sentence covers only instructions issued before the fault. So the text still allows a token to be published or consumed after the fault, and "not a later token arrival" assumes tokens can still arrive | G-1b is not fully met; under H-4 a second round would be needed | exclude publication and consumption; replace "a later token arrival or completion" with "the completion of an instruction issued before the fault"; update the §16 row and the test |
| ERV-2 | significant | 10.2 item 2; §1; §7 | dispatch is "placing an instruction in its queue". Control instructions are executed by the front end and never queued or issued. Item 2 forbids neither fetch nor front-end execution during the stop | a front end could keep running `SET*` or `LOOP` and writing R0 to R15 | "no instruction is fetched or dispatched (§8.6.1), no control instruction (§1) is executed, no work instruction issues, …"; under H-4 |
| ERV-3 | significant | record; header | H-4 covers **any** change to 10.1, 10.2 items 1 to 4 or 10.4, editorial changes inside them included. The record asks for confirmation of only the two item changes, pins no exact text, and leaves "applied" ambiguous | the confirmation request is under-scoped | enumerate every difference; pin the commit, the spec blob and a SHA-256 of the §10.1 to §10.5 bytes; define "application"; any later change returns to H-4 and to a delta review |
| ERV-4 | significant | 10.5 | under a `### 10.5` heading, "This section states the core's architectural state only" refers to §10.5 itself, so the RSH exclusion no longer clearly scopes §10.1 to §10.4 | the RSH-S1 to S4 boundary is weakened | "§10 states …; conformance to §10 does not imply …"; declare it; test it |
| ERV-5 | significant | record §6, VR-4 | the VR-4 script does not exist, and the VR-1 delta and the commit chain are not stated | the request is not exact enough to authorize | commit a literal script derived from `vb4r.sh`; preregister the VR-1 delta; VR-2 to VR-4 run on the VR-1 commit |
| ERV-6 | minor | revision line, §16 row, `DATE` | the date is fixed before confirmation | possible date mismatch | set it at application (UTC) and state the convention |
| ERV-7 | minor | record §1, §5 | renumbering if another erratum lands first is not stated | — | state it; the script fails closed on the base hash |
| ERV-8 | minor | new test | no assertion for "Nothing but reset ends this state" or for item 1; an extra trailing newline | weaker coverage | add the assertions and the ERV-1, ERV-2 and ERV-4 strings; drop the newline |
| ERV-9 | editorial | record §2 | synchronization is equated with retirement | — | update after ERV-1 |

**Verdicts.**
- **R1 AGREE:** no undeclared difference from the basis.
- **R2 DISAGREE (ERV-1, ERV-2):** persistence, counter changes, `start`, dispatch, issue and `FINISH` are covered,
  and draining is kept separate. No RTL signal is made normative.
- **R3 AGREE in substance, DISAGREE on scope (ERV-3).**
- **R4 AGREE, subject to ERV-4.** No RTL conformance claimed; no grant change.
- **R5 AGREE:** only `specification_revision` changes; `description` stays.
- **R6 AGREE (static):** the `_section()` lookups are unaffected, the nine strings match, and the count is 166.
- **R7 DISAGREE (ERV-5).**
- **R8 AGREE, with ERV-6 and ERV-7.**

**Gate: no.** Blocking: ERV-1. ERV-2 to ERV-5 must also be resolved. After that, a delta review is enough.

## Revision 2 delta review

Delta `9c1462f..a568909`, by the same reviewer with the same limits, read-only. `vr4.sh` was run only on a scratch
clone: a positive case and six failure cases.

- **(1)** ERV-1 to ERV-9 are resolved as the record's §7 claims.
- **(2) G-1b is met, with no new hole.**
  - Reset and status reads are host-interface operations, not instructions. Item 1 keeps the status readable, and
    item 2 keeps "not a read of the status word".
  - `PUSH` and `POP` have no issue event, so 10.4 does not reach them. A token published before the fault stays held
    and is emptied by reset (10.3 (b)).
  - Draining of work instructions is allowed and does not end the stop.
  - No RTL signal is made normative.
- **(3)** W-1 to W-8 are complete. Spec blob `2c75ee48…` (SHA-256 `d58be5a0…4202`). The §10 span is 4411 bytes,
  SHA-256 `74e38003…c520`.
- **(4)** `vr4.sh`: paths, blobs and the 30 + 1 count are correct; it passes in the positive case and fails in each
  failure case.
- **(5)** The VR-1 delta is exactly three lines: the envelope revision, `sources[1].sha256` and
  `semantics.specification_revision`. The replica predicts the new export SHA-256 as `c8032681…be53`, as a
  cross-check only. 166 holds.
- **(6)** The replay reproduces all four files.

| # | Severity | Finding |
|---|---|---|
| ERV-R2-1 | significant | VR-1 to VR-4 do not check that the spec, semantics and test bytes at `C` and `C+1` are the reviewed, H-4-pinned ones |
| ERV-R2-2 | minor | the §2.2 commit is not written literally |
| ERV-R2-3 | minor | `mktemp` uses a hard-coded path and is not checked |
| ERV-R2-4 | editorial | "fetched or dispatched (§8.6.1)": §8.6.1 defines dispatch only (inside H-4's set; optional) |

- **Gate: yes** for submission to the architecture under H-4, on spec blob `2c75ee48…` and §10 span `74e38003…`.
- **Gate: no** for the validation authorization request until ERV-R2-1 is fixed. A delta review of `vr4.sh` and of
  record §6 is enough for that.

## Revision 2a delta review (`a568909..96345d0`)

The same reviewer, same limits, read-only; `vr4.sh` was run only on a scratch clone.

- **Spec unchanged:** blob `2c75ee48…`. The delta touches only `E-RR-candidate.md`, `e-rr/review-record.md` and
  `e-rr/vr4.sh`.
- **ERV-R2-1 closed.** The four pinned blobs match `a568909`: spec `2c75ee48…`, `isa_semantics.json` `b5cf1136…`,
  `test_s1c_semantics.py` `ed098d40…`, `test_s1c_spec_consistency.py` `cdb539f1…`.
  - A spec changed at HEAD, a test changed at `C`, and `isa_semantics.json` changed at `C` each fail, with exit 1.
- **ERV-R2-2 fixed:** the commit is written literally.
- **ERV-R2-3 fixed:** with a failing `mktemp`, the script prints `FAIL tmpdir` and `VR-4: FAIL` and exits 1 before
  any check runs.
- **Count:** 3 + 4×2 + 5×3 + 2×2×3 = 38 checks, plus the count check, for 39 PASS lines; enforced.
  - The positive case gives 39 PASS lines and exit 0.
  - Each failure case gives 37 PASS lines and exit 1.
- **ERV-R2-4** is left for the architecture's H-4 response; accepted.

**Gate: yes** for submitting the bounded validation request VR-1 to VR-4.
