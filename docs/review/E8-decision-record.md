# Erratum E8 — decision record and release notes

Status: **E8 ACCEPTED as a normative contract and applied** as specification revision **v0.1.0-E8**
(`spec/aix-isa-v0.1.md` §8.6 and consequent edits; §16 row E8). Acceptance of the contract is **not**
evidence that any implementation conforms; the open implementation obligations are in §4.

History kept:

| Stage | Where |
|---|---|
| Proposal as reviewed | `E8-dram-memory-ordering-proposed.md` at review revision `dde0d79` (kept unchanged below its status banner) |
| Review disposition | this document, §1–§2 |
| Normative text | `spec/aix-isa-v0.1.md`, revision v0.1.0-E8 |
| Pre-E8 specification | commit `773075f` (revision v0.1.0; its meaning is not changed retroactively) |

The abstraction assessment (`isa-abstraction-assessment.md`) was accepted within its static assessment
scope. Its items G-1 to G-10 and X1 to X6 remain open except as §3 states.

## 1. Dispositions D1–D5

| # | Question | Disposition | Where in the specification |
|---|---|---|---|
| D1 | Scope of a token | **Producer-prefix rule approved.** A token is published only after every preceding work instruction of its producer queue has completed and every preceding `PUSH`/`POP` has retired. One token may discharge several obligations. The nearest-instruction alternative is **not adopted**. Work instructions of a queue are **not** required to complete in program order. | §8.6.2 (2), §8.6.3 |
| D2 | `FINISH` and faults | **Approved with a refinement.** Successful `FINISH` requires completion of all work, retirement of all `PUSH`/`POP` and empty FIFOs, and establishes same-core store visibility. Fault wording replaced: completed stores are not rolled back; bytes an incomplete store may have modified are unspecified. No atomicity, rollback or recovery guarantee. Fault codes and status word unchanged. | §8.6.5, §5.7, §10 |
| D3 | Scope | **Approved.** One program on one core; successive programs on that core only after a successful prior `FINISH`, through the same address mapping, with no intervening modification or ownership change outside the scope. `FINISH` is not a system release fence. | §8.6.6, §11.2 |
| D4 | Simulator conformance diagnostic | **Required** in the reference simulator's conformance-checking mode, based on happens-before including transitive chains. Identifier `UNORDERED_DRAM_ACCESS`: a simulator/verifier diagnostic, **not** a hardware fault code, no status-word encoding, not required of hardware. Dynamic conflicts, exact static footprints and conservative bounds are distinguished. | §8.4, §10 |
| D5 | "Once per write" | **Replaced by cumulative semantics** for tiles and DRAM alike. Every conflicting access must be ordered; one token may satisfy several obligations. Tile validity, access domains, FIFO capacity, per-edge FIFO order and progress obligations preserved. | §8.2 |

## 2. Amendments made to the proposal on acceptance

| Proposal (`dde0d79`) | Accepted text | Reason |
|---|---|---|
| E8.1–E8.3: "completion", "takes effect", "retirement" used loosely | §8.6.1 event table: work instructions have **issue** and **completion**; `PUSH` has **publication** and **retirement**; `POP` has **consumption** and **retirement** | review item 3 |
| E8.3 only: issue after preceding POPs | §8.6.2 guarantees 1–4, stated for every instruction class | review item 3 |
| Proposal implied a work instruction waits for a preceding `PUSH` | Explicitly implementation-defined, except the full-FIFO stall of §8.1 | found in the final diff review: requiring it would have forbidden a queue from issuing behind an in-flight producer, i.e. the overlap freedom D1 preserves |
| E8.4: transitive chain through `POP` then `PUSH` mentioned in a table | stated in §8.6.3 with its justification | review item 3 |
| E8.5(a): one "footprint" | **accessed bytes** (what an instance actually reads or writes) and **footprint bound** (any static superset); a bound is not an effect; `STORE.IDX` writes only selected rows | review item 4 |
| E8.5(a): footprint asserted for all forms | addressing rules of `LOAD.3D`'s third dimension, zero strides in a store and accesses beyond `shape` declared **not completed** by E8 | review item 4 |
| E8.6: "completed stores keep their values" | "not rolled back by the fault"; incomplete-store bytes unspecified; no transactional guarantee | D2 |
| E8.7: successive programs in one clause | conditions spelled out; "`FINISH` is not a release fence" | D3 |
| E8.8 and D4 open | `UNORDERED_DRAM_ACCESS` diagnostic defined in §8.4 | D4 |
| §8.2 obligation 4 only | obligations 1 and 2 restated with happens-before, cumulative | D5 |

