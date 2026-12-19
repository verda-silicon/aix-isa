# S1-d, S1-e and cross-language conformance — implementation plans (not started)

Status: **plans only.** No generator, view or codec has been changed or written. S1-d starts only after
the S1-c schema is accepted; S1-e only after S1-b, S1-c and S1-d are accepted.

## 1. S1-d — generated views

Constraints: the existing C header and SystemVerilog package keep every current symbol, value and line
order for the existing content; additions go in **new** files, so `aix-rtl`'s copy of
`aix_isa_pkg.sv` and any runtime include of `aix_isa.h` are untouched. The RTL owner is not asked to
consume anything.

| View | New file | Content | Derived from |
|---|---|---|---|
| C field accessors | `generated/aix_isa_fields.h` | per opcode and field: `static inline` getter and setter over a 128-bit word held as two `uint64_t` (`lo`, `hi`), plus presence-flag tests; no allocation, C99 | `field_specs`, `stream.word_layout`, `sub_positions`, `flags` |
| SV operand-domain metadata | `generated/aix_isa_domains_pkg.sv` (package `aix_isa_domains_pkg`) | per opcode and operand: a 5-bit scratchpad mask of the **established** domain, a 2-bit effect code, a flag for "conditional / unresolved"; nothing for unresolved domains except that flag | `isa_semantics.json` (established facts only) |
| Derived access table | in the same SV package and in `generated/aix_isa_access.h` | `ARCH_READS[queue]`, `ARCH_WRITES[queue]` 5-bit masks = the derived summary | `semantics.access_summary` |
| Spec fragments | none yet (S1-D3: check, do not generate) | — | — |

Consistency tests (in `aix-isa`):

| # | Test |
|---|---|
| D-1 | every accessor round-trips every field of the reference corpus against `decode` (compiled with the installed C compiler; S1-D4) |
| D-2 | the SV domain masks equal the metadata, parsed from the generated text |
| D-3 | the derived access masks equal `access_summary` and the §1 / §2.2 checks of S1-c |
| D-4 | existing `generated/` files byte-identical (unchanged rule) |
| D-5 | deterministic generation (two runs byte-identical) |

**RTL-owner correspondence handoff** (part of S1-d delivery, not now): a comparison of `ARCH_WRITES` /
`ARCH_READS` with `aix_pkg::SP_WRITERS` / `SP_READERS` mapped from clients to queues. Expected
differences today (static reading): the RTL VEC write client reaches INP, WGT, ACC, VEC and STATE, and
the LOAD client reaches ACC for every load form; the architectural table restricts WGT ← VEC to `VCVT`
and ACC ← LOAD to `LOAD.IDX` (E9). Equal masks would show table equality only, **not** that the RTL
executes the permitted accesses correctly or refuses the others.

## 2. S1-e — native C++ codec

**Standard.** C++17 minimum. The assessment's sketch used `std::span` (C++20) and `Expected` (not
standard; `std::expected` is C++23). Both are replaced:

| Sketch | C++17 replacement |
|---|---|
| `std::span<const uint8_t>` | `struct ByteView { const uint8_t* data; size_t size; }` (and overloads taking `const std::vector<uint8_t>&`) |
| `std::span<const Instr>` | `const Instr* data, size_t count` |
| `Expected<T, Error>` | `template <class T> struct Result { bool ok; T value; Error error; }`, plus `Status` (= `Result<void>`-like: `ok`, `error`) |
| exceptions | none thrown; the codec does not require exception support |

