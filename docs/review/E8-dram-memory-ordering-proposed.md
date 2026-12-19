# Proposed erratum E8 — completion at sync points and DRAM memory ordering

> **Status banner (2026-12-18).** This proposal was **accepted with amendments** and applied as
> specification revision v0.1.0-E8. The normative text is `spec/aix-isa-v0.1.md` §8.6; where it differs
> from this document, the specification governs. Dispositions and amendments: `E8-decision-record.md`.
> Everything below the banner is the proposal exactly as reviewed at `dde0d79`, kept as history.

Status at review: **PROPOSED. Not accepted, not applied.** `spec/aix-isa-v0.1.md`, `python/`, `generated/` and the
version numbers are unchanged on this branch. This document is the immediate correctness deliverable;
the longer-term abstraction assessment is separate (`isa-abstraction-assessment.md`) and does not gate
it.

Answers the request for a ruling in `aix-compiler` `docs/isa-memory-visibility-handoff.md`.

## 0. Pinned sources

All sources were read, none executed, none modified.

| Repository | Revision | Used for |
|---|---|---|
| `aix-isa` | `773075f` (`main`) | `spec/aix-isa-v0.1.md` (v0.1.0, frozen), `python/aix_isa/model.py` |
| `aix-compiler` | `a1e8172` (`main`); remediation `03fd05c`, integration `0722bf5` | `docs/c2.1-r-report.md`, `docs/c2.1-r-streams.md`, `docs/c2.1-r-plan.md`, `docs/c2.1-int-report.md`, `docs/isa-memory-visibility-handoff.md`, `aixc/passes/tokens.py` |
| `aix-rtl` | `462245c` | `rtl/queue.sv`, `rtl/dma_store.sv`, `rtl/dma_load.sv`, `rtl/aix_core.sv`, `rtl/token_check.sv`, `test/tb_top.sv` |
| `tcta` | `701d777` | `sim/tcta/machine.py` (functional model), `sim/tcta/cycle.py`, `sim/tcta/timing.py` (cycle model) |
| `aix-sim` | `b35d2e6` | contains only a README title; see §6 |

"§" without a repository means `spec/aix-isa-v0.1.md` at `773075f`.

## 1. The exact specification gap

A kernel that stores a DRAM region and later loads overlapping bytes has the two accesses in different
queues (§1 table; E7 makes that table hardware). §1 gives no implicit order between queues. The compiler
orders the pair with a `STORE→LOAD` token (or `LOAD→STORE` for the reverse). Seven things the text does
not say make that token's meaning undefined:

| # | Missing statement | Where the text stops |
|---|---|---|
| G1 | A token is defined only over **tiles**. | §5.6: "a promise that the next tile the consumer was told about is ready (or free)". §8.1 gives `LOAD → STORE, STORE → LOAD` a scratchpad meaning only. §8.2 obligations 1 and 2 speak of tiles. |
| G2 | **Completion** of an instruction is never defined, and nothing says a `PUSH` waits for it. | §5.6: PUSH is "issued in `q_from`'s stream after the producing instruction" (stream position, not time). §8.5: a queue "retires every leading `PUSH`/`POP` that can proceed in the same cycle as its next work instruction". E3 addresses only cost. |
| G3 | **DRAM visibility** is never stated: that a completed `STORE.*` is observable by a later `LOAD.*`, or that a completed `LOAD.*` has finished sampling DRAM. | §5.1, §5.2 give the data transformation only. |
| G4 | The **scope** of a token is unstated: the one preceding instruction, or everything before the PUSH in that queue. | §8.2 obligation 1 says "once per write". The compiler's reduction and the simulator's check both use the cumulative reading (§5, §6 below). |
| G5 | §1's same-queue rule, "later instructions observe earlier ones", is not tied to DRAM (two overlapping `STORE.*`). | §1. |
| G6 | `FINISH`: "all queues drain" does not say every `STORE.*` has completed. | §5.7. |
| G7 | **Conformance** (§8.4) has no DRAM check, so a "conformant" kernel can read stale data. | §8.4 lists tile checks only. |

G7 is not hypothetical. The compiler's negative control
(`tests/test_producer_consumer.py::test_negative_control_the_unrepaired_stream_reads_stale_data_on_tcta`,
reported in `docs/c2.1-r-report.md` §1, §6) runs a stream with the dependency missing on TCTA `701d777`
with token checking on: status `ok`, all 4,096 elements of `Y` NaN. That observation is the compiler
owner's; it was not re-run here.

