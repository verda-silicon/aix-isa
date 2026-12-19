# Erratum proposal: instruction-visible fault latching, reset and recovery

> **Later:** reconciled with architecture docs/153: `../application/reset-erratum-reconciled.md`.

**Status. Proposed wording, for wording review. Not applied, not accepted.** Separate from E10, E11, K-3, VFILL,
the tile-write ordering clarification and S1-c.

- **Inputs** (`git show` / `git ls-remote`, not modified):
  - `aix-arch` `e2d27278` (`arch/reset-recovery-boundary-assessment`), `docs/150`: RRN-1 to RRN-8, RRA-1 to
    RRA-11, RRP-1 to RRP-10, RVM-1 to RVM-6, decisions RRD-1 to RRD-4 requested.
  - **The subsequent architecture decision record is not available.** `git ls-remote origin` in `aix-arch` shows
    no commit after `e2d27278` on that branch or any other. This proposal follows the owner's direction for its
    content and docs/150's proposals; it is to be rechecked against the decision record when it exists.
  - `aix-rtl` `36d43e4`: `docs/rtl-e8/reset-recovery.md` (SR-1 to SR-4, R-1 to R-4), `reset-recovery-handoff.md`.
  - The coordination record `../reset-recovery-coordination.md` (`43ec4e0`, RC-1 to RC-8), kept as the record.
- **Base.** v0.1.0-E9 (main `6783f6a`), §8.3, §8.4, §8.6.5, §8.6.6, §10.
- **Kind.** A **semantic clarification** of §10's host protocol. Not editorial: it closes behaviour E9 leaves
  undefined (RRA-3, RRA-4, RRA-5).
- **Unchanged.** No instruction, opcode, field, edge, encoding or fault code; no status-word layout.

## 1. Owner directions taken into the text

| # | Direction | Proposed item | docs/150 |
|---|---|---|---|
| RS-1 | Latched hardware fault status | 10.2 items 1, 2 | RRP-1, RRP-3 |
| RS-2 | Reset-only recovery | 10.2 item 3 | RRP-5 |
| RS-3 | `start` after a fault has no effect | 10.2 item 4 | RRP-4 |
| RS-4 | Empty queues and token FIFOs after reset | 10.3 (b) | RRP-6 (b) |
| RS-5 | Empty valid regions and cleared `P-ready` after reset | 10.3 (c) | RRP-6 (c) |
| RS-6 | No stale effects after the defined recovery boundary | 10.3 (a), 10.4 | RRP-6 (a), RRP-7 |
| RS-7 | No rollback of completed stores | 10.3 (e) | RRP-6 (e), RRN-6 |
| RS-8 | No ISA claim of memory-controller quiescence, system-resource release or host coherence | 10.5 | RRP-8, RRP-9 to system integration |

## 2. Proposed text (new §10.1 to §10.5, after the fault table)

> **10.1 Scope** (erratum E-RR). §10.2 to §10.4 apply to every hardware fault code of §10, `TOKEN_TIMEOUT` included.
> They do not apply to the simulator-only codes (`UNTOKENED_READ`, `UNTOKENED_WRITE`, `VALID_MISMATCH`,
> `ACC_NOT_CONVERTED`), to the diagnostic `UNORDERED_DRAM_ACCESS` or any other checker diagnostic, or to the
> verdicts of a debug checker.
>
> **10.2 Fault latching and recovery.**
> 1. *Latched status.* After a hardware fault, the status word that identifies it remains readable and unchanged
>    until reset. If several faults become visible in the same cycle, one of them is reported; which one is
>    implementation-defined but deterministic.
> 2. *Latched stop.* From the fault until reset, the core stays stopped: no instruction issues, no `PUSH` or `POP`
>    retires, and no `FINISH` succeeds. Nothing but reset ends this state: not the passage of time, not the expiry
>    or clearing of an internal counter, not `start`, and not a read of the status word.
> 3. *Reset is the only recovery.* v0.1 defines no other recovery or acknowledge operation. A program is not resumed
>    after a fault. It may be started again from its beginning after reset (§10.4).
> 4. *`start` after a fault.* A `start` after a hardware fault and before reset has no effect: no fetch, issue or
>    retirement occurs, and the status word is unchanged.
>
> **10.3 State after reset.** When reset has completed:
> - (a) the control state is initial: the front end, the queues and the units hold no instruction and no pending
>   work, and the status word reports no fault and no completion;
> - (b) every queue and every token FIFO is empty; no token, queue entry or completion from before reset is
>   observable;
> - (c) every tile's valid region is empty, and no tile is `P-ready`;
> - (d) scratchpad element values, the descriptor table and the registers `R0` to `R15` are unspecified: neither
>   guaranteed preserved nor guaranteed cleared. This is not a confidentiality property. The host writes the
>   descriptor table and every register a program uses before `start`;
> - (e) reset does not change DRAM. Stores that completed before the fault remain, bytes that an incomplete store
>   may have modified remain unspecified (§8.6.5), and nothing is rolled back.
>
> **10.4 Recovery boundary.** The completion of reset is the recovery boundary. An instruction issued before a fault
> may complete or be abandoned; which is implementation-defined. No instruction issues after the fault (§10.2).
> After the recovery boundary, no effect of any instruction issued before it, including internal activity of an
> instruction that had completed, is observable in tile state, token state, registers, the status word or the
> results of any later instruction. A program started after the recovery boundary begins at its first instruction,
> with the state of §10.3.
>
> **10.5 Outside the ISA.** This section states the core's architectural state only. It does not establish, and an
> implementation's conformance to it does not imply:
> - that DRAM writes of a faulted program issued to the memory system have completed, or will never be performed,
>   before a later program's first DRAM access (memory-controller or interconnect quiescence);
> - the release, reauthorization or scrubbing of any DRAM buffer, translation mapping, DMA channel share or other
>   core's resource;
> - any coherence, ordering or visibility with respect to the host, other cores or the system (§8.6.6), or the
>   usability of a faulted program's output.
>
> These are obligations of the system outside ISA v0.1. A later program on the same core observes an earlier
> program's stores only as §8.6.6 states, which requires a successful `FINISH`.

