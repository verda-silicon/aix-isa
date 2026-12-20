# M1: metadata-only corrective unit after E16

**Status:** reviewed candidate `C` (`e5717df`; non-author static review in §5, gate yes). EV-1M to EV-4M all met: `validation/README.md`. Base: main `46b8ceefdca73dd6294efae8153d6ae19cf47aff`
(v0.1.0-E16). Branch `isa-s1/m1-metadata-maintenance`.

**Authority:** owner work package WP21 item 1. This is a metadata-only correction of the two minor issues recorded at
E16 integration (`docs/isa-s1/e16/integration-record.md` EA-4 on `isa-s1/e16-candidate` `dda8af8`; review records
ERV16-3 and ERV16-4 in `docs/isa-s1/e16/E16-candidate.md`).

**Not an erratum.** The specification is unchanged: blob `8511158d…`, revision v0.1.0-E16. No erratum number is used,
and new errata still start at E17. Schema 0.2.0, `isa_encoding.json`, encoding version 1, `ISA_VERSION` 0.1.0 and
the SV and C views are all unchanged.

**Not broadened.** This unit establishes no legality for partial tiles, zero extents other than E11's N = 0, masked
forms, `row0 ≠ 0`, `wide = 1`, or `MMA.T` with T_K ≠ T_N. No status, `open` list, basis, kind, case, domain or effect
changes. Only free text changes: one open-item note, two constraint statements and six fact notes.

## 1. Changes (`apply_m1.py`, run once with `python3 -I`; input SHA-256s pinned)

| # | Node | Before | After |
|---|---|---|---|
| M1-1 | `open_items/TS-3/note` | "…with row0 = 0, wide = 0 and full operands, acc is left full (described constraint full-tile-closure)." | MMA with row0 = 0, wide = 0 and full operands, **and MMA.T with full operands only when T_K = T_N (§5.4)**, leave acc full. Nothing is narrowed for MMA.T with T_K ≠ T_N, for MMA.MASKED, or for any other operand form. |
| M1-2a | `MMA` `full-tile-closure` | "An MMA with N = 0 has no full b (n-zero-zero-work applies)." | …has no full b, **so this constraint does not apply to it**. It is legal zero work **only where the condition of constraint n-zero-zero-work holds (E11 item 1: the same instruction with N ≥ 1 is legal and its semantics are established)**; this constraint establishes no form for it. |
| M1-2b | `MMA.T` `full-tile-closure` | the same sentence for MMA.T | as M1-2a, with E11 item 1's **T_K = T_N** added |
| M1-3 | `acc` `extent` note and `valid_region` note of `MMA`, `MMA.T`, `MMA.MASKED` (6 notes) | "When N = 0 (constraint n-zero-zero-work) no element is written / the valid region is unchanged (E11)." | "**Where constraint n-zero-zero-work applies (E11 item 1: N = 0, [T_K = T_N, and] the same instruction with N ≥ 1 is legal and its semantics are established)**, …(E11). This note establishes no form: E11 establishes nothing for MMA.MASKED, row0 ≠ 0, wide = 1, M = 0 or partial-tile operands, beyond the case N = 0 of a form that is otherwise established." |
| M1-4 | `tests/test_s1c_semantics.py` | — | new test `test_m1_ts3_and_n_zero_wording_keep_their_conditions` (positive and absence pins; unchanged statuses, open lists and bases) |

The script asserts four things:
- exactly these 9 JSON paths change;
- every node except `note` and `statement` fields is equal before and after;
- the replaced strings occur once each;
- the cited specification sentences occur verbatim once each.

It also runs a data-only replica of the new test on the produced JSON before writing.

**M1-3 is disclosed as an extension.** The owner named "the full-tile constraints". The six notes repeat the same
unconditional "When N = 0 (n-zero-zero-work) …" form, on facts that are **unresolved** (TS-3). Read alone, such a note
says "unchanged" without a condition. The WP19 standing rule forbids an unresolved field implying "unchanged", so the
author treats them as the same issue class. The reviewer is asked to accept or reject M1-3 separately (MR-Q1). If it is
rejected, the unit is reduced to M1-1, M1-2 and the matching part of M1-4 before any execution.

## 2. Normative clause correspondence

| New text | Specification clause (unchanged, verbatim match asserted by the script) |
|---|---|
| "MMA.T with full operands only when T_K = T_N (§5.4)" | §2.1 item 4: "For `MMA.T` this rule needs T_K = T_N (§5.4)." |
| "MMA with row0 = 0, wide = 0" | §2.1 item 4: "`MMA` and `MMA.T` with `row0 = 0` and `wide = 0` …" (MMA.T has neither field, §5.4) |
| "Nothing is narrowed for … MMA.MASKED" | §2.1 item 4 names `MMA` and `MMA.T` only |
| "Nothing is narrowed for MMA.T with T_K ≠ T_N" | §5.4 *MMA.T*: "When T_K ≠ T_N, the shapes `MMA.T` accepts are not specified in v0.1." |
| "the same instruction with N ≥ 1 is legal and its semantics are established" | E11 item 1: "**only where the same instruction with N ≥ 1 is legal and its semantics are established by the other provisions of this specification.**" |
| "T_K = T_N" (MMA.T) | E11 item 1: "For `MMA.T` it applies only when T_K = T_N. For `MMA.T` with T_K ≠ T_N it states nothing." |
| "E11 establishes nothing for MMA.MASKED, row0 ≠ 0, wide = 1, M = 0 or partial-tile operands, beyond the case N = 0 of a form that is otherwise established" | E11 item 1, last bullet (same list, same qualifier) |
| "so this constraint does not apply to it" | §2.1 item 4 requires `b` full; with N = 0 the valid region of `b` is not `[T_K, T_N]` (§2.1 *full*) |

