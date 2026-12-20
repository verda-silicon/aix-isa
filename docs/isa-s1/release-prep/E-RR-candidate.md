# E-RR candidate (erratum E14), revision 2: application diff, tests, view-correspondence plan, validation request

**Status. Candidate only: not validated, not accepted, not applied, not merged.**

> **Later: revision 3** (`e-rr/revision-3.md`) applies `aix-arch` `docs/165` (r7, `a8524d3b`) EHW-1 to EHW-6.
> The H-4 span is now 4808 bytes, SHA-256 `f8949df2…4987`. The spec blob is `1fc3bf85…`.
> H-4 closes under the project owner's conditional authorization based on r7, once its conditions (a) to (c) are met.
> It is not an Architecture confirmation. The conditions were met by the revision 3 delta review, gate yes (`e-rr/review-record.md`).
> Revision 3 supersedes the pins of §2.2, §3 and §4. The §6 validation request is unchanged, apart from `C`.
- **Review gates passed.**
  - The independent non-author review of revision 1 gave "Gate: no".
  - Revision 2 then passed its delta review, with "Gate: yes" for the H-4 submission.
  - Revision 2a passed its delta review, with "Gate: yes" for the bounded validation request.
  - See `e-rr/review-record.md`.
- **Branch.** `isa-s1/e-rr-candidate`, from main `01f24a3` (v0.1.0-E13), the exact applied revision.
- **Revisions.** Revision 1 (`9c1462f`) was reviewed by an independent non-author reviewer (`e-rr/review-record.md`):
  "Gate: no", blocking ERV-1. Revision 2 answers ERV-1 to ERV-9 (§7) and needs a delta review.
- **Two gates remain before any validation:**
  1. architecture confirmation under `aix-arch` docs/161 H-4, on the exact text pinned in §2.2;
  2. a separate owner authorization of the bounded request in §6.
- **"Application"** means the validated commit of §6. A merge to main is a further, separate owner decision.

## 1. Basis

| Item | Pin |
|---|---|
| Wording basis | `../application/reset-erratum-reconciled.md` §3 (`a5ba351`, reproduced at `f4380312`): §10.1 to §10.5, RR-D1 to RR-D6 |
| Architecture | `aix-arch` `44a9dd77` (`arch/contract-coordination-r5`) `docs/161` §6: RRH-1 to RRH-4, handoff H-1 to H-9; earlier `docs/153`, `docs/155` CCR-9, `docs/157` ERN-6/ERN-8, `docs/159` XST-16 |
| Number | **E14**: the next free number (H-2). E-S1D9 is not applied (H-3). **If any erratum is applied first, the candidate is renumbered and re-derived.** The apply script fails closed on the base hashes (ERV-7) |

## 2. Owner requirement G-1b and the wording it needs

**G-1b (owner).**
- The architectural stopped/fault state persists until the specified reset.
- Neither of these clears that state, or permits new dispatch, issue, synchronization or a successful `FINISH`:
  - a change in an internal timeout counter;
  - another `start` without reset.
- Permitted draining of already-launched work stays separate.
- No internal RTL signal becomes normative.

**§8.6.1 events** (spec, "Events of an instruction"):
- a work instruction has **issue** and **completion**;
- a `PUSH` has **publication** and **retirement**;
- a `POP` has **consumption** and **retirement**;
- **dispatch** ("the front end placing an instruction in its queue") precedes them all.

Control instructions (`LOOP`, `ENDLOOP`, `FINISH`, `SET*`) are executed by the front end (§1). The basis covers
issue, `PUSH`/`POP` retirement and `FINISH`, but not fetch, dispatch, front-end execution, publication or
consumption (ERV-1, ERV-2), nor counter reload or wrap.