## 3. Consistency

| Clause | Consistent? | Note |
|---|---|---|
| §10 "the host reads status and resets" | yes | made precise |
| §8.3 `TOKEN_TIMEOUT` | yes | now latched like every hardware fault (closes RTL SR-4) |
| §8.6.5 | yes | 10.3 (e) restates it; no rollback |
| §8.6.6 | yes | 10.5 points to it; no cross-program guarantee after a fault |
| E11 (proposed) rule 4 (`P-ready` unspecified after a fault) and rule 7 (cross-program persistence unspecified) | yes | the fault leaves it unspecified until reset; 10.3 (c) then clears it. Rule 7's open clause would be settled for the reset case; E11 needs no change, and a note is added at application |
| K-3 clarification item 5 | yes | an N = 0 `MMA` has no effect after completion; 10.4 adds nothing for it (RTL SR-3) |
| F-1 containment (RTL, accepted) | yes | neither widened nor narrowed: 10.2 item 2 restates its stop, and drain-or-abandon is 10.4 |
| §8.4 checker diagnostics | yes | outside the scope (10.1) |

## 4. Semantic impact

| Change | Class | Who could become non-conformant | Note |
|---|---|---|---|
| Fault latched until reset; status unchanged | **newly established** | an implementation whose stop or status can be released other than by reset. **The v1 RTL after `TOKEN_TIMEOUT`** (SR-4: `start` clears `fault` and `idle_cnt`) [S] | RTL owner's evidence, not a basis |
| `start` after a fault has no effect | **newly established** | the same | was unspecified (RRA-4); no permission was inferred from SR-4 |
| Reset the only recovery | clarification of §10 | none | no new operation |
| State after reset (a)–(c) | **newly established** | an implementation leaving tokens, queue entries, valid regions or `P-ready` observable | matches the RTL's static reading |
| (d) unspecified scratchpad, descriptors, registers | clarification | none | no clearing obligation |
| (e) no rollback | restates §8.6.5 | none | — |
| Drain or abandon implementation-defined; no stale effect after the boundary | **newly established** (closes R-4 either way) | an implementation where pre-reset work lands after reset | — |
| 10.5 | clarification of scope | none | RRP-8, RRP-9 go to system integration |

## 5. Verification contract it enables (docs/150 RVM, recorded; nothing run)

| RTL control | Expected value under this text |
|---|---|
| RR-1 (fault during a `STORE`, reset, second program) | second program exact; no FIN before reset; incomplete-store bytes recorded as unspecified, never a pass criterion |
| RR-2 (`TOKEN_TIMEOUT`, reset, early `POP`) | no stale token satisfies the `POP` |
| RR-3 (K-3 stray fill, reset, `MMA`) | exact |
| RR-4 (fault, `start` without reset) | halted for every hardware fault class, `TOKEN_TIMEOUT` included; status unchanged. On the current RTL a predicted failure for `TOKEN_TIMEOUT` |
| RVM-5 (posted writes) | not an RTL criterion: §10.5 places it outside the ISA |

The harness change and build (R-1) remain the RTL owner's. Nothing is released here.

## 6. Decisions requested

| # | Decision | Recommendation |
|---|---|---|
| RRQ-1 | Accept the text of §2 as the reset erratum direction | accept, after rechecking against the architecture decision record on RRD-1 to RRD-4 |
| RRQ-2 | Multiple simultaneous faults: "implementation-defined but deterministic" selection | accept; a fixed priority would be a further decision |
| RRQ-3 | Registers `R0`–`R15` unspecified after reset (10.3 (d)) | accept (docs/150 RRP-6 (d)) |

## 7. Proposed §16 row

> | E-RR (number at application) | (date) | semantic clarification of the host protocol (§10; new §10.1–§10.5). No instruction, opcode, field, edge, fault code, status-word or encoding change | §10 said only that hardware faults stop all queues and the host reads status and resets. From this revision, for every hardware fault code: the status word and the stop are latched until reset, and nothing else (time, counters, `start`, status reads) releases them; `start` after a fault has no effect; reset is the only recovery and a program is restarted, never resumed. After reset the control state is initial, queues and token FIFOs are empty, every valid region is empty and no tile is `P-ready`; scratchpad data, descriptors and registers are unspecified; DRAM is unchanged and nothing is rolled back. Pre-reset work may complete or be abandoned, but none of its effects is observable after reset. Memory-system quiescence, system-resource release and host coherence are outside the ISA. Raised by the RTL owner (SR-4, R-2, R-4) and assessed by the architecture owner (docs/150). |
