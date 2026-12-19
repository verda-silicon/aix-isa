# Reset and recovery erratum (E-RR), reconciled with architecture docs/153

**Status. Reconciled wording, prepared as an independently reviewable change; not applied.** It takes the next free
erratum number at application (after E13, and after the S1-D9 package if that is applied first). Independent of
E10 to E13 and of the S1-D9 package. **No RTL conformance is claimed.**

- **Supersedes** `../closure/reset-recovery-erratum-proposal.md` (`145a809`) where they differ; that file is kept.
- **Inputs** (read only): `aix-arch` `7aa94583` (`docs/153`: RSH-1 to RSH-5, answers to RC-1 to RC-8, system
  obligations RSH-S1 to RSH-S4, RSH-D1 to RSH-D3), `e2d27278` (`docs/150`); `aix-rtl` `93887d27`
  (`reset-fault-latch-scope.md`: SR-4, SR-5, SR-6, FL-1).
- **Base.** v0.1.0-E13 candidate (no clause it touches is changed by E10 to E13); §8.3, §8.6.5, §8.6.6, §10.

## 1. Owner decisions in this round

| # | Decision | Text |
|---|---|---|
| RR-D1 | Reset is the only recovery | 10.2 item 3 |
| RR-D2 | Latched status and stop for **every** hardware fault, `TOKEN_TIMEOUT` included | 10.1, 10.2 items 1, 2 |
| RR-D3 | `start` after a fault has no effect | 10.2 item 4 |
| RR-D4 | Simultaneous faults: deterministic, implementation-defined selection | 10.2 item 1 (was RRQ-2) |
| RR-D5 | Descriptor table and registers unspecified after reset | 10.3 (d) (was RRQ-3) |
| RR-D6 | Local reset completion is distinct from memory-write quiescence and system resource release; those stay open system obligations | 10.4, 10.5 |

## 2. Reconciliation with docs/153

| docs/153 | `145a809` proposal | Reconciled |
|---|---|---|
| RSH-2: RRP-1, RRP-3, RRP-5, RRP-4, RRP-6 (a)–(c), (e) as ISA text | 10.2, 10.3 | **agreed**, unchanged |
| RSH-3: drain or abandon; no stale architectural effect after the recovery boundary; "no write it issued lands in architectural state" | 10.4 said no effect is observable "in tile state, token state, registers, the status word **or the results of any later instruction**" | **changed.** "Results of any later instruction" would include a later `LOAD` that reads DRAM a late posted write changed, which would claim memory-write quiescence (RSH-S1, open). 10.4 now limits the boundary to **core-local** architectural state (tiles and their attributes, tokens, queues, completions, registers, status word) and to results computed from that state. Whether a faulted program's DRAM write can land after the boundary is §10.5 / RSH-S1 |
| RSH-4, RSH-S3: descriptor and register reinitialization as a system obligation | 10.3 (d): unspecified; the host writes them | **agreed**; 10.5 names the host obligation as outside the ISA |
| RSH-5: no local reset releases or scrubs system resources; scratchpad persistence is not confidentiality | 10.3 (d), 10.5 | **agreed** |
| RC-4 / RSH-S1: write quiescence is a system requirement first | 10.5 | **agreed**, open |
| RC-8: status persists until reset; after reset no fault, no completion; status-read sequence is host interface | 10.2 item 1, 10.3 (a) | **agreed**; the read sequence stays outside |
| RC-2 settles E11's (now S1-D9 package) rule 7 cross-program clause | — | **noted**: after reset no tile is `P-ready` (10.3 (c)); the S1-D9 package's rule 7 already defers to a reset erratum |
| K-3: no K-3-specific text | none | **agreed** |
| RTL SR-5 (`start` clears the status word for every class) | not known at `145a809` | covered by 10.2 items 1 and 4. Static RTL reading only: the current tree is predicted not to meet them (SR-4, SR-5, SR-6). No conformance claimed; FL-1 is the RTL owner's |

## 3. Reconciled text (new §10.1 to §10.5, after the fault table)