A related inconsistency, noted and deliberately not fixed here: §11.2 says "cross-core dependencies go
through DRAM", and the ISA has no mechanism that orders DRAM accesses of different cores (§4 E8.7, §9 U5).

## 2. Four events the text must keep apart

| Event | Proposed definition | What it does **not** imply |
|---|---|---|
| **Dispatch** | The front end places the instruction in its queue. | Anything about execution. |
| **Issue** | The queue hands a work instruction to its execution unit. In-order per queue. | That its effects exist. A `LOAD.*` that has issued may still be reading DRAM. |
| **Completion** | All architectural effects of a work instruction have taken place (E8.1). | Retirement of the program. Visibility outside the core. |
| **Retirement** | Of a `PUSH`: its token is in the edge FIFO. Of a `POP`: it has dequeued a token. Of the program: `FINISH` writes status (E8.6). | — |

Memory visibility is a property of **completion**, not of issue and not of token delivery in itself. A
token establishes visibility only because E8.2 ties the PUSH's effect to completion, and E8.5 ties
completion to visibility.

## 3. Is the existing mechanism sufficient? Yes; no new instruction, edge or encoding

- Every DRAM read is a LOAD-queue instruction and every DRAM write a STORE-queue instruction (§1, §5.1,
  §5.2, `model.QUEUE_OF`). A cross-queue DRAM conflict is therefore always LOAD against STORE.
- Both edges are legal: §8.1 last row; `model.EDGES` contains `(LOAD, STORE)` and `(STORE, LOAD)`.
- Write-after-write is always within the STORE queue, so it needs a same-queue rule, not a token.
- Indirect chains (STORE → MMA → LOAD and the like) use edges that already exist.

No concrete insufficiency was found for one program on one core. What is missing is meaning, not
mechanism. The mechanism has known costs that stay compiler obligations and are unchanged: FIFO capacity
(§8.1, §11), per-edge FIFO order (§8.2 rule 3), deadlock freedom (§8.3). It does not extend across
cores, hosts or chips; E8 does not pretend it does.

## 4. Proposed erratum text

**E8 (proposed) — kind: clarification of §1, §5.6, §5.7, §8.1, §8.2, §8.4, §8.5, §11.2. No instruction,
opcode, edge, field or encoding changes; `VERSION` and `ISA_VERSION` unchanged.**

The parts are separable. A and B are the minimum for the compiler's correctness claim. C, D and E can
be accepted, amended or deferred independently.

### Part A — completion and the effect of PUSH (needed for any transitive argument)

> **E8.1 Completion.** A work instruction *completes* when all of its architectural effects have taken
> place: every scratchpad element and tile attribute it writes is observable by any instruction of the
> same core issued afterwards; every DRAM read it performs has sampled memory; every DRAM write it
> performs is visible as defined in E8.5; every front-end register it writes holds its value. The time
> between issue and completion is implementation-defined.
>
> **E8.2 Effect of PUSH.** A `PUSH` takes effect (its token becomes available to a `POP`) no earlier
> than the completion of every work instruction, and the retirement of every `PUSH` and `POP`, that
> precedes it in its queue's stream. §8.5 is read subject to this: a `PUSH` "can proceed" only when
> this condition holds. `PUSH` still occupies no issue slot.
>
> **E8.3 Effect of POP.** A work instruction is issued no earlier than the retirement of every `POP`
> that precedes it in its queue's stream.
>
> **E8.4 Happens-before.** For the instruction instances of one program on one core, *happens-before*
> is the transitive closure of: (a) queue order — `x` precedes `y` in the same queue's stream; (b) token
> order — the k-th `PUSH` on an edge and the k-th `POP` on that edge. If `x` happens-before `y` through
> a chain containing at least one token, `x` completes before `y` is issued. If `x` and `y` are in the
> same queue, their effects on any state both access are as if `x` completed before `y` was issued; an
> implementation may overlap them where that cannot be observed.
>
> A token is counted, not named (§8.2). It therefore certifies the whole prefix of its producer queue's
> stream, and one token may discharge any number of obligations on instructions that precede its `PUSH`.