| G-1b part | Candidate text (10.2 item 2 unless noted) |
|---|---|
| persists until reset | "From the fault until reset, the core stays stopped … Nothing but reset ends this state" |
| no new dispatch | "no instruction is fetched or dispatched (§8.6.1)"; item 4: "no fetch, dispatch, …" |
| no front-end progress | "no control instruction (§1) is executed"; item 4: "front-end execution" |
| no new issue | "no work instruction issues" |
| no new synchronization | "no `PUSH` publishes its token or retires, no `POP` consumes a token or retires"; item 4: "publication, consumption or retirement" |
| no successful `FINISH` | "no `FINISH` succeeds" |
| internal counter changes | "not any change of an internal counter (its expiry, clearing, reload or wrap)" |
| `start` without reset | "not `start`"; item 4: "has no effect: no fetch, dispatch, front-end execution, issue, publication, consumption or retirement occurs, and the status word is unchanged" |
| draining kept separate | "not the completion of an instruction issued before the fault" (it does not end the stop); "An instruction issued before the fault may complete or be abandoned (§10.4); that is not issue and does not end the stop." |
| no RTL signal normative | "How an implementation holds the stop is not specified." Under RRH-2, a halt latched by the fault and not derived from a counter is the RTL's design obligation (FL-1) |

**Consistency with the handoff.** This is a strengthening of RRH-1 (a) to (d) and of RRH-2's V-1 reading ("no
issue, `PUSH` or `POP` after the fault; no `FIN`"). Fetch, dispatch, front-end execution, publication and
consumption go beyond RRH-1's words. They are owner requirements and are therefore submitted under H-4.

### 2.1 Every difference from the basis in 10.1, 10.2 and 10.4 (all inside H-4's set; ERV-3)

| # | Place | Basis | Candidate |
|---|---|---|---|
| W-1 | 10.1 heading | `**10.1 Scope** (erratum E-RR).` | `### 10.1 Scope (erratum E14)` (editorial) |
| W-2 | 10.2 heading | `**10.2 Fault latching and recovery.**` | `### 10.2 Fault latching and recovery (erratum E14)` (editorial) |
| W-3 | 10.2 item 2, first sentence | "no instruction issues, no `PUSH` or `POP` retires, and no `FINISH` succeeds" | "no instruction is fetched or dispatched (§8.6.1), no control instruction (§1) is executed, no work instruction issues, no `PUSH` publishes its token or retires, no `POP` consumes a token or retires, and no `FINISH` succeeds" |
| W-4 | 10.2 item 2, second sentence | "not the expiry or clearing of an internal counter, not `start`" | "not any change of an internal counter (its expiry, clearing, reload or wrap), not the completion of an instruction issued before the fault, not `start`" |
| W-5 | 10.2 item 2, new sentences | — | "An instruction issued before the fault may complete or be abandoned (§10.4); that is not issue and does not end the stop. How an implementation holds the stop is not specified." |
| W-6 | 10.2 item 4 | "no fetch, issue or retirement occurs" | "no fetch, dispatch, front-end execution, issue, publication, consumption or retirement occurs" |
| W-7 | 10.4 heading | `**10.4 Recovery boundary.**` | `### 10.4 Recovery boundary (erratum E14)` (editorial) |
| W-8 | 10.4 body | "(10.2)" | "(§10.2)" (editorial) |

Items 1 and 3 of 10.2 and the body of 10.1 are the basis text unchanged.

**Outside H-4's set**, declared:
- 10.3 and 10.5 headings (editorial);
- **10.5 first sentence (ERV-4):** "This section states …" becomes "§10 states the core's architectural state only.
  It does not establish, and an implementation's conformance to §10 does not imply: …". Without this, the heading
  would change what "this section" refers to. The RSH-S1 to RSH-S4 list is unchanged.

### 2.2 Exact text submitted for H-4 confirmation

| Pin | Value |
|---|---|
| Commit | `a56890968d68a6ba2c60c08aa18be5cb8c66935c` (revision 2). The pin is the spec blob and the span hash below, which later docs-only commits do not change (ERV-R2-2) |
| Spec blob at that commit | `2c75ee48147a74d786b249784602c99c539e3f20` (SHA-256 `d58be5a0efc6a02a586fe68164ea6aa3c9458ac3be3e93586f792918e6784202`) |
| §10.1 to §10.5 bytes | from `### 10.1 Scope (erratum E14)` up to, not including, the `\n---` that ends §10: 4411 bytes, SHA-256 `74e3800310eb1c05645d7f845f380bcb0b04805d632c7a93dc70f4c18909c520` |

