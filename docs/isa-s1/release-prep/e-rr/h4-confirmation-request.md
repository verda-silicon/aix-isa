# E-RR (E14): H-4 confirmation request and gate status

Status: **H-4 gate not met. Stopped at gate 1.** No validation (VR-1 to VR-4) was run. Nothing was applied or merged.

Base: `isa-s1/e-rr-candidate` at `ba9f7ddf`; E13 main `01f24a3`. The E13 integration record, VB-4-R 36/36
included, is accepted by the owner; the original VB-4 failure stays preserved (`isa-s1/implementation`
`docs/isa-s1/migration/e13-execution/validation/`).

## 1. What H-4 requires and what exists

`aix-arch` `docs/161` RRH-4, H-4: any change to 10.1, 10.2 items 1 to 4 or 10.4 against the basis returns to the
architecture before application. The owner's gate: Architecture's **explicit confirmation of the exact E14 text**
pinned in `E-RR-candidate.md` §2.2.

`aix-arch` was read (read-only) at every remote branch after fetch. The latest record is `docs/163` (r6,
`ee1295cf`, branch `arch/contract-coordination-r6`). Its IRC-3 gives the architecture's reading of G-1b: item 2
holds when, for every continuation of inputs from the fault until reset, no instruction issues, no `PUSH`/`POP`
retires and no `FINISH` succeeds; an internal signal is not an ISA criterion; "a change to item 2 returns here
(H-4)". r6 was written before the E14 candidate (it still records VB-4-R as pending). **No `aix-arch` record
names `a568909`, the spec blob `2c75ee48`, the span SHA-256 `74e38003…`, or E14's revision 2/2a text.** IRC-3
is a reading of the basis, not a confirmation of this text, and the E14 wording goes beyond it (W-3, W-6 below).
Architecture's confirmation cannot be produced in this repository.

## 2. The exact text submitted for confirmation (rechecked statically, unchanged)

| Pin | Value | Recheck |
|---|---|---|
| Commit | `a56890968d68a6ba2c60c08aa18be5cb8c66935c` | present on `isa-s1/e-rr-candidate` |
| Spec blob | `2c75ee48147a74d786b249784602c99c539e3f20` | identical at `a568909` and at `ba9f7dd` (later commits docs-only: candidate record, review record, `vr4.sh`) |
| §10.1 to §10.5 bytes | from `### 10.1 Scope (erratum E14)` up to, not including, the `\n---` that ends §10 | 4411 bytes, SHA-256 `74e3800310eb1c05645d7f845f380bcb0b04805d632c7a93dc70f4c18909c520`, recomputed |

The difference list from the basis is `E-RR-candidate.md` §2.1, W-1 to W-8. The H-4-relevant normative ones:
W-3 (item 2 first sentence: adds fetch, dispatch, front-end execution of control instructions, `PUSH`
publication, `POP` consumption), W-4 (item 2 "nothing but reset ends this state" list), W-5 (pre-fault work may
complete or be abandoned; how the stop is held is not specified), W-6 (item 4: no fetch, dispatch, front-end
execution, issue, publication, consumption or retirement).

## 3. The two items to resolve with the confirmation (no wording change proposed)

**Q-1 Fetch/dispatch citation (ERV-R2-4).** Item 2 reads "no instruction is fetched or dispatched (§8.6.1)".
§8.6.1 defines dispatch ("the front end placing an instruction in its queue") and no event called fetch. The
spec does not define "fetch" for the instruction stream; its only other use is the DMA (§5, "the DMA may fetch in
any order"). "fetch" was already in the basis item 4 ("no fetch, issue or retirement occurs"), so W-3 and W-6 do
not introduce the term. Recommended disposition, **confirm as is with the reading recorded**: §8.6.1 is cited
for "dispatched"; "fetched" has its ordinary meaning, the front end reading the instruction stream (§1, "a linear
instruction stream, partitioned by the front end"). The prohibition only restricts the core. It adds no DRAM,
host or system obligation, and dispatch and front-end execution are already forbidden. If Architecture prefers
the citation changed (e.g. "fetched (§1) or dispatched (§8.6.1)"), that is a change inside H-4's set: it needs a
new revision, the static delta review and a new exact H-4 confirmation before validation.

**Q-2 Pre-fault completion or abandonment.** Item 2: "An instruction issued before the fault may complete or be
abandoned (§10.4); that is not issue and does not end the stop." 10.4: "which is implementation-defined".
Reading for confirmation:
- It is a **permission**, not a promise. Nothing in §10 requires a pre-fault `STORE.*` to complete or to not
  complete. 10.3 (e) keeps the bytes of an incomplete store unspecified (§8.6.5), and 10.4/10.5 state no
  memory-write quiescence. **The system-memory contract is not extended**: memory-write quiescence, resource
  release, coherence and reinitialization stay with RSH-S1 to RSH-S4 (10.5). A later program observes earlier
  stores only as §8.6.6 states, which needs a successful `FINISH`, and none can follow the fault.
- `PUSH` and `POP` have no issue event, so the permission does not cover them. A token published before the fault
  stays held; no publication, consumption or retirement occurs until reset, after which 10.3 (b) empties every
  FIFO. (Review record, revision 2 delta.)
- Completion or abandonment of pre-fault work does not end the stop and is no evidence of recovery. Only
  the completion of reset is the recovery boundary (10.4).

Neither item requires a text change. If Architecture's confirmation changes any normative wording, the same
procedure as Q-1 applies before any validation.

## 4. Static prerequisite checks done now (for the validation release; no execution)

| Check | Result |
|---|---|
| Erratum number | main `01f24a3` §16 says "New errata start at E14", the last row is E13, and E-S1D9 is not applied, so **E14 is the next free number** (ERN-2; `docs/164` XOM-14 "E14 before E-S1D9"). |
| Application date | `apply_e_rr.py` `DATE = "2026-12-20"` (UTC convention). The UTC date at this check is 2026-12-20, which matches. If application falls on a later UTC date, changing `DATE` changes the §16 E14 row, and so the spec blob and every pin derived from it. That is a prerequisite change that needs its own delta review before execution. The span SHA excludes §16, so H-4 is unaffected. |
| main divergence | `origin/main` = `01f24a3`, no commit since the E13 integration. |
| Candidate chain | spec blob unchanged `a568909` → `ba9f7dd`; VR-4 pins (revision 2a) unchanged. |

## 5. To proceed

1. Architecture records an explicit H-4 confirmation in `aix-arch` naming `a568909`, the spec blob `2c75ee48…`
   and the span SHA-256 `74e38003…`, with its answers to Q-1 and Q-2.
2. If the text is confirmed unchanged, the ISA owner releases VR-1 to VR-4 exactly as in
   `E-RR-candidate.md` §6. Each runs once and the release stops at the first failure.
3. If any normative wording changes: a new revision, the static delta review, then a new exact H-4 confirmation.
