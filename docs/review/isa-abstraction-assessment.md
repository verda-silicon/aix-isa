# AIX ISA v0.1.0 — compiler-independent contract assessment

Status: **assessment for review; static reading only.** Nothing was executed, no repository other than
`aix-isa` was written, and the normative specification is unchanged. This is the longer-term part of the
work package. It is independent of, and does not gate, the proposed erratum
(`E8-dram-memory-ordering-proposed.md`).

Direction taken as given: the production compiler is native MLIR; the ISA stays independent of any
compiler framework; TCTA and TileLang are historical references and validation resources, not sources
of future semantics. **No ISA redesign is proposed here.** Where the specification is silent, the gap is
reported; no compiler policy is added to fill it.

Pins as in the erratum document §0, plus `aix-compiler` `docs/m0-native-mlir-assessment.md` at `a1e8172`
(M0, `0855df0`) and `aix-arch` `5d70257`. "§" means `spec/aix-isa-v0.1.md` at `773075f`.

## 1. TCTA and TileLang influence classification

Classes:
**A** architectural semantics the hardware execution model requires ·
**B** current implementation constraint, not necessarily permanent ·
**C** compiler policy that belongs outside the ISA ·
**D** historical prototype assumption whose continued necessity is not established ·
**E** unresolved specification gap.

An element can carry more than one class. Origin in TCTA is not counted against a mechanism.

| Element | A — keep as architecture | B — implementation constraint | C — compiler policy in the text | D — historical, necessity unproven | E — gap |
|---|---|---|---|---|---|
| **Tile dimensions and shapes** | The tile as the unit of addressing and of dependency (D2, §2.1); per-scratchpad shapes; valid-region fields; "outside the valid region is undefined". | `T_M … T_S` values (§11); `K ≤ 128` under `fixed48` (E6); slot kind fixed per slot. | — | `ACC.W` as exactly four slots for MLA decode (§2.2, §6.5); `T_VR = 512` sized for 384 router scores; STATE described as "KDA S". | `K` limit and wide-tile support are not descriptor parameters (§11). |
| **Scratchpad addressing** | `tref = (scratchpad, slot)`; no byte addressing; banks invisible (§2.2). | 12-bit slot field; `vec_row_slot_start`. | — | Operand-role naming (INP = "A operands", WGT = "B operands, K, V"). | `row0`/`col0` are encoded for `LOAD.2D`/`STORE.2D` (§12, `FIELD_SPECS`) but absent from §5.1/§5.2. The access tables of §1 and §2.2 disagree with §5 and with the RTL set E7 calls normative (§3, G-1). |
| **Rings and double buffering** | The loop-variant slot rotation of the extension word (kind 2, §12). | Slot counts per scratchpad (§11). | Ring depth by Little's law (§11.1); FIFO sizing per ring and stream flattening (§11.1a); "the compiler does not pipeline dynamic loops; it allocates rings" and double-buffered outputs (§15). | Whether rings are the only good way to keep bytes in flight. | — |
| **Queue organization** | Five in-order queues; queue fixed by opcode; the scratchpad access table (E7). | Instruction-queue depth (16 in v1 RTL, `aix_pkg.sv:36`); one unit per queue. | — | COMM as a queue: `BAD_OPCODE` until it exists (E6); v1 emulates the link through DRAM (§5.5). | Dispatch is serial in stream order and stalls on a full queue; the stream's interleaving can therefore matter for deadlock, and the queue depth is not a descriptor parameter (G-6). |
| **Token synchronization** | Counted tokens on a fixed edge graph; a full FIFO stalls the producer; per-edge FIFO order (§8.2 rule 3); zero-trip loops skip their tokens (§7). | FIFO depth 8; `T_DEADLOCK`. | The "Typical use" column of §8.1. | The narrative of how rule 3 was found; scoreboard mode (§13) as the stated successor. | Completion and token effect (erratum E8). "Once per write" against the cumulative reading in use (E8 D5). |
| **Region descriptors and addressing** | Region = base, dtype, shape, byte strides; device virtual address; translation invisible except `PAGE_FAULT` (§3). | 48-byte entry; 256 entries; `ndim ≤ 3`. | — | `f8.t` rows as "Engram rows", the 576-channel KV entry (§6.1, Appendix A) as worked layouts. | Footprint of an access is not defined (`LOAD.3D` is one sentence); whether an access beyond `shape` faults; zero strides on a store; whose address space a `base` is in; alignment. |
| **Hardware loops** | `LOOP n`, `LOOP r, step`, per-level increments, zero-trip skip — specified and in the v1 front end. | Depth "≥ 2" (4 in v1 RTL, `front_end.sv:11`); six loop-variant fields per instruction. | Whether and when a compiler re-rolls loops (held as compiler decision D-8). | Long-term necessity: an architecture proposal (`aix-arch` `docs/10`) would retire v1 loops. It is a proposal, not a decision. | `LOOP r` waiting for a pending `VCOUNT` is implemented (`machine.py:820–823`) but not stated; maximum depth is not a descriptor parameter. |
| **Instruction granularity** | One instruction = one tile-level operation on one unit; the opcode set of §12. | 128-bit word; up to three extension words. | Macro expansion (triangular solve, §6.4, Appendix B). | Workload-phrased descriptions (`VMAX` as "online softmax", fused `VEXP2` forms, `VMASK` kinds). The opcodes are architecture; the framing is history. | `VNEG` and `VFILL` are encoded (§12) and absent from §5.3. Whether a fused form is bit-identical to its unfused sequence is unstated. |
| **MMA accumulation** | `acc (+)= a × b`; FP32 accumulator; cross-tile order is program order; per-instruction rounding (E1, E5) — this is Architecture A. | `fixed48` window, hence `K ≤ 128`. | How to split K. | — | The accumulation format is implementation-defined within a tolerance (§9). See numerical profile. |
| **Resources and capacity** | That limits are discovered from a device descriptor, not fixed by the ISA (§11). | Every value in §11. | — | Performance results and cost figures in §11, §11.2 (η_bw, chips, $/Mtoken). | The descriptor has no defined format; only `DeviceConfig` in Python. Several legality limits are not in it (G-7). |
| **Numerical-profile selection** | — | `acc_mode` exists only as a simulator configuration field. | — | — | No profile is named in the stream, the header or the descriptor. **Preserved as recorded**: `aix-arch` `docs/141` NPD-1 to NPD-6; not addressed here. |
| **Completion and retirement** | `FINISH`; `TOKEN_LEAK`; "hardware faults stop all queues". | — | — | — | Erratum E8. Status-word layout and post-fault state are undefined (G-10). |

