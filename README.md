# aix-isa

The instruction set of the AIX tile accelerator, as code. This repository is the
single source of truth for everything the other AIX repositories must agree on:

| What | Where |
|---|---|
| The specification (semantics, scratchpads, data types, token rules, encoding) | `spec/aix-isa-v0.1.md` |
| Data model: queues, scratchpads, token edges, `Instr` / `Region` / `TRef`, device descriptors | `python/aix_isa/model.py` |
| The normative binary encoding (ISA §12): `encode()`, `decode()`, the per-opcode field map | `python/aix_isa/encoding.py` |
| Assembler DSL (`Program`, `INP/WGT/ACC/VEC/STATE`) | `python/aix_isa/asm.py` |
| Generated SystemVerilog package for the RTL decoder and C header for the host runtime | `generated/aix_isa_pkg.sv`, `generated/aix_isa.h` (from `python/aix_isa/generate.py`) |

Consumers: **aix-sim** (functional simulator with token checking, cycle model),
**aix-compiler** (tile-level lowering and token insertion, emits `Instr` lists and
encodes them here), **aix-rtl** (imports `aix_isa_pkg.sv`; its decoder reads
exactly the stream `encode()` writes), **aix-runtime** (`aix_isa.h`).

AIX ISA v0.1.0 is the TCTA ISA v0.1.5 with its errata E1–E7 applied, renamed and
split into these repositories; the opcode numbers, word layout and descriptor
format are unchanged, so streams differ only in the 4-byte magic (`"AIX\0"`).

## Use

```
pip install -e ".[test]"          # or: export PYTHONPATH=python
make test                         # pytest
make gen                          # regenerate generated/ after editing the tables
make check-gen                    # fails if generated/ is stale (CI runs it)
python -m aix_isa opcodes         # the opcode table
python -m aix_isa dump prog.bin   # list an encoded stream
```

```python
from aix_isa import Program, Region, INP, WGT, ACC, Q, encode

a = Region(0x0000, "bf16", (64, 128), (256, 2))
b = Region(0x10000, "bf16", (128, 128), (256, 2))
c = Region(0x100000, "f32", (64, 128), (512, 4))
p = Program()
p.load2d(INP(0), a, 64, 128); p.push(Q.LOAD, Q.MMA)
p.load2d(WGT(0), b, 128, 128); p.push(Q.LOAD, Q.MMA)
p.pop(Q.MMA, Q.LOAD); p.pop(Q.MMA, Q.LOAD)
p.mma(ACC(0), INP(0), WGT(0)); p.push(Q.MMA, Q.STORE)
p.pop(Q.STORE, Q.MMA); p.store2d(ACC(0), c, 64, 128)
p.finish()
blob = encode(p.instrs)           # header, descriptor table, 128-bit words
```

## Changing the ISA

1. Edit `spec/aix-isa-v0.1.md` and add a numbered erratum in §16 (E8 onwards).
2. Edit the tables in `encoding.py` / `model.py`. Opcode numbers are fixed for
   the life of the encoding; new opcodes take the next free number below 63.
3. `make gen` and commit `generated/` with the change; `make test`.
4. Bump `ISA_VERSION` in `python/aix_isa/__init__.py` and `VERSION` in
   `encoding.py` only when the stream format itself changes.

The rule for anything that touches which queue reads or writes which scratchpad
(ISA §1, §2.2, §5; erratum E7): that table is hardware. The RTL instantiates
exactly those (scratchpad, client) pairs, so such a change is an ISA change
first and an RTL change second.
