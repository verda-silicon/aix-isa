"""AIX ISA v0.1 data model: queues, scratchpads, token edges, instruction and descriptor records.

This module is data only. Execution semantics live in the functional simulator (aix-sim); the binary
encoding in `encoding.py`; the assembler DSL in `asm.py`.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

from .source import SourceError, load_encoding_source


class Q(str, Enum):
    LOAD = "LOAD"
    MMA = "MMA"
    VEC = "VEC"
    STORE = "STORE"
    COMM = "COMM"
    FE = "FE"  # front end (control)


class SP(str, Enum):
    INP = "INP"
    WGT = "WGT"
    ACC = "ACC"
    VEC = "VEC"
    STATE = "STATE"


# The tables below are built from the declarative encoding source (data/isa_encoding.json, ISA-S1 S1-b);
# their names, types and contents are those of the hand-written tables they replace (tests/test_s1b_baseline.py).
_SRC = load_encoding_source()
if [q.value for q in Q] != _SRC["queues"] or [s.value for s in SP] != _SRC["scratchpads"]:
    raise SourceError("the Q / SP enumerations disagree with the encoding source")

# Token graph (ISA §8.1). Any PUSH/POP on an edge not listed is BAD_EDGE.
EDGES = {(Q(a), Q(b)) for a, b in _SRC["edges"]}

# Which queue executes which opcode. PUSH/POP are tagged with their own queue at construction.
QUEUE_OF = {o["op"]: Q(o["queue"]) for o in _SRC["opcodes"] if o["queue"] is not None}
VEC_OPS = {op for op, q in QUEUE_OF.items() if q == Q.VEC}


@dataclass(frozen=True)
class TRef:
    sp: SP
    slot: int

    def __repr__(self) -> str:
        return f"{self.sp.value}[{self.slot}]"


@dataclass
class Region:
    """DRAM region descriptor (ISA §3)."""
    base: int
    dtype: str
    shape: tuple  # (d0, d1[, d2]) in logical elements along each axis
    stride: tuple  # bytes per step along each axis
    scale_t: float = 1.0  # per-tensor scale for f8.t
    scales_base: Optional[int] = None  # for *.b32: address of the UE8M0 scale grid
    scales_stride: int = 0  # bytes per row of the scale grid


@dataclass
class Instr:
    op: str
    queue: Q
    args: dict = field(default_factory=dict)
    pc: int = -1
    # fields whose values are loop-variant: name -> per-iteration increment
    incr: dict = field(default_factory=dict)

    def __repr__(self) -> str:
        a = ", ".join(f"{k}={v}" for k, v in self.args.items())
        return f"{self.op}({a})"


@dataclass
class DeviceConfig:
    """Implementation parameters (ISA §11)."""
    T_M: int = 64
    T_K: int = 128
    T_N: int = 128
    T_V: int = 64
    T_VR: int = 512
    T_S: int = 128
    slots: dict = field(default_factory=lambda: {
        SP.INP: 2, SP.WGT: 4, SP.ACC: 6, SP.VEC: 16, SP.STATE: 1})
    # VEC slots >= this index are row tiles [1, T_VR]; below are 2-D [T_M, T_V]
    vec_row_slot_start: int = 8
    fifo_depth: int = 8                     # v0.1.4: 8 on every edge (4 deadlocks the KDA program)
    t_deadlock: int = 1_000_000
    n_regs: int = 16
    # ---- accumulation orders (ISA §9: implementation-defined, deterministic per configuration; the v1 RTL fixes
    #      them to what the RTL does so the RTL can be bit-exact against this simulator) ----
    # MMA: each output element sums its K products sequentially in k order from 0 in float32, the mask (if any)
    # is applied to that sum, then the previous accumulator value is added once (accumulate=1).
    # Row reductions (VROWSUM, VEXP2.SUM): `sum_lanes` lanes, lane l sums columns l, l+L, l+2L, ... sequentially
    # in float32 (columns >= cols_valid contribute 0), then the L partials are added as a binary tree.
    sum_lanes: int = 16
    # MMA accumulation format (ISA §9, erratum E5): "f32" = float32 sequential sums as above (the ASIC
    # configurations), "fixed48" = the KV260 array's 48-bit fixed-point window per output element, rounded once to
    # binary32 at the end (the simulator's fixed48 model). Both are conformant under §9; the RTL is bit-exact to "fixed48".
    acc_mode: str = "f32"


# ISA §11 descriptors. ACC "8 + 2 wide" is 16 slot indices (a wide accumulator is 4 consecutive slots).
DEVICE_V1 = DeviceConfig(acc_mode="fixed48")        # the v1 FPGA core (Kria K26 / KV260), one core
DEVICE_KV260 = DEVICE_V1                             # historical name
DEVICE_CONFIG_C = DeviceConfig(slots={SP.INP: 5, SP.WGT: 32, SP.ACC: 16, SP.VEC: 64, SP.STATE: 2}, fifo_depth=8,
                               t_deadlock=10_000_000)


class Fault(Exception):
    def __init__(self, code: str, queue: Q | None = None, pc: int = -1, **aux: Any):
        self.code, self.queue, self.pc, self.aux = code, queue, pc, aux
        super().__init__(f"{code} queue={queue.value if queue else '-'} pc={pc} {aux}")
