"""AIX ISA: the single source of truth for the AIX tile accelerator's instruction set.

    model      queues, scratchpads, token edges, Instr / Region / TRef records, device descriptors
    encoding   the normative binary instruction stream (ISA §12): encode(), decode()
    asm        Python assembler DSL: Program, INP/WGT/ACC/VEC/STATE
    generate   SystemVerilog package and C header generated from the tables above

Consumers: aix-sim (functional simulator, cycle model), aix-compiler, aix-rtl, aix-runtime.
"""
from .model import Q, SP, TRef, Region, Instr, DeviceConfig, Fault, EDGES, QUEUE_OF, VEC_OPS, DEVICE_V1, DEVICE_CONFIG_C
from .asm import Program, INP, WGT, ACC, VEC, STATE
from .encoding import encode, decode, EncodeError, OPCODES, FIELD_SPECS

ISA_VERSION = "0.1.0"

__all__ = ["Q", "SP", "TRef", "Region", "Instr", "DeviceConfig", "Fault", "EDGES", "QUEUE_OF", "VEC_OPS",
           "DEVICE_V1", "DEVICE_CONFIG_C", "Program", "INP", "WGT", "ACC", "VEC", "STATE",
           "encode", "decode", "EncodeError", "OPCODES", "FIELD_SPECS", "ISA_VERSION"]