## 3. Consumer interpretation

| Reading a consumer could draw from the old text | Old | New |
|---|---|---|
| "Any MMA/MMA.T with N = 0 is legal zero work" (from "n-zero-zero-work applies") | possible | excluded: legal only under E11 item 1's condition |
| "MMA.T with T_K ≠ T_N and N = 0 is zero work" | possible | excluded: T_K = T_N stated |
| "TS-3 is narrowed for every MMA.T" | possible | excluded |
| "MMA.MASKED / row0 ≠ 0 / wide = 1 with N = 0 leaves the valid region unchanged" (6 notes) | possible | excluded unless that form is otherwise established |
| The facts become machine-usable | no (unresolved, TS-3) | no: status and `open` unchanged |

A consumer still learns only what E11 and E16 state. The notes and statements add no permission.

## 4. Preregistration (one execution each; nothing retried)

| # | Command (from the repository root; own `bash` invocation; exit captured; log outside the repository) | Runs on | Criterion met | Stop on |
|---|---|---|---|---|
| EV-1M | `PYTHONPATH=python python3 -m aix_isa export-metadata` | `C` (this record with its review) | exit 0. Only `generated/draft/aix_isa_metadata.json` changes, from `d4cb82d4…8b8f` to **`b54553b761a424115e06d3b9c8ecdfc41e4c871bcd8a6e859c1505adc6a7698f`** (predicted by `apply_m1.py`; `derived`, `encoding`, revision unchanged). The output is committed as `C+1` | anything else |
| EV-2M | `PYTHONPATH=python python3 -m pytest -q` | `C+1` | exit 0, **`171 passed`**, no other result class (170 at main + 1 new, unparametrized) | anything else |
| EV-3M | `make check-gen` | `C+1` | exit 0 | anything else |
| EV-4M | `bash docs/isa-s1/m1/ev4m.sh <C, literal>` | `C+1` | 48 PASS, 0 FAIL, `EV-4M: PASS`, exit 0 | anything else |

Each check is launched only after the previous log has been read and its criterion found met. If one fails, its log is
kept, no dependent check is launched, and nothing is merged. The test inventory is verified statically before EV-2M
(count of `def test_` and parametrizations against main's 170), not by a collection run.

**Integration (conditional):** if EV-1M to EV-4M are all met, `C+2` (the ledger) is merged `--no-ff` into main. The
merged tree must equal `C+2`. The merge commit and every push carry `[skip ci]`.

## 5. Non-author static review (of `b85f88b`; recorded here, nothing executed)

The reviewer was a separate agent, not the author. It ran nothing budgeted: no pytest, `make`, `aix_isa` or
`ev4m.sh`. It changed nothing.

| # | Finding | Severity | Disposition |
|---|---|---|---|
| MRV-1 | Clause correspondence: every changed string matches §2.1 item 4, §5.4 and E11 items 1, 3 and 4. The words "by the other provisions of this specification" are dropped, but the cross-reference to `n-zero-zero-work` carries the full condition | none | none needed |
| MRV-2 | No broadening: only conditions are added. No status, `open` list, basis, kind, case, domain or effect changes. `MMA.MASKED` gains nothing | none | — |
| MRV-3a | The TS-3 sentence "Nothing is narrowed for … any other operand form" could be read as denying E11 item 4's conditional N = 0 statement. It errs conservatively and grants nothing. "E16 narrows nothing for …" would be more precise | minor | **not fixed**: fixing it changes the pinned blobs and the prediction, and needs a new review. Recorded as a known minor for a later metadata revision |
| MRV-3b | "MMA.T with full operands only when T_K = T_N" could be over-read as making T_K ≠ T_N illegal. The next sentence prevents that reading | none | — |
| MRV-4 | MR-Q1: **accept M1-3**. It is the same defect class, on unresolved TS-3 facts including `MMA.MASKED`, which E11 excludes. It only narrows | none | **M1-3 accepted** |
| MRV-5 | The new test passes on the produced data (exec'd against `b85f88b`) and fails on `46b8cee`. It pins only the prefix of the limit sentence, not each listed form | minor | **not strengthened** (same reason as MRV-3a); acceptable as is |
| MRV-6 | Test inventory, by AST count: 170 at `46b8cee`, 171 at `b85f88b` | none | EV-2M expects 171 |
| MRV-7 | Export hash recomputed without `aix_isa`: `b54553b7…698f` matches the prediction. `build_export` has no timestamps, and `access_summary` reads only unchanged facts | none | — |
| MRV-8 | `ev4m.sh` differs from `ev4r.sh` only in labels, pins and references. 47 + 1 checks; pins verified | none | — |
| MRV-9 | The record's citations, counts and hashes are confirmed. The review must be recorded before EV-1M, and this commit is that `C` | none | this commit |

**Gate: yes.**