Reading of the table: the queue/token/tile/region core is class A regardless of where it came from.
The historical residue is mostly **text** — workload-specific framing, compiler guidance (§11.1, §11.1a,
§15) and performance results inside a normative document — not mechanism. Nothing here supports removing
a mechanism.

## 2. Machine-independent contract inventory (for the compiler M0 assessment)

For each item: what the ISA guarantees, what is merely how v1 does it, what the compiler owes, and
whether executable lowering needs a clarification first. No IR structure is implied.

| # | Item | Governing clause | Architectural guarantee | Implementation-dependent | Compiler responsibility | Known limitation | Clarify before executable lowering? |
|---|---|---|---|---|---|---|---|
| C1 | Queues and intra-queue order | §1 | Five queues by opcode; in-order within a queue; no order between queues | units per queue, queue depth | assign nothing: the opcode fixes the queue | stream interleaving and dispatch (G-6) | recommended |
| C2 | Tokens and edges | §5.6, §8.1–§8.3 | counted FIFO tokens on 17 legal edges; `BAD_EDGE` otherwise; full FIFO stalls | depth, timeout | per-edge FIFO order, no leak, deadlock freedom | no named tokens in v1 | no |
| C3 | Completion, token effect, happens-before | **none today**; proposed E8.1–E8.4 | none until E8 is accepted | latency | derive order only from queue order and tokens | conditional on E8 (D1) | **yes** |
| C4 | DRAM effects and ordering | §3, §5.1, §5.2, §6.2; proposed E8.5 | none until E8 is accepted | memory system | order every conflicting cross-queue pair; compute footprints | one program, one core only | **yes** |
| C5 | Scratchpad access domains | §1, §2.2, §5, E7 | only the named (scratchpad, queue) pairs exist | — | emit only legal operand domains | tables inconsistent (G-1) | **yes** (small) |
| C6 | Tile validity | §2.1, §6.2, §8.4 | a write defines the valid region; outside is undefined; row-offset writes grow the region | — | match consumer bounds to producer bounds | hidden per-tile state: valid region, `P-ready`, kind (G-2) | recommended |
| C7 | Region and addressing | §3, §12 | descriptor fields; FE applies loop-variant bases | 256 entries | layout; footprints; no reliance on bounds faults | footprint, bounds, address-space ownership (G-4) | **yes** for anything but 2-D `bf16`/`f32` |
| C8 | Data-type qualifiers | §4, Appendix A | exact BF16 rounding on ingress; normative layouts | supported set | legal (qualifier, destination) pairs | scale bytes are part of the footprint | no |
| C9 | MMA numerics | §9, E1, E5, E6 | products exact; per-instruction rounding; program order across tiles; deterministic per configuration | accumulation format; `K` limit | choose K blocks; never assume bit-exactness across configurations | profile not nameable (G-8) | **owner decision pending — not ours to close** |
| C10 | VEC and SFU numerics | §5.3, §9, E1 | 2 ulp BF16 for SFU; lane-defined reduction order | `sum_lanes` | — | fused-form equivalence unstated | recommended |
| C11 | Loops and registers | §5.7, §7, §12 | counts, per-level increments, zero-trip skip | depth, fields per instruction | may unroll; loops are optional to use | `LOOP r` / `VCOUNT` timing unstated | no, while unrolling |
| C12 | Capacity | §11 | limits come from a descriptor | all values | check against the descriptor | no descriptor format; missing limits (G-7) | **yes** for a target-capability query |
| C13 | Faults and status | §10 | listed codes; faults stop all queues | status layout | emit conformant streams; do not rely on faults | post-fault state (G-10) | no |
| C14 | Program completion | §5.7, §8.3; proposed E8.6 | FIFOs empty at `FINISH` | — | balance tokens | host visibility undefined | with E8 |
| C15 | Encoding | §12, `encoding.py` | byte-exact, round-trips | — | use the normative encoder | only the Python encoder is normative (M0 B-M3) | no |
| C16 | COMM | §5.5, E6 | none in v1 hardware | emulated | do not emit | — | n/a |
| C17 | Multi-core, host, distributed | §11.2 | cores are independent programs sharing DMA channels | arbiter | none available in the ISA | no cross-core ordering (E8.7) | n/a for single-core lowering |