```cpp
// generated: aix_isa_codec.hpp, header-only, C++17, standard library only
namespace aix::isa {
inline constexpr unsigned kEncodingVersion = 1;
enum class Queue : uint8_t { LOAD, MMA, VEC, STORE, COMM, FE };
enum class Sp : uint8_t { INP, WGT, ACC, VEC, STATE };
enum class Opcode : uint8_t { PUSH = 0, /* … generated … */ SETMASK = 39 };
enum class ErrorCode : uint8_t { BadMagic, BadVersion, Truncated, BadOpcode, MissingExtension, CountMismatch,
                                 FieldWidth, MissingArgument, NotBinary32, UnknownDtype, BadRegion, TooManyRegions,
                                 TooManyIncr, UnknownIncrField, BadQualifierValue, NoEncoding /* … */ };
struct Error { ErrorCode code; uint32_t pc; const char* field; };   // field: static string or nullptr
struct TRef { Sp sp; uint16_t slot; };
struct Region { uint64_t base; std::optional<uint64_t> scales_base; uint8_t dtype, ndim;
                uint32_t shape[3], stride[3]; uint32_t scale_t_bits; uint16_t scales_stride; };
struct Incr { uint8_t kind, field, level; int32_t step; };
struct Arg { /* tagged: tref | region index | u32 | s32 | f32 bits | bool | qualifier index | queue */ };
struct Instr { Opcode op; Queue queue; std::array<std::optional<Arg>, 8> args; std::vector<Incr> incr; };
struct Program { std::vector<Region> regions; std::vector<Instr> instrs; };
Result<std::vector<uint8_t>> encode(const Instr* instrs, size_t n, const Region* regions);
Result<Program> decode(ByteView stream);
const OpInfo& info(Opcode);          // generated from field_specs: names, kinds, positions, presence flags
}
```

Scope: encoding, decoding, field-width and presence validation, descriptor packing and sharing in
first-use order, extension words, binary32 immediates by bit pattern. **Out of scope**: token order,
DRAM order, scratchpad capacity, numerical transformation, scheduling, operand-domain legality. Python
`encoding.py` stays the comparison authority. No LLVM or third-party dependency; generated from
`isa_encoding.json` by `aix_isa.generate` (B-M3).

Open before S1-e: S1-D7 (whether the authority's lenient decoding is tightened first). Until it is, the
native decoder must report, for each case of the negative corpus, the same accept / reject outcome as the
authority, and the X-3 test records any intended difference explicitly.

## 3. Cross-language conformance plan (X-1 to X-9)

| # | Test | Inputs | Pass condition | Where | Stage |
|---|---|---|---|---|---|
| X-1 | immutable golden corpus | `tests/baseline/corpus_v1.json` (exists: 8 programs, every opcode, optional-field combinations, loop-variant forms, descriptor sharing, boundaries, immediates) | committed bytes never change; extended only by adding `corpus_v2` | aix-isa | **done (S1-b)** |
| X-2 | native encode | corpus normalized instructions | bytes identical | aix-isa, C++ | S1-e |
| X-2b | native decode, independent field comparison | corpus bytes | native decoded fields, normalized to the corpus form, equal the committed `decoded` member **field by field** — not only re-encode equality | aix-isa, C++ | S1-e |
| X-3 | negative corpus | `tests/baseline/negative_v1.json` (exists: 27 encode, 11 decode cases) | same reject class; documented differences only (S1-D7) | both | **Python done**; C++ S1-e |
| X-4 | seeded differential | a seeded generator of random legal instructions (seed recorded per run) | Python and C++ bytes identical; both decoders give identical normalized fields | aix-isa | S1-e |
| X-5 | generated-view constants | generated files | every code in every view equals the source | aix-isa | exists for SV/C (`test_generate.py`); new views S1-d |
| X-6 | source-migration equality | `tests/baseline/tables_v1.json` | all tables equal | aix-isa | **done (S1-b)** |
| X-7 | specification-table equality | spec text | §12, §8.1, §4, §1, §2.2 equal or recorded gap | aix-isa | **done (S1-c)** |
| X-8 | RTL execution correspondence | corpus streams through the RTL harness | RTL owner's criteria | aix-rtl | **external obligation** |
| X-9 | schema validation and versions | export and mutated exports | validates; malformed and unsupported rejected | aix-isa | **done (S1-c draft)** |

Rule carried into every stage: **encoding validity is not execution legality.** An instruction that
encodes (for example `VFILL`, or `LOAD.IDX` into ACC with an unresolved qualifier, or a queue code that
disagrees with its opcode) is not thereby a conformant executable instruction. Codec tests never assert
legality, and the metadata never infers legality from encodability.