Any wording change after confirmation returns to H-4 and to a delta review.

**Preserved.**
- **The core-local recovery boundary:** the 10.4 body unchanged apart from W-8.
- **The system obligations:** RSH-S1 to RSH-S4 (10.5) stay outside the ISA and are not discharged.
- **No RTL conformance is claimed:** SR-4 to SR-6 stay predicted non-conformances, and FL-1 stays the RTL owner's
  (H-7).
- **No grant changes (H-8).**

## 3. Exact application diff (by `e-rr/apply_e_rr.py` revision 2, run on the `01f24a3` inputs)

| File | Change | SHA-256 after |
|---|---|---|
| `spec/aix-isa-v0.1.md` (base `944d8eff…0eb3`) | revision line v0.1.0-E14; the §10 stop sentence cites §10.1 to §10.4; new `### 10.1` to `### 10.5` (§2.1); numbering note "E14 defines v0.1.0-E14. New errata start at E15."; the §16 row E14 | `d58be5a0…4202` |
| `python/aix_isa/data/isa_semantics.json` (base `87ae68f9…a9ae5`) | `specification_revision` → v0.1.0-E14 **only**. Under H-5 this pin represents no E14 fact. `fault_classes` and `description` are unchanged; nothing is broadened | `8502cdc56299949eddc06b1c0e0752e7c8f74cf67438e12011f4a4b3a6f7baf1` |
| `tests/test_s1c_semantics.py` | envelope assertion → v0.1.0-E14 (same strength) | `839b748c…32c6` |
| `tests/test_s1c_spec_consistency.py` | **new** `test_e14_fault_latching_is_stated_in_section_10` (ERV-8). It asserts: the five headings; `TOKEN_TIMEOUT` included; item 1 latched status; the item 2 sentence of W-3; "Nothing but reset ends this state"; the counter sentence; draining separate; stop holding unspecified; item 4 of W-6; the core-only boundary; the §10 scope sentence of 10.5. No trailing blank line | `ab764aae…a042` |
| `generated/draft/aix_isa_metadata.json` | not regenerated: stale until VR-1, by design | — |
| encoding, codec, SV/C views | **unchanged** | — |

**Expected test count: 166** (165 + 1). This is a static count, and the new test was checked by an author replica
(not evidence). The independent review found that the `_section()` lookups for §1, §2, §4, §8, §12 and §5.3 return
byte-identical sections.

## 4. Generated-view correspondence plan

E14 changes no instruction, opcode, field, edge, fault code, status-word field or encoding. `e-rr/vr4.sh` is
derived from the reviewed VB-4-R script and uses literal paths.

| Check | Count |
|---|---|
| Preliminary: the reviewed candidate exists; HEAD differs from it in exactly `generated/draft/aix_isa_metadata.json`; the worktree is clean | 3 |
| Per file (`isa_encoding.json`, `aix_isa_pkg.sv`, `aix_isa.h`): exists, non-empty, SHA-256 (64 hex digits, equal to `1db05dbf…96c3`, `31bbb21b…f7b0` or `d11e6bb7…28fc`), working-file blob, candidate blob | 5 × 3 |
| Per reference (`01f24a3`, `aaa21e95`): reference blob, then `git show` exit 0 with non-empty bytes and a `cmp` match | 2 × 2 × 3 |
| Pinned inputs (ERV-R2-1): at `C` and at HEAD, the blobs of the spec `2c75ee48…`, `isa_semantics.json` `b5cf1136…`, `test_s1c_semantics.py` `ed098d40…`, `test_s1c_spec_consistency.py` `cdb539f1…` (literal, from `a568909`) | 4 × 2 |
| Count check | 1 |

Pass means exactly 39 PASS lines and `VR-4: PASS`. A failed `mktemp` fails the run at once (ERV-R2-3). `make check-gen` (VR-3) separately confirms that the views equal
the generator's output.