### Part B — DRAM ordering (the erratum the compiler asked for)

> **E8.5 DRAM accesses.**
>
> (a) *Footprint.* The DRAM footprint of a `LOAD.*` or `STORE.*` is the set of bytes, in device virtual
> addresses of the instruction's region descriptor as the front end presents it (loop-variant base
> included), that the instruction may read or write. For `LOAD.2D`/`LOAD.3D`/`STORE.2D` it is bounded
> by the valid region (§6.2) and includes every scale byte the qualifier makes the DMA read or write
> (§4, Appendix A), wherever `scales_base` places it, and row padding the format writes. For
> `LOAD.IDX`/`STORE.IDX` it depends on the index tile; the rows addressable by indices in
> `[0, region.shape[0])` are a conservative bound.
>
> (b) *Store visibility.* When a `STORE.*` completes, every byte of its footprint holds the stored
> value for every `LOAD.*` of the same core issued after that completion, until a later `STORE.*`
> overwrites it.
>
> (c) *Load completion.* When a `LOAD.*` completes, it has finished sampling DRAM: no `STORE.*` issued
> after that completion affects the data it delivered.
>
> (d) *Same queue.* `STORE.*` instructions whose footprints overlap take effect in program order: after
> both complete, the overlapping bytes hold the later instruction's values. `STORE.IDX` with duplicate
> indices remains undefined within the instruction (§5.2). Reads in the LOAD queue do not modify DRAM
> and need no order among themselves.
>
> (e) *Obligation — ordered before a conflicting DRAM access.* Two DRAM accesses *conflict* when their
> footprints overlap and at least one is a `STORE.*`. For every conflicting pair in different queues,
> the stream must make the access intended to be first happen-before the other (E8.4). The
> `STORE → LOAD` and `LOAD → STORE` edges of §8.1 may carry such tokens, as may any chain of legal
> edges. Their FIFOs are shared with tile tokens on the same edge, and §8.2 rule 3 applies to all of
> them together.
>
> (f) *Unordered conflict.* If the obligation is not met, the bytes the `LOAD.*` observes in the
> overlap are unspecified. This is a programming error and is not a hardware fault.

Consequent meaning of the hazards:

| Hazard | Queues | Mechanism | Guarantee once ordered |
|---|---|---|---|
| RAW: `STORE` then `LOAD` | STORE, LOAD | happens-before, e.g. `STORE; PUSH S→L` … `POP L←S; LOAD` | the load reads the stored bytes (E8.2, E8.3, E8.5b) |
| WAR: `LOAD` then `STORE` | LOAD, STORE | happens-before, e.g. `LOAD; PUSH L→S` … `POP S←L; STORE` | the load delivered the prior bytes (E8.5c) |
| WAW: `STORE`, `STORE` | STORE only | queue order, no token | the later values remain (E8.5d) |
| RAR | LOAD only | none | no hazard |
| Covered predecessors | — | prefix rule (E8.2, E8.4) | a token covers every instruction before its PUSH in that queue, tile and DRAM alike |
| Transitive, through a third queue | any legal chain | E8.4 | same as a direct token; a chain needs no work instruction between a `POP` and the next `PUSH` |

### Part C — FINISH and faults

> **E8.6 FINISH.** `FINISH` retires only after every work instruction of every queue has completed and
> every `PUSH`/`POP` has retired. When the status word reports `ok`, every `STORE.*` of the program is
> complete in the sense of E8.5(b), including with respect to a later program on the same core. When a
> hardware fault stops the queues (§10), the footprint bytes of any `STORE.*` that had not completed are
> unspecified; completed stores keep their values.

### Part D — what E8 does not define

> **E8.7 Scope.** E8 orders the DRAM accesses of one program on one core, and successive programs on
> that core. It defines no ordering or visibility with respect to: other cores sharing the DMA channels
> (§11.2); the host; other chips and `SEND`/`RECV`, including the v1 link emulated through DRAM (§5.5);
> two different virtual ranges that address translation maps to the same memory (§3); durability. §11.2's
> "cross-core dependencies go through DRAM" names a data path, not an ordering guarantee; coordinating
> such accesses is outside ISA v0.1.

### Part E — conformance

