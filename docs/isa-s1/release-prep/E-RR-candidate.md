# E-RR candidate (erratum E14): application diff, tests, view-correspondence plan, validation request

**Status. Candidate only: not validated, not accepted, not merged.**
- **Branch.** `isa-s1/e-rr-candidate`, from main `01f24a3` (v0.1.0-E13), the exact applied revision.
- **Gates.** A non-author review (`e-rr/review-record.md`) and **architecture confirmation under `aix-arch` docs/161
  H-4** are both required before any validation or merge. No validation was run: the bounded request in §6 needs
  its own owner authorization.

## 1. Basis

| Item | Pin |
|---|---|
| Wording basis | `../application/reset-erratum-reconciled.md` §3 (`a5ba351`, reproduced at `f4380312`): §10.1 to §10.5, RR-D1 to RR-D6 |
| Architecture | `aix-arch` `44a9dd77` (`arch/contract-coordination-r5`) `docs/161` §6: RRH-1 (10.2 item 2 applies to `TOKEN_TIMEOUT`; the stop is latched; nothing but reset ends it; `start` has no effect; status unchanged; no `FINISH` succeeds), RRH-2 (FL-1 halt latched by the fault, not derived from the counter: an RTL design obligation), RRH-3 (core-local boundary confirmed; RSH-S1 to RSH-S4 separate), RRH-4 handoff H-1 to H-9; earlier `docs/153`, `docs/155` CCR-9, `docs/157` ERN-6/ERN-8, `docs/159` XST-16 |
| Number | **E14**: the next free number (H-2); E-S1D9 is not applied (H-3) |

## 2. Owner requirement G-1b and the wording changes it needs

**G-1b (owner).**
- The architectural stopped/fault state persists until the specified reset.
- Neither of these clears that state, or permits new dispatch, issue, synchronization or a successful `FINISH`:
  - a change in an internal timeout counter;
  - another `start` without reset.
- Permitted draining of already-launched work stays separate.
- No internal RTL signal becomes normative.

The reconciled basis already covers time, "expiry or clearing" of a counter, `start` and status reads (item 2), and
"no fetch, issue or retirement" after `start` (item 4). **Dispatch, which §8.6.1 defines separately from issue
("the front end placing an instruction in its queue"), is not covered**, and nor are counter reload or wrap. The
candidate therefore changes two items:

| Item | Basis text | Candidate text | G-1b part |
|---|---|---|---|
| 10.2 item 2 | "no instruction issues, no `PUSH` or `POP` retires, and no `FINISH` succeeds. Nothing but reset ends this state: not the passage of time, not the expiry or clearing of an internal counter, not `start`, and not a read of the status word." | "no instruction **is dispatched (§8.6.1) or** issues, no `PUSH` or `POP` retires, and no `FINISH` succeeds. Nothing but reset ends this state: not the passage of time, not **any change of an internal counter (its expiry, clearing, reload or wrap), not a later token arrival or completion,** not `start`, and not a read of the status word. **An instruction issued before the fault may complete or be abandoned (§10.4); that is not issue and does not end the stop. How an implementation holds the stop is not specified.**" | persistence; counter changes; no dispatch, issue or synchronization (`PUSH`/`POP` retirement); no `FINISH`; draining kept separate; no signal made normative |
| 10.2 item 4 | "no fetch, issue or retirement occurs" | "no fetch, **dispatch,** issue or retirement occurs" | `start` without reset permits no dispatch |

- **The change is a strengthening.** It follows the RRH-1 (a) to (d) reading: "expiry, clearing, reload or wrap of
  the idle counter", "a later token arrival, completion", "no fetch, issue or retirement".
- **H-4 applies to it**: "any change to 10.1, 10.2 items 1 to 4 or 10.4 against the basis returns to the
  architecture before application". **This candidate cannot be applied until the architecture confirms the two item
  changes.**
- 10.1, 10.2 items 1 and 3, 10.3, 10.4 and 10.5 are the basis text unchanged, apart from editorial changes: section
  headings and the "(§10.2)" cross-reference in 10.4.