## 5. Other consequences

- **Grants.** No lapse rule names E-RR (H-8). PA-1 to PA-3 and PZ-1 are unaffected; PA-5 is already superseded by
  E10 (`compiler-handoff-after-e13.md`).
- **E-S1D9.** If E-S1D9 is applied later and changes valid-region or `P-ready` meaning, 10.3 (c) is re-checked
  (H-3).
- **Date (ERV-6).** `DATE` in the script is the UTC date of the application commit. If application happens on a
  later date, it is re-set, re-applied from the base and delta-reviewed.

## 6. Bounded validation request (for a separate owner authorization after H-4; not executed)

**Commit chain.**
1. Reviewed candidate `C` (revision 2, after delta review and H-4 confirmation).
2. VR-1 runs on `C` with a clean tree. Its output is committed as `C+1`, which contains the draft only.
3. VR-2 to VR-4 run on `C+1`, with a clean tree.

| # | Command (exact) | Expected | Stop if |
|---|---|---|---|
| VR-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0; only `generated/draft/aix_isa_metadata.json` changes (old SHA-256 `ee8ca1b9…4721`). Its delta is exactly: envelope `specification_revision` and `semantics.specification_revision` v0.1.0-E13 → v0.1.0-E14; `sources[isa_semantics.json].sha256` `87ae68f9…a9ae5` → `8502cdc5…7baf1`. The new export hash is recorded, not predicted | any other change |
| VR-2 | `make test` | exit 0; last line `^166 passed in [0-9.]+s$`; no failed, error, skipped, xfailed, xpassed, warning or deselected count | anything else |
| VR-3 | `make check-gen` | exit 0 | non-zero |
| VR-4 | `bash docs/isa-s1/release-prep/e-rr/vr4.sh <C, literal>` with the output and the exit status appended to the log | 39 PASS lines, `VR-4: PASS`, exit 0 | any FAIL |

**Stop rule.**
- Each step runs once.
- The first deviation stops the work.
- There is no retry and no in-budget repair.
- A merge to main is a further owner decision.

## 7. Review dispositions (revision 1 review, `e-rr/review-record.md`)

| # | Severity | Disposition |
|---|---|---|
| ERV-1 | blocking | **corrected:** publication and consumption are excluded (W-3, W-6); "a later token arrival" is replaced by the completion of pre-fault work (W-4) |
| ERV-2 | significant | **corrected:** fetch and front-end execution of control instructions are excluded (W-3, W-6) |
| ERV-3 | significant | **corrected:** §2.1 lists every 10.1, 10.2 and 10.4 difference; §2.2 pins the exact text; "application" is defined; any later change returns to H-4 |
| ERV-4 | significant | **corrected:** the 10.5 scope sentence names §10; declared; asserted in the test |
| ERV-5 | significant | **corrected:** `vr4.sh` is committed with literal paths; the VR-1 delta and the commit chain are preregistered |
| ERV-6 | minor | **corrected:** the date convention is stated (§5) |
| ERV-7 | minor | **corrected:** renumbering is stated (§1) |
| ERV-8 | minor | **corrected:** the item 1, "Nothing but reset" and 10.5 assertions are added; the extra newline is removed |
| ERV-9 | editorial | **corrected:** the §2 table separates the synchronization events |

Revision 2 delta review (gate "yes" for the H-4 submission; "no" for the validation request until ERV-R2-1):

| # | Severity | Disposition |
|---|---|---|
| ERV-R2-1 | significant | **corrected:** `vr4.sh` checks the four reviewed inputs at `C` and at HEAD (8 checks; 39 PASS lines in all) |
| ERV-R2-2 | minor | **corrected:** the commit is written literally (§2.2) |
| ERV-R2-3 | minor | **corrected:** `mktemp -d` with no path, checked |
| ERV-R2-4 | editorial | **not changed:** "fetched or dispatched (§8.6.1)" cites §8.6.1 for dispatch only. The text is inside H-4's set and pinned, so changing it now would re-open the pin. It is left for the architecture's H-4 response |
