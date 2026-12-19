# Erratum E8 — owner handoffs

From: `aix-isa`. Contract: specification revision **v0.1.0-E8** (`spec/aix-isa-v0.1.md` §8.2, §8.4,
§8.6). These are requests to the owning repositories. Nothing in them has been implemented, and no
repository other than `aix-isa` was written. Source references are static readings at `aix-rtl`
`462245c`, `tcta` `701d777`, `aix-compiler` `a1e8172`.

## 1. Compiler owner (`aix-compiler`)

| # | Item | Detail |
|---|---|---|
| C-1 | The visibility handoff is answered | Q1: yes, as §8.6.4, with the prefix rule and the scope of §8.6.6. Q2: yes — §8.6.2 guarantee 2. Q3: no separate edge or fence. The correctness claim may cite v0.1.0-E8 instead of "implemented behaviour"; the pin moves from `773075f` to the E8 commit when the owner chooses. |
| C-2 | Assumption (c) of the handoff is **not** part of the contract | "A queue's instructions complete in program order" is not guaranteed. The happens-before clocks in `tokens.py` need only the prefix rule; please confirm no other pass relies on in-order completion. |
| C-3 | Accessed bytes against bounds | `verify_memory_order` should report `UNORDERED_DRAM_ACCESS` for exact footprints, and a *potential* conflict when it decided on a conservative bound (indexed, 3-D). The two must be distinguishable in its output. |
| C-4 | Footprints | Must include scale grids at `scales_base` and format padding once block-scaled qualifiers are lowered. Loop-variant bases are part of the footprint. |
| C-5 | Unresolved addressing forms | `LOAD.3D`'s third dimension, zero strides in a store and accesses beyond `shape` have no completed addressing rule; keep them conservative or unemitted. |
| C-6 | Tile dependencies | §8.2 is now cumulative and admits transitive ordering, but today's simulator tile check is direct-edge. Do not start relying on transitive tile ordering until S-4 is decided. |
| C-7 | Out of scope, unchanged | host, multi-core, COMM, translation aliases, durability; no bit-exactness across numerical profiles. |

## 2. RTL owner (`aix-rtl`)

No RTL change is requested by the contract. The requests are evidence and one stated assumption.

| # | Item | Detail |
|---|---|---|
| R-1 | Directed RAW vector | store a tile, then load the same bytes with a `STORE→LOAD` token; DRAM pre-filled with a sentinel; expect the stored data. Run at several `+MEMLAT` values. |
| R-2 | Directed WAR vector | load, `LOAD→STORE` token, overwrite the same bytes; expect the load to deliver the prior contents. The interesting case is high `+MEMLAT`, since the testbench memory samples at response time (`tb_top.sv:57–62`). |
| R-3 | Overlapping stores | two `STORE.2D` with overlapping bytes; expect the later values. |
| R-4 | Transitive chain | STORE → MMA → LOAD, including a `POP` immediately followed by a `PUSH`. |
| R-5 | Attached-memory requirement | The core presents write beats with no response (`aix_core.sv:29–32`) and reports the store done after the last beat (`dma_store.sv:397`). Please record as an integration requirement: *a write beat accepted on the port is readable by any read request presented in a later cycle*. A memory controller with a write response needs `done` to wait for it. |
| R-6 | Confirm unit completion | that `done` of `mma_unit` and `vec_unit` (`S_DONE`) follows the last scratchpad and metadata write, as §8.6.1 requires of completion. Read here only at `mma_unit.sv:438`, `vec_unit.sv:405`. |
| R-7 | Not requested | dynamic DRAM conflict detection in hardware; any change to fault codes or the status word. |

## 3. Simulator owner (TCTA `sim/tcta` today; `aix-sim` when populated)

### S-1 `UNORDERED_DRAM_ACCESS` in conformance-checking mode