Layers kept distinct, and where the items above sit:

| Layer | In this inventory |
|---|---|
| Compiler-static legality | C1, C2, C5–C8, C11, C12, and the stream obligations of C3/C4 |
| Runtime issuer guarantees | none defined by ISA v0.1; not introduced |
| PE-local enforcement | decode and hardware faults of C13 only |
| System admission and authorization | outside the ISA; untouched |
| Distributed Reference–Operand Binding | outside the ISA; untouched |

## 3. Native MLIR lowering: what the specification exposes and what is missing

The question for each area is whether a compiler can lower soundly from the text alone. Gaps are
numbered G-n. None requires an MLIR construct in the ISA; each is missing *semantic* information.

| Area | Exposed today | Gap |
|---|---|---|
| Instruction operand semantics | Prose tables in §5; field map in `FIELD_SPECS`. | **G-1.** No normative per-opcode operand table (role, read/write/read-write, legal scratchpads). It exists only as prose, in the simulator (`Machine._access`) and in the compiler. The prose is inconsistent: §1 says the VEC queue writes "ACC, VEC, STATE, INP" and §2.2 says WGT is written by "LOAD, COMM", while §5.3 `VCVT` writes WGT; §1 says LOAD writes "INP, WGT, VEC, STATE" while §5.1 `LOAD.IDX` may write ACC. The v1 RTL has VEC→WGT and LOAD→ACC writers (`aix_pkg.sv:119–125`), and E7 says the RTL set is exactly what the table names. `VNEG`, `VFILL` and the `row0`/`col0` operands of `LOAD.2D`/`STORE.2D` are encoded but not described. |
| Read and write memory effects | "Outside the valid region is undefined" (§2.1). | **G-2.** Effects on hidden per-tile state are scattered: valid region, `P-ready` (§6.3), row/2-D kind. A plain write clobbers the whole tile; a `row0` write is a partial update that grows the valid rows (§5.4); in-place VEC operations read and write. A compiler cannot merge two partial loads into one tile, and the text never says so directly. |
| Address spaces | DRAM (device virtual), five scratchpads, sixteen registers. | **G-3.** Aliasing inside the scratchpad space is implicit: a wide ACC tile is four consecutive slots (§6.5); `VCVT … inplace` overlays a BF16 payload on FP32 storage (§6.3). Whether DRAM addresses are per core, per chip or global is unstated. |
| Region and operand-view coverage | Descriptor fields; valid bounds "bound the DRAM access" (§6.2). | **G-4.** No normative footprint formula (E8.5a proposes one for ordering purposes). `LOAD.3D`'s use of the third dimension is one sentence. Bounds against `shape` are checked only for indices (`IDX_RANGE`). Zero strides on a store make one instruction write the same bytes repeatedly; result unstated. |
| Alias-sensitive dependency analysis | Addresses are explicit, so overlap is decidable for static accesses. | **G-5.** Indexed accesses are data-dependent; only a conservative bound exists. Translation can alias distinct virtual ranges (E8.7). Both are limits to state, not to engineer around in the ISA. |
| Ordering and synchronization | §8. | E8 (C3, C4). **G-6.** The specification has no abstract machine precise enough to decide deadlock statically: dispatch is serial in stream order and blocks on a full instruction queue (v1: 16), so two streams with the same per-queue order can differ in liveness. §8.3 makes deadlock freedom a compiler obligation without giving the model to check it against. |
| Resource constraints and target capabilities | §11 table. | **G-7.** "Runtime-discoverable" has no format. Missing as parameters: instruction-queue depth, loop depth, loop-variant fields per instruction, descriptor-table size, `K` limit, wide-tile support, supported opcodes (COMM), which accumulation format the device uses. |
| Numerical-policy preservation | §9 tolerance; E1/E5 formats. | **G-8.** The stream does not say which numerical behaviour it was compiled for, and a device does not report which it implements. K-splitting changes results at the bit level (one rounding per block). This is the recorded numerical-profile discrepancy; **it is not resolved here and E8 does not touch it.** |
| Legal instruction transformations | Almost nothing explicit. | **G-9.** Unstated: that interleaving the linear stream across queues is semantically irrelevant apart from dispatch (G-6); whether fused forms equal their unfused sequences bit for bit; that `accumulate` chains may not be reassociated; that `STORE.IDX` rows are unordered (stated) but `LOAD.IDX` repeats are idempotent (implied by §6.1). A compiler today learns these from the simulator. |
| Completion and retirement | `FINISH`, fault list. | E8 (C14). **G-10.** Status-word layout is unspecified; scratchpad and DRAM state after a fault is unspecified apart from what E8.6 proposes for stores. |