**Preserved.**
- **The core-local recovery boundary** (10.4, unchanged).
- **The system obligations.** 10.5 is unchanged, and RSH-S1 (memory-write quiescence), RSH-S2 (resource
  authorization and release), RSH-S3 (descriptor and register reinitialization) and RSH-S4 (buffer ownership and
  retry holds) stay outside the ISA and are not discharged.
- **The RTL obligation.** How the halt is held is not specified. Under RRH-2, a persistent halt latched by the fault
  is an RTL design obligation (FL-1, the RTL owner's). No conformance is claimed: SR-4 to SR-6 stay predicted
  non-conformances.

## 3. Exact application diff (by `e-rr/apply_e_rr.py`; logged in the commit)

| File | Change |
|---|---|
| `spec/aix-isa-v0.1.md` (base SHA-256 `944d8eff…0eb3`) | revision line v0.1.0-E14 after the E13 line; the §10 stop sentence cites "§10.1 to §10.4, erratum E14"; new `### 10.1` to `### 10.5` after the `UNORDERED_DRAM_ACCESS` paragraph; the §16 numbering note "E14 defines v0.1.0-E14. New errata start at E15."; the §16 row E14 after E13 |
| `python/aix_isa/data/isa_semantics.json` | `specification_revision` v0.1.0-E13 → v0.1.0-E14 **only**. H-5: no metadata representation of E-RR is added. `fault_classes` is unchanged: no fault code or class changes. The bump is required because `test_specification_revision_matches_the_specification` binds the two |
| `tests/test_s1c_semantics.py` | envelope assertion v0.1.0-E13 → v0.1.0-E14 (same strength) |
| `tests/test_s1c_spec_consistency.py` | **new** `test_e14_fault_latching_is_stated_in_section_10`: the five headings; `TOKEN_TIMEOUT` included; the no-dispatch, no-issue, no-`PUSH`/`POP`, no-`FINISH` sentence; the counter sentence; draining separate; stop holding unspecified; item 4's no-dispatch; the core-only boundary |
| `generated/draft/aix_isa_metadata.json` | **not regenerated** (stale until VB-1); `test_export_is_deterministic_and_the_committed_draft_is_current` fails until then, by design |
| encoding, codec, SV/C views | **unchanged** |

**Expected test count: 166** (165 + 1). This is a static count, and the new test was checked by an author replica
(not evidence).

## 4. Generated-view correspondence plan

- E14 changes no instruction, opcode, field, edge, fault code, status-word field or encoding.
- Therefore `isa_encoding.json` `1db05dbf…96c3`, `aix_isa_pkg.sv` `31bbb21b…f7b0` and `aix_isa.h` `d11e6bb7…28fc`
  must be byte-identical to main `01f24a3`.
- They are checked with a VB-4-R-style script: literal paths, existence, a non-empty 64-hex SHA-256, blob identity
  and a `cmp` against `01f24a3` and `aaa21e95`.
- `make check-gen` confirms that the views equal the generator's output.

## 5. Other consequences

- **Grants.** No lapse rule names E-RR (H-8). PA-1 to PA-3 and PZ-1 are unaffected; PA-5 is already superseded by
  E10.
- **E-S1D9 order.** If E-S1D9 is applied later and changes valid-region or `P-ready` meaning, 10.3 (c) is re-checked
  (H-3).

## 6. Bounded validation request (for a separate owner authorization; not executed)

On the candidate commit, after the review gate and H-4 confirmation, the worktree clean:

| # | Command | Expected | Stop if |
|---|---|---|---|
| VR-1 | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0; only `generated/draft/aix_isa_metadata.json` changes; then committed as produced | anything else |
| VR-2 | `make test` | exit 0; last line `^166 passed in [0-9.]+s$`; no failed, error, skipped, xfailed, xpassed, warning or deselected count | anything else |
| VR-3 | `make check-gen` | exit 0 | non-zero |
| VR-4 | the correspondence script of §4 (literal paths; every check PASS) | all PASS | any FAIL |

Each runs once. No retry and no in-budget repair; the first deviation stops the work. Merge to main is a further
owner decision.