One consequence of D5 worth knowing: §8.2 now accepts a **tile** access ordered through a chain of
edges, while the existing tile checks of §8.4 (and the RTL's debug twin) test only the direct edge. §8.4
now says those checks are sufficient, not necessary. A compiler that targets today's simulator must
still satisfy them. Listed for the simulator owner as S-4 in `E8-owner-handoffs.md`.

## 3. Specification compatibility

| Subject | Assessment |
|---|---|
| Binary encoding | Unchanged. Encoding version 1, `ISA_VERSION` 0.1.0, opcodes, fields, edges, `python/`, `generated/` untouched. |
| Identity | The specification carries revision **v0.1.0-E8**. Consumers that pinned `773075f` keep the pre-E8 contract, revision v0.1.0. |
| Conformance status | **Changes without any binary change.** A stream with an unordered DRAM conflict encodes and executes exactly as before and is non-conformant under v0.1.0-E8, whether or not a simulator detects it. |
| Streams without a conflicting cross-queue DRAM pair | Unaffected. By the compiler's detector this includes the eight accepted C1 goldens and `linear`. The RTL test vectors were not analysed. |
| Compiler output since C2.1-R / C2.1-M | Consistent with the accepted contract (prefix rule, transitive chains). Not re-verified here. |
| Tile streams | The cumulative reading admits every stream the "once per write" reading admitted. |
| Future implementations | Must hold a token back until its producer prefix has completed, and must order overlapping stores. They may otherwise overlap and reorder work within a queue. |

Specification gaps resolved by E8 (specification component only): assessment C3, C4, C14; the handoff's
three questions; M0 blocker B-M1 as a contract question. **Not** resolved: G-1 to G-10 (G-4 only partly:
ordering semantics yes, addressing rules no), U1–U8, X1–X6. A resolved specification gap is not a
verified implementation.

## 4. Remaining implementation conformance obligations

Evidence classes are unchanged from the proposal §5. Nothing was executed for this release.
"Structural" = follows from the source as read at the pinned revision. "Observed" = executed by someone.

| # | Subject | Evidence today | Open obligation | Owner |
|---|---|---|---|---|
| I-1 | v1 RTL producer-prefix rule | structural (`aix-rtl` `462245c` `queue.sv:60–68`) | none for the contract; no directed test | RTL |
| I-2 | v1 RTL store visibility | structural up to the memory port; **assumed** beyond it: the port has no write response, so readability of an accepted beat is a property of the attached memory | state it as an integration requirement; verify against a real memory controller. **E8 acceptance does not establish memory-controller conformance.** | RTL, integration |
| I-3 | v1 RTL DRAM read-after-write | **no execution evidence** | directed vectors (handoff R-1 to R-4) | RTL |
| I-4 | TCTA functional model | structural; RAW observed by the compiler owner (18 repaired runs, negative control) | none for the contract | — |
| I-5 | Simulator DRAM conformance detection | **absent** | implement `UNORDERED_DRAM_ACCESS` (handoff S-1) | simulator |
| I-6 | Cycle model, config C, `rtl_rules=False` | static reading: token timing does not implement the prefix rule | bounded impact assessment (handoff S-3). Historical config-C results are **not** declared invalid. | simulator |
| I-7 | Reference simulator | `aix-sim` `b35d2e6` is empty; TCTA `701d777` is the de facto reference | decide where the reference simulator lives and who owns it | simulator, ISA |
| I-8 | Tile checks are direct-edge only | structural (`machine.py:271–293`, `token_check.sv`) | decide whether to generalise to happens-before (handoff S-4) | simulator |

## 5. Remaining decisions and blockers

Unchanged and still open: U1 host visibility and runtime DRAM ABI; U2 cross-core ordering; U3 COMM
through DRAM; U4 translation aliases; U5 §11.2 beyond the note now applied; U6 RTL evidence; U7
cycle-model token timing; U8 reference-simulator location. X1–X6 of the assessment, with X1 and X4 now
the subject of ISA-S1. The numerical-profile discrepancy (NPD-1 to NPD-6) is not touched by E8.
Architecture A remains normative; Architecture B56/S24 remains experimental.
