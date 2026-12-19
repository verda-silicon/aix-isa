# Instruction-visible reset and recovery: questions for the architecture owner

> **Later (semantic errata closure):** proposed erratum wording in `closure/reset-recovery-erratum-proposal.md`
> (architecture `docs/150`). This record is kept.

**Status. A coordination record. Nothing is decided, proposed as normative text, or applied.** Documentation and
static reading only.

- **Raised by.** The RTL owner, `aix-rtl` `f2f5f2a` (`rtl-e8/closure`), `docs/rtl-e8/reset-recovery.md` §1–§4 and
  `closure-results.md` §7 and §11: blockers R-2 (reset contract) and R-4 (drain versus abort), and the findings SR-1
  to SR-4. Read with `git show`, not modified.
- **Why architecture.** v0.1 states the host protocol in one sentence (§10: "Hardware faults stop all queues; the
  host reads status and resets"). What a reset covers, and what persists, concerns the host, the system and the
  core together, so the architecture owner decides the split. The ISA owner states which parts are
  instruction-visible and must be ISA text.
- **Independence.** Separate from K-3, E10, E11, VFILL and S1-c. Nothing here blocks the K-3 repair.

## 1. Existing ISA text

| Clause | Content |
|---|---|
| §10 | hardware faults stop all queues; the host reads status and resets |
| §8.6.5 ¶2 | completed stores are not rolled back; bytes an incomplete store may have modified are unspecified; no fault-recovery guarantee |
| §8.6.6 | §8.6 extends to successive programs only for stores of an earlier program that ended with a successful `FINISH`. It orders nothing with respect to the host, and `FINISH` is not a host release fence |
| §2.1, §8.4 | elements outside a valid region are undefined; an untokened read is non-conformant |
| E11 draft rules 4, 7 | `P-ready` after a fault is not specified; whether it persists across programs is not specified |

Not defined: the scope of a reset; the status-read interface beyond the status word; what persists across a reset;
whether in-flight memory writes complete before it; whether `start` without a reset is permitted.

## 2. Classification

**Instruction-visible** means a later program could observe it through its instructions' results, faults, or
token behaviour.

| # | Question | Source | Instruction-visible? | Proposed owner |
|---|---|---|---|---|
| RC-1 | After a reset, does any **token, queue entry or in-flight instruction** of the earlier program remain? | R-2; RTL clears all (`reset-recovery.md` §2) | **yes**: a stale token would let a `POP` succeed early (RTL RR-2) | ISA text, with the architecture owner's reset scope |
| RC-2 | After a reset, what are the **tile attributes** (valid region, `P-ready`)? | R-2; RTL clears them to empty and not `P-ready` | **yes**: an attribute is checked by `MMA` (`P-ready`, `VALID_MISMATCH`) | ISA text |
| RC-3 | After a reset, what are **scratchpad element contents**? | SR-2; RTL keeps them | **only for a non-conformant program**: a conformant program writes before it reads (§8.4). Candidate: "unspecified", which matches §2.1 | ISA text (one sentence) |
| RC-4 | Must **outstanding memory writes** of the faulted program complete, or be cancelled, before the reset completes? May they land after it, behind a load of the next program? | R-2, SR-1 (posted writes) | **yes**, across programs: a late write could overtake a `LOAD` of the next program. §8.6.6 currently covers only successful `FINISH` | architecture (system integration, IR class), then ISA text on what a next program may assume |
| RC-5 | At a fault, does in-flight work **drain** or is it **abandoned**? | R-4 (open since Release 2) | **partly**: it decides which completed effects (DRAM bytes, §8.6.5) a host or next program can see | ISA, with the architecture owner |
| RC-6 | Is `start` without a reset after a fault **permitted**, and with what effect? | SR-4: on the RTL, `TOKEN_TIMEOUT` is released by `start` alone, resuming the old program | host-visible; **instruction-visible if permitted** (the old program resumes with stale state) | ISA host protocol (§10). The RTL owner offers two candidate requirements; neither is adopted |
| RC-7 | **Descriptor table** after a reset | `reset-recovery.md` §2: not reset | yes: `LOAD`/`STORE` use descriptors | architecture (host interface) |
| RC-8 | The **status-read** sequence and what the status word holds after a reset | R-2 | host-visible only | architecture (host interface) |

## 3. Candidate positions, for discussion only

These are not proposals for adoption. They show the smallest shape an answer could take.

- **RC-1, RC-2.** "After a reset, no token, queue entry, instruction or tile attribute of an earlier program is
  observable. Every valid region is empty and no tile is `P-ready`." This agrees with the RTL's reading. It would
  also settle E11 rule 7's open cross-program clause, which E11 itself leaves open.
- **RC-3.** "Scratchpad contents after a reset are unspecified."
- **RC-4.** Either "the reset completes only after every memory write of the earlier program has completed or
  been discarded", or "the host must not start a new program until the system guarantees it". The choice is the
  architecture owner's.
- **RC-5.** Keep §8.6.5 as is (effects of completed stores visible, the rest unspecified) and state that the
  drain or abort choice is not instruction-visible beyond it. Or fix one.
- **RC-6.** "After a fault, the core does not resume until a reset" (the RTL's first candidate), or leave `start`
  without a reset undefined. Either is a semantic change to §10 and needs its own disposition.

## 4. Requests

| # | To | Request |
|---|---|---|
| RCR-A1 | architecture owner | Decide the reset scope and the host and system split for RC-4, RC-7 and RC-8. Say which of RC-1 to RC-6 you want written as ISA text |
| RCR-A2 | architecture owner | Say whether RC-5 (drain or abort) and RC-6 (`start` without reset) are to be specified, or left implementation-defined |
| RCR-I1 | ISA owner | After RCR-A1 and RCR-A2, draft the instruction-visible text as a separate erratum, independent of K-3, E10, E11 and VFILL |
| RCR-R1 | RTL owner (information) | R-2 and R-4 remain open. Your harness blocker R-1 is yours. Nothing is asked to be run |

**Effect on other work.** None of RC-1 to RC-8 affects the K-3 repair (RTL SR-3: a reset clears the stray fill), the
P1 stream, or E11's in-program rules.
