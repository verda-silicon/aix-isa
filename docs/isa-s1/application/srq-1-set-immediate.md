# SRQ-1: what the `SETSCALE` / `SETMASK` immediate represents (open semantic-representation question)

**Status. Open question, recorded by owner direction (CRV-13).** Static reading only: no test, build or execution;
no encoding, codec, metadata or view change; **no contradiction is asserted.** `SETBASE` is not part of SRQ-1: its
`imm64` / `s32` mismatch is already the contradiction OQ-1 in the accepted corrective data.

## 1. Question

`SETSCALE r, imm` and `SETMASK r, imm` write a 32-bit front-end register. Does the 32-bit immediate field carry
the raw bits of an IEEE binary32 value, or does the encoding perform a numerical conversion (for example, a real
value to a signed integer)? And which interpretation does the architectural register value have?

## 2. Clauses (spec at `f4380312`, unchanged since E9 for these lines)

| Clause | Line | Text (abridged) |
|---|---|---|
| §5 operand notation | 143 | "`r` front-end register (32-bit, 16 registers `R0–R15`)" |
| §5.7 | 259, 261 | `SETSCALE r, imm`: "Softmax scale, etc."; `SETMASK r, imm`: "Band width / tile mask select." |
| §7 | 315 | registers "Written by `VCOUNT`, `RECV.ANY`, `SET*`, and the host … Read by `LOOP` counts and by loop-variant operand fields. There is no ALU" |
| §5.7 `LOOP` | 258 | register form runs ⌈R[r] / step⌉ iterations, 0 when R[r] ≤ 0 (a signed integer reading) |
| §12 prose; E1 | 587; 649 | "Immediates are IEEE binary32; the assembler rounds at emission, and the simulator has always applied immediates as float32" |
| §12 table | 602, 617 | `VSUB`/`VMUL`/`VADD`/`VMAX`: "**f32** imm"; `SETSCALE`/`SETBASE`/`SETMASK`: "**s32** imm", word bits `[31:0]` |

## 3. Encoder and decoder (`python/aix_isa/encoding.py` blob `1943346d`, unchanged by the corrective branch)

| Step | Location | Behaviour for a `s32` field |
|---|---|---|
| assembler | `asm.py:39-41` (`_emit`) | a Python `float` argument is rounded to binary32 (`_f32`); an `int` is passed unchanged |
| encode | `encoding.py:203-204`, `_sbits` `:107-110` | accepts only an `int` (not `bool`) in [−2³¹, 2³¹); stores `v mod 2³²` in word bits `[31:0]`. A `float`, including one already rounded by the assembler, raises `EncodeError`. **No float-to-integer or integer-to-float conversion** |
| decode | `encoding.py:332-333`, `_unsbits` `:113-114` | reads bits `[31:0]` and sign-extends to an `int` |
| `f32` fields, for contrast | `encoding.py:205-208`, `:334-335` | encode the binary32 bit pattern of a float (`struct` `<f`/`<I`), decode the float |

**Correspondence.** For every `v` the encoder accepts, `decode(encode(v)) == v` and the stored bits are the
two's-complement pattern of `v`. Any 32-bit pattern `p` (a binary32 pattern included) is transported unchanged if
the caller supplies the integer whose two's-complement pattern is `p`. **So the encoding transports a raw 32-bit
pattern, typed as a signed integer, and performs no numerical conversion.** It does not interpret the bits as
binary32, and it cannot take a real-valued scale directly.

**Generated views** (`aix_isa_pkg.sv`, `aix_isa.h`): they carry opcodes 37 / 38 / 39 and the increment position
code 4 (`imm`) for field 27; they carry no field type, so they neither confirm nor contradict either reading.

## 4. Consumers, read only (no conformance claimed)

- **RTL** `aix-rtl` `70c28620` (= `675fd184` for these lines) `rtl/front_end.sv:168`:
  `regs[x[83:80]] <= x[31:0]`: the 32 bits are stored unchanged. `:146`: the `LOOP` register form reads
  `$signed(regs[…])`.
- **Simulator** `tcta` `701d7779` `sim/tcta/machine.py:847`: the register takes the Program's `imm` argument
  as given; `:825` reads it as an integer count.
- **No instruction of §5 reads a register as a binary32 value** (§7: registers are read by `LOOP` counts and
  loop-variant fields only). Nothing in the specification consumes a "softmax scale" register.

## 5. Determination and what stays open

| # | Finding |
|---|---|
| SRQ-1a | **Transport: raw bits, no numerical conversion** (determined statically, §3, §4) |
| SRQ-1b | **Interpretation: open.** The §12 table types the field `s32`, distinct from the `f32` VEC immediates, and every register consumer is integer; the §12 prose and E1 say "Immediates are IEEE binary32" without excepting `SET*`; §5.7 calls the `SETSCALE` value a "softmax scale". Whether the prose sentence covers `s32` fields, and what a `SETSCALE` register value means, is not decided by any clause read here |
| SRQ-1c | **Not asserted:** a contradiction. A reading in which the prose sentence concerns only fields typed `f32` is consistent with every clause and every consumer above; so is a reading in which `SETSCALE` holds binary32 bits transported as `s32`. The owner's ruling decides |
| SRQ-1d | **Metadata.** `SETSCALE` and `SETMASK` stay `complete` in the accepted data; neither records the immediate, so no fact depends on SRQ-1. A ruling that changes this would be its own erratum and metadata change |