Deliberately **not** proposed for the ISA, and not needed by any gap above: dialect boundaries, SSA
form, pass order, tiling or fusion algorithms, bufferization strategy, slot or register allocation,
software pipelining, tracing or TileLang lowering mechanisms. Ring sizing (§11.1, §11.1a) and the
pipelining guidance of §15 are the places where the current text already leans the other way; they are
classed C in §1.

## 4. Recommended follow-up priorities

| Priority | Item | Why | Size |
|---|---|---|---|
| 1 | Review and rule on E8 (D1–D5) | the compiler's correctness claim is conditional until then; M0 blocker B-M1 | erratum text exists |
| 2 | G-1: one normative, machine-readable operand and access table in `aix-isa`, generated into the SV and C views; fix the §1/§2.2 inconsistency by erratum | removes three hand-kept copies (spec prose, simulator, compiler) and is what a lowering most directly needs | small; data only |
| 3 | G-7: a defined device-descriptor format with the missing limits | target-capability queries; M0 slot and capacity checks | small to medium |
| 4 | G-4, G-2: normative footprint and tile-state effect rules | needed before `LOAD.3D`, indexed and block-scaled lowering | medium, text |
| 5 | G-6: a normative abstract dispatch-and-queue model | deadlock checking without a simulator | medium |
| 6 | Conformance: DRAM check in the reference simulator (E8 D4); RTL vectors for T1, T3, T4, T6 | closes the observed "conformant yet stale" hole | simulator and RTL owners |
| 7 | Editorial split of the specification into normative semantics and non-normative rationale (§11.1, §11.1a, §11.2 results, §15) | makes the compiler independence visible; no semantic change | text only |
| — | G-8 numerical profiles | owned by the architecture and ISA owners under NPD-1 to NPD-6; listed, not prioritised here | — |

Items 2–7 are suggestions for later work packages. None is started.

## 5. Unresolved decisions and external blockers

Erratum decisions D1–D5 and unresolved items U1–U8 are listed in the erratum document §9 and are not
repeated. Additional to those:

| # | Item | Owner |
|---|---|---|
| X1 | Which access table is authoritative where §1/§2.2, §5 and the RTL disagree (G-1) | ISA, RTL |
| X2 | Whether hardware loops remain in the long term (`aix-arch` `docs/10` is a proposal; compiler D-8 holds re-rolling) | ISA, architecture |
| X3 | Numerical profiles: NPD-1 to NPD-6 | architecture, ISA |
| X4 | A native (non-Python) encoder needs `aix-isa` to generate it (M0 B-M3) | ISA |
| X5 | Runtime DRAM ABI and host visibility (`aix-runtime` is empty) | runtime |
| X6 | Reference simulator location (`aix-sim` is empty; the spec names it) | simulator |

## 6. Architecture decisions preserved

- Architecture A remains normative. Architecture B56/S24 remains experimental and is not adopted.
- No executable persistent-product opcode or command encoding is frozen or proposed.
- No opcode, encoding, edge, default or numerical setting is changed.
- The numerical-profile discrepancy and its outstanding owner decisions are left exactly as recorded.