> **E8.8 Conformance.** A conformant kernel (§8.4) additionally meets E8.5(e). The obligation is a
> property of the instruction stream and its region descriptors and can be checked without executing
> the kernel for accesses whose footprints are static. *(Whether the functional simulator must also
> fault, and under which code, is decision D4.)*

### Exact edits if E8 is accepted

| Location (line at `773075f`) | Edit |
|---|---|
| §1, after "Within one queue, instructions execute in program order and later instructions observe earlier ones." (l.44) | add: "This includes DRAM (§8.6). Order between DRAM accesses of different queues exists only where tokens establish it." |
| §5.6 `PUSH` row (l.187) | append: "It takes effect as §8.6 defines." |
| §5.6 last sentence (l.190) | append: "More generally it certifies that everything before the `PUSH` in its queue has completed (§8.6)." |
| §5.7 `FINISH` row (l.200) | replace "All queues drain" by "All queues drain: every instruction has completed or retired (§8.6)" |
| §8.1 row `LOAD → STORE, STORE → LOAD` (l.279) | append to Meaning: "; also orders conflicting DRAM accesses (§8.6)" |
| §8.2 (after l.290) | add obligation 4, "Ordered before a conflicting DRAM access", = E8.5(e) |
| §8.5 (l.300) | append: "A `PUSH` can proceed only when §8.6 E8.2 holds." |
| new §8.6 "Completion, token effect and DRAM ordering" | E8.1–E8.7 verbatim |
| §8.4 (l.304–311) | add E8.8 (form depends on D4) |
| §11.2 (l.377) | after "(cross-core dependencies go through DRAM …)" add: "The ISA does not order such accesses (§8.6)." |
| §16 | row E8 |
| `python/`, `generated/`, encoding, version | **none** |

## 5. Existing implementation correspondence

"Structural" means it follows from the source as read. "Observed" means someone executed it. Nothing was
executed for this document.

| Clause | v1 RTL `aix-rtl` `462245c` | TCTA functional `machine.py` | TCTA cycle model `cycle.py` |
|---|---|---|---|
| E8.2 prefix rule | **Structural.** One work instruction in flight per queue: issue needs `unit_free = !u_busy && (!inflight_q \|\| u_done)` (`queue.sv:60,67–68`). A PUSH retires only at the head and only when `!inflight_q \|\| u_done` (`queue.sv:62`). | **Structural.** An instruction executes atomically; a PUSH runs after it (`machine.py:301–312`). | `rtl_rules=True` (`KV260`, `timing.py:174`): structural, the queue is serial (`cycle.py:1100`). `rtl_rules=False` (config C, `timing.py:204–213`): **does not follow from the source** — see below. |
| E8.3 POP before issue | Structural: a POP at the head blocks what is behind it (`queue.sv:64–68`). | Structural (`machine.py:301–308`). | Structural (`cycle.py:902`, `token_ready`). |
| E8.5(b) store visibility | **Partly structural, partly assumed.** `done` is `S_DONE`, entered from `S_DRAIN` only when no write record is pending and the writer is idle (`dma_store.sv:245,397`), i.e. after the last beat was presented. The write port has no ready or response signal (`aix_core.sv:29–32`), so that a presented beat is readable by a later read request is a property of the attached memory. The testbench memory has it: writes commit on the presenting edge (`tb_top.sv:64–66`). | Structural: `dram_write` is synchronous (`machine.py:259–261`). **Observed** by the compiler owner: 18 repaired runs, none reads the sentinel. | Numerics come from the functional run (`cycle.py:10–13,27–29`); the model cannot show stale data either way. |
| E8.5(c) load completion | Structural. `done` follows `S_DRAIN → S_META → S_DONE`, after every beat has returned and been written (`dma_load.sv:203,323–325`). Completion, not issue, is the right event: the testbench memory samples data when the response is returned, `mem_lat` cycles after the request (`tb_top.sv:57–62`), so a load in flight can see a later write. | Structural. | as above |
| E8.5(d) same-queue stores | Structural: STORE instructions are serial. | Structural. | as above |
| E8.6 FINISH | Structural: `all_idle` needs the front end done and every queue empty, not busy and nothing in flight; then `finished` if all FIFOs are empty, else `TOKEN_LEAK` (`aix_core.sv:228–234,261–263`). | Structural (`machine.py:313–328`). | — |
| E8.5(e) checked? | **No.** `token_check.sv` is the tile-level twin of §8.4. | **No.** `_note_read`/`_note_write` track tiles only (`machine.py:271–293`). | No. |