| Aspect | Requirement |
|---|---|
| When | whenever token checking is enabled (`check_tokens`) |
| What | a pair of DRAM accesses whose **actually accessed bytes** overlap, at least one a `STORE.*`, in different queues, not ordered by happens-before |
| Happens-before | queue order plus k-th `PUSH` to k-th `POP` per edge, transitively closed (§8.6.3). A vector clock per queue, with the producer's clock carried on each token, is sufficient. A direct-edge test like `_note_read` is **not** acceptable: it would reject streams ordered through a third queue. |
| Bytes | the bytes passed to `dram_read` / `dram_write`, including scale rows and padding; for indexed accesses the rows actually selected, not the region extent |
| Outcome | the run must not end as a conformant `ok`. The identifier is a diagnostic: it must not be added to the §10 fault table or to any status-word encoding |
| Same queue | overlapping stores in the STORE queue are ordered by program order and are not a diagnostic |
| Scope | one program; accesses of an earlier program that finished successfully are ordered before the next program |

### S-2 Conformance tests to add with S-1

| # | Test | Expected |
|---|---|---|
| ST-1 | RAW with a direct `STORE→LOAD` token | pass |
| ST-2 | the same stream without the token (the compiler's negative control) | `UNORDERED_DRAM_ACCESS`; today: `ok` with stale data |
| ST-3 | WAR with and without a `LOAD→STORE` token | pass / diagnostic |
| ST-4 | RAW ordered only through a third queue | pass |
| ST-5 | chain with a `POP` immediately followed by a `PUSH` | pass |
| ST-6 | one token after the second of two stores, load depends on the first | pass (prefix rule) |
| ST-7 | disjoint rows, disjoint columns, adjacent byte ranges | pass, no diagnostic |
| ST-8 | `STORE.IDX` and `LOAD.IDX` on the same region with disjoint selected rows, no token | pass dynamically; a static verifier reports a *potential* conflict |
| ST-9 | overlapping stores in the STORE queue | pass; later values remain |
| ST-10 | block-scaled load overlapping a store only in its scale grid | diagnostic without a token |

### S-3 Config-C timing impact assessment (bounded; no new campaign)

Static reading: with `rtl_rules=False`, the cycle model lets a queue issue its next work instruction
one cycle after the previous one **started** (`cycle.py:1100`) and times a `PUSH` at the end of the
immediately preceding work instruction only (`cycle.py:895,1101`). The accepted contract requires the
end of **every** preceding work instruction of the queue. A `PUSH` directly after a `POP` is also not
held to that `POP` (`cycle.py:895` against `901`). `rtl_rules=True` (the v1 calibration) is not
affected: its queues are serial.

This does not invalidate config-C results. It identifies which ones need a look. Requested, from
existing traces and records only:

| Step | Requirement |
|---|---|
| 1 | List the published results produced with `rtl_rules=False` (config C and its variants; the phase-5 and phase-6 reports cited by spec §11, §11.2). |
| 2 | For each recorded run, count token publications that precede the completion of an earlier work instruction of the same queue, and `PUSH`es timed before a preceding `POP`. A post-processing pass over the recorded `Rec` and `sync_events` suffices. |
| 3 | Where the count is zero, the result stands as is. Where it is not, report the affected edges and the size of the possible timing error; whether to re-time is the owner's decision. |
| 4 | Decide whether the model should compute `PUSH` time as the maximum end over the queue's prefix. That is a model change and needs its own approval. |
| Ceiling | no new workloads, no parameter sweeps, no change to published numbers in this step. |

### S-4 Tile checks under cumulative semantics

§8.2 now accepts a tile access ordered through a chain of edges; `_note_read` / `_note_write`
(`machine.py:271–293`) and the RTL debug twin `token_check.sv` test the direct edge only. §8.4 records
this as "sufficient, not necessary". Decision requested: keep the stricter check (compilers stay within
it), or generalise it to happens-before with S-1's clocks.

### S-5 Reference-simulator ownership

The specification names `aix-sim` as the functional simulator; `aix-sim` `b35d2e6` contains only a
README. Until that is settled, S-1 to S-4 have no repository to land in other than TCTA, which is a
pinned legacy resource. Decision needed from the simulator and ISA owners.