> **10.1 Scope** (erratum E-RR). §10.2 to §10.4 apply to every hardware fault code of §10, `TOKEN_LEAK` and
> `TOKEN_TIMEOUT` included. They do not apply to the simulator-only codes (`UNTOKENED_READ`, `UNTOKENED_WRITE`,
> `VALID_MISMATCH`, `ACC_NOT_CONVERTED`), to `UNORDERED_DRAM_ACCESS` or any other checker diagnostic, or to the
> verdicts of a debug checker.
>
> **10.2 Fault latching and recovery.**
> 1. *Latched status.* After a hardware fault, the status word that identifies it remains readable and unchanged
>    until reset. If several faults become visible in the same cycle, one of them is reported; which one is
>    implementation-defined but deterministic for a given implementation and configuration.
> 2. *Latched stop.* From the fault until reset, the core stays stopped: no instruction issues, no `PUSH` or `POP`
>    retires, and no `FINISH` succeeds. Nothing but reset ends this state: not the passage of time, not the expiry
>    or clearing of an internal counter, not `start`, and not a read of the status word.
> 3. *Reset is the only recovery.* v0.1 defines no other recovery or acknowledge operation. A program is not resumed
>    after a fault. It may be started again from its beginning after reset.
> 4. *`start` after a fault.* A `start` after a hardware fault and before reset has no effect: no fetch, issue or
>    retirement occurs, and the status word is unchanged.
>
> **10.3 Core state after reset.** When reset has completed:
> - (a) the control state is initial: the front end, the queues and the units hold no instruction and no pending
>   work, and the status word reports no fault and no completion;
> - (b) every queue and every token FIFO is empty; no token, queue entry or completion from before reset is
>   observable;
> - (c) every tile's valid region is empty, and no tile is `P-ready`;
> - (d) scratchpad element values, the descriptor table and the registers `R0` to `R15` are unspecified: neither
>   guaranteed preserved nor guaranteed cleared. This is not a confidentiality property;
> - (e) reset does not change DRAM: stores that completed before the fault remain, bytes an incomplete store may have
>   modified remain unspecified (§8.6.5), and nothing is rolled back.
>
> **10.4 Recovery boundary.** The completion of reset is the recovery boundary of the core. An instruction issued
> before a fault may complete or be abandoned; which is implementation-defined. No instruction issues after the fault
> (10.2). After the recovery boundary, no effect of any instruction issued before it, including internal activity of
> an instruction that had completed, is observable in the core's architectural state: tiles and their attributes,
> tokens, queues, completions, registers and the status word, or in any result a later instruction computes from that
> state. The recovery boundary is a property of the core only. It does not state that DRAM writes the earlier program
> issued have completed or will never be performed (§10.5).
>
> **10.5 Outside the ISA.** This section states the core's architectural state only. It does not establish, and an
> implementation's conformance to it does not imply:
> - **memory-write quiescence:** that every DRAM write of a faulted program has completed, or will never be performed,
>   before a later program's first DRAM access;
> - **system resource release:** the release, reauthorization or scrubbing of any DRAM buffer, translation mapping,
>   DMA channel share or other core's resource, or the meaning of a faulted program's output buffers;
> - **host and system coherence:** any ordering or visibility with respect to the host, other cores or the system
>   (§8.6.6);
> - **reinitialization:** the host's writing of the stream, the descriptor table and the registers a program uses
>   before `start`.
>
> These are obligations of the system and host outside ISA v0.1. A later program on the same core observes an earlier
> program's stores only as §8.6.6 states, which requires a successful `FINISH`.

## 4. Open system obligations (not ISA; docs/153 §3)

| # | Obligation | Owner |
|---|---|---|
| RSH-S1 | memory-write quiescence before a later program's first DRAM access (posted writes included) | system integration |
| RSH-S2 | resource authorization and safe release; nothing released by a local reset | system resource manager |
| RSH-S3 | descriptor and register reinitialization by the host after reset, before `start` | host, runtime |
| RSH-S4 | buffer ownership and retry holds | system resource manager, runtime |

None is assigned to the core or the ISA, and none is closed by E-RR.

## 5. Semantic impact

| Change | Class | Who could become non-conformant (static reading, not evidence) |
|---|---|---|
| Status and stop latched until reset, every hardware fault | **newly established** | an implementation whose `start`, counters or status reads release the stop or clear the status. The RTL at `2f6ba8c` is predicted not to meet it (SR-4 for `TOKEN_TIMEOUT`, SR-5 for every class, SR-6 for `TOKEN_LEAK`) |
| `start` after a fault has no effect | **newly established** | the same |
| Reset the only recovery | clarification of §10 | none |
| Core state after reset (a)–(c) | **newly established** | an implementation leaving tokens, queue entries, valid regions or `P-ready` observable |
| (d) unspecified data, descriptors, registers | clarification | none |
| (e) no rollback | restates §8.6.5 | none |
| Drain or abandon; no stale core-local effect after the boundary | **newly established** (closes R-4 either way) | an implementation where pre-reset work changes core state after reset |
| §10.5 | scope clarification | none |

**Not claimed:** RTL conformance; that the RTL harness controls RR-1 to RR-6 pass; system write quiescence.

## 6. Proposed §16 row

> | E-RR (number at application) | (date) | semantic clarification of the host protocol (§10; new §10.1–§10.5). No instruction, opcode, field, edge, fault code, status-word or encoding change | For every hardware fault code (`TOKEN_TIMEOUT` and `TOKEN_LEAK` included), the status word and the stop are latched until reset, and nothing else (time, counters, `start`, status reads) releases them; if several faults are visible at once, one is reported by a deterministic implementation-defined choice. `start` after a fault has no effect. Reset is the only recovery; a program is restarted, never resumed. After reset the core's control state is initial, queues and token FIFOs are empty, every valid region is empty and no tile is `P-ready`; scratchpad data, descriptors and registers are unspecified; DRAM is unchanged and nothing is rolled back. Pre-reset work may complete or be abandoned, but none of its effects is observable in core state after reset. Memory-write quiescence, system resource release, host coherence and reinitialization remain outside the ISA. Raised by the RTL owner (SR-4, SR-5, R-2, R-4); architecture decisions docs/150, docs/153. |