Three points a reviewer should weigh:

1. **No RTL execution evidence exists for DRAM read-after-write.** The RTL vectors include `dma_copy`
   (load, then store back) but no store-then-load of the same bytes. The RTL correspondence above, and
   the compiler reports' statements about the RTL, are static readings.
2. **The cycle model's non-RTL timing rules do not implement the prefix rule.** With `rtl_rules=False`
   a queue may issue its next instruction one cycle after the previous one *started*
   (`cycle.py:1100`), and a PUSH is timed at the end of the immediately preceding instruction only
   (`cycle.py:895,1101`). With more than one DMA channel an earlier, longer transfer of the same queue
   can still be in flight. A PUSH that directly follows a POP is also not held to that POP's time
   (`cycle.py:895` against `901`). Static reading only; whether any published config-C number depends
   on it is not established. Scratchpad bank-port holds in the model may mask it for tiles; nothing
   comparable exists for DRAM.
3. **Both the compiler and the simulator already assume the prefix reading.** The compiler keeps "the
   latest dependency per producer queue" and tracks "the latest op of queue p known complete"
   (`aixc/passes/tokens.py:67–70,87–110`): three conflicting pairs are ordered by two tokens, twelve by
   two (`docs/c2.1-r-streams.md`). The simulator's tile check passes when *any* POP on the edge is later
   than the write (`machine.py:276–290`), not one POP per write as §8.2 obligation 1 literally says.

## 6. Compatibility

| Subject | Assessment |
|---|---|
| Encoded binaries | Unaffected. No encoding, opcode, field or edge changes. |
| Existing streams | E8 adds hardware guarantees and one stream obligation. A stream with no conflicting cross-queue DRAM pair is unaffected: by the compiler's detector that is the eight accepted C1 goldens and `linear` (`docs/c2.1-r-report.md` §1, §4). The RTL test vectors were not analysed with a detector here. |
| Streams with an unordered conflict | Already wrong before E8 (observed stale data). E8 names them non-conformant; it does not change what they do. |
| Compiler output since C2.1-R / C2.1-M | Consistent with E8 as proposed, **given the prefix rule**. Under the narrower alternative (D1 option N) the compiler's reduction would be unsound and the producer-consumer and FFN goldens would need more tokens. |
| v1 RTL | Satisfies A–C structurally, subject to the memory-system assumption of §8. No RTL change. |
| TCTA functional model | Satisfies A–C. Lacks the E8.8 check. |
| Future implementations | Constrained: a queue that overlaps several instructions must hold a PUSH until its whole prefix has completed, and must order overlapping stores. This is the cost of the prefix rule. |

## 7. Compiler correctness implications

- With A and B accepted, the compiler's DRAM-ordering claim stops being conditional on observed
  behaviour for one program on one core. `verify_memory_order` checks exactly E8.5(e) under E8.4.
- Transitive ordering through a third queue becomes a guarantee (E8.4) instead of the three assumptions
  (a)–(c) of the handoff §4. Assumption (c), "a queue's instructions complete in program order", is
  **not** adopted; the prefix rule at sync points is what the argument needs and is weaker.
- Footprints must include scale grids and format padding (E8.5a). The compiler emits only `bf16`/`f32`
  2-D accesses today, where this adds nothing; it matters when block-scaled qualifiers are lowered.
- Indexed accesses stay conservative (whole addressable extent) unless the compiler can bound the index
  tile's contents.
- Overlap is decided on device virtual addresses. Aliasing introduced by translation is outside the
  guarantee (E8.7) and outside the compiler's view.
- Nothing is claimed for multi-core, host or distributed coherence.

## 8. Required conformance tests and remaining assumptions

Tests (none written or run in this work package):

| # | Test | Level | Exists? |
|---|---|---|---|
| T1 | RAW: store then load of the same bytes with a sentinel pre-fill; ordered stream reads the stored data | simulator, RTL | simulator: compiler suite. **RTL: missing** |
| T2 | RAW negative control: the same stream without the token is rejected statically | detector | compiler `verify_memory_order` |
| T3 | WAR: load, then overwrite; the load delivers the prior bytes, at several memory latencies (`+MEMLAT`) | simulator, RTL | compiler suite at token and detector level (simulator execution not confirmed here); **RTL: missing** |
| T4 | WAW: two overlapping stores; later values remain | simulator, RTL | compiler suite (static); RTL: missing |
| T5 | Partial overlap (rows, columns, one element); disjoint accesses need no token | detector | compiler suite |
| T6 | Transitive order through a third queue, including a `POP` immediately followed by a `PUSH` | simulator, RTL, cycle model | detector only |
| T7 | Prefix rule: one token after the second of two stores covers the first | simulator, RTL | implied by the compiler's reduced streams (simulator) |
| T8 | `FINISH` with a store as the last instruction: data present when status is `ok` | RTL | implicit in every RTL vector that compares DRAM |
| T9 | Footprint including a scale grid (`*.b32`) and `f4.r16` padding | detector | missing |
| T10 | Simulator DRAM check per D4, if adopted: happens-before based, not direct-edge based | simulator | missing |

Remaining implementation assumptions:

| # | Assumption | Status |
|---|---|---|
| A1 | The memory attached to the core makes a write beat readable by any read request presented in a later cycle. The core has no write response to wait for. | True of `tb_top.sv`. Unverified for a real memory controller; an integration requirement on whoever attaches one. |
| A2 | `u_done` of the MMA and VEC units means their scratchpad writes are observable. | Not re-inspected beyond `done = (st == S_DONE)` (`mma_unit.sv:438`, `vec_unit.sv:405`); existing tile-token tests rest on it. |
| A3 | The reference simulator named by the spec exists. | **False today**: `aix-sim` `b35d2e6` holds only a README. TCTA `701d777` `sim/tcta` is the de facto reference. |
| A4 | The config-C cycle model's token timing matches an implementable machine. | Open (§5 point 2). |

## 9. Decisions requested, and what remains unresolved

Proposed answers to the handoff's three questions: (1) yes, with the prefix rule and the scope limits
above; (2) yes — E8.2; (3) no separate edge or fence is needed for one core.

| # | Decision | Recommendation |
|---|---|---|
| D1 | Scope of a token. **P**: prefix rule (E8.2 as written). **N**: a PUSH certifies only the nearest preceding work instruction. | **P.** It is what the compiler's reduction, the accepted streams and the simulator's check already assume, and what v1 RTL does. N invalidates the reduced streams. P's cost is the constraint on future multi-unit queues (§6). |
| D2 | Accept Part C (FINISH implies stores complete; fault leaves incomplete stores unspecified)? | Accept. It matches both implementations and says nothing about the host. |
| D3 | Accept Part D as written, including the note on §11.2? | Accept. It removes an implied guarantee nobody implements. |
| D4 | Must the simulator fault on an unordered DRAM conflict? If so: reuse `UNTOKENED_READ`/`UNTOKENED_WRITE` with a DRAM aux, or a new simulator-only code? | Require the check; the code is the owners' choice. The check must use happens-before (E8.4): a direct-edge check like the tile check would reject the compiler's transitively ordered streams. Needs a simulator change, outside this work package. |
| D5 | §8.2 obligation 1 says "once per write"; the simulator and compiler use the cumulative reading. Reword? | Reword to the cumulative reading if D1 = P. Listed separately because it touches tiles, not DRAM. |

Unresolved, not decided by E8:

| # | Item | Owner |
|---|---|---|
| U1 | Host visibility of stored data and the runtime DRAM ABI (`aix-runtime` is empty) | runtime, system |
| U2 | Ordering of DRAM accesses across cores | ISA, architecture |
| U3 | COMM through DRAM in the v1 emulation | ISA |
| U4 | Aliasing through DMA address translation (paged regions) | system, runtime |
| U5 | §11.2's wording beyond the proposed note | ISA |
| U6 | RTL evidence for T1, T3, T4, T6 | RTL (read-only here) |
| U7 | Cycle-model token timing under `rtl_rules=False` | simulator |
| U8 | Where the reference simulator lives (`aix-sim` empty) | simulator |

The numerical-profile discrepancy (`aix-compiler` `docs/numerical-profile-discrepancy.md`, `aix-arch`
`docs/141` NPD-1 to NPD-6) is untouched. E8 says nothing about numerics, Architecture A or B, product
commands, admission, authorization or Reference–Operand Binding.
