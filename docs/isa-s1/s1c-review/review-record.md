# S1-c non-author review record (SRV-1 to SRV-9)

## 1. Header

**Reviewer statement.** This review was carried out by an independent agent instance. It took no part in authoring S1-b,
S1-c, the closure records, the errata application or the review authorization. It edited no artifact. It did not ask the
authors any questions; every judgement below comes from the files.

**Scope and authority.** The steps are SRV-1 to SRV-9 of `docs/isa-s1/closure/s1c-dispositions-and-review-plan.md` §3, as
authorized by `docs/isa-s1/application/s1c-review-authorization.md`. The review was read-only. SRV-10 (reproduction) is
not part of this record.

**Basis.** E9 only: `spec/aix-isa-v0.1.md` at commit `6783f6a` (v0.1.0-E9).
- `git show 6783f6a:spec/aix-isa-v0.1.md | shasum -a 256` gives `20d0e3ed31a3e67b30b6aed32da64bb761e9acb54560b63190c08a20482077c6`.
- The pinned workspace copy has the same hash.
- E10 to E13 and every proposal document were not used as a basis. Where a later change is mentioned, it is marked
  *context only*.
- E9-era records used to locate open-item definitions: `docs/review/E9-decision-record.md`, `docs/review/E8-decision-record.md`
  and `docs/review/isa-abstraction-assessment.md`, all at `6783f6a`.

**Pins.**
- Pinned workspace: `/private/tmp/claude-501/s/849513448308/scratchpad/srv10/ws`. A `git archive 64b5e7d` extract was
  compared with it by `diff -rq`, excluding `__pycache__`, `*.egg-info` and `.pytest_cache`, and showed no difference.
- Repository: `/Users/kevinli/Documents/workspace/verda-silicon/aix-isa`, branch `isa-s1/implementation`, head
  `a5ba351cb4dfacc006f782f091e0e81439b29901`.
- Review documents were read from the branch head.

**Hashes verified.** All 11 SHA-256 values of package §2 match in three places:
- the pinned workspace;
- the branch-head working tree;
- `git show 64b5e7d:<file>`.

The "last changed" commits in §2 also match `git log -1`. Details are in §2 of this record.

**Source of each judgement.** Everything was established by static reading and by read-only `python3 -I` scripts over the
JSON files. Nothing was executed from the package.

---

## 2. Results by step

### SRV-1: artifact hashes. **PASS**

Every file has the same hash in the workspace, at branch head and at `64b5e7d`, and that hash is the one in package §2.

| File | Package §2 | Last change (git log, verified) |
|---|---|---|
| `python/aix_isa/data/isa_encoding.json` | `1db05dbf…96c3` ✓ | `b7b2724` ✓ |
| `python/aix_isa/data/isa_semantics.json` | `505fca52…d062` ✓ | `64b5e7d` ✓ |
| `python/aix_isa/data/metadata.schema.json` | `385eb618…4899` ✓ | `64b5e7d` ✓ |
| `python/aix_isa/source.py` | `ec024f65…5256` ✓ | `b7b2724` ✓ |
| `python/aix_isa/semantics.py` | `b18896c8…a912` ✓ | `64b5e7d` ✓ |
| `generated/draft/aix_isa_metadata.json` | `e186642c…190a` ✓ | `64b5e7d` ✓ |
| `generated/aix_isa_pkg.sv` | `31bbb21b…f7b0` ✓ (also equal at `6783f6a`) | `773075f` ✓ |
| `generated/aix_isa.h` | `d11e6bb7…28fc` ✓ (also equal at `6783f6a`) | `773075f` ✓ |
| `tests/baseline/corpus_v1.json` | `b2937618…de57` ✓ | `32b0234` ✓ |
| `tests/baseline/negative_v1.json` | `1575d03b…2396` ✓ | `32b0234` ✓ |
| `tests/baseline/tables_v1.json` | `6f02dd7b…76bf8` ✓ | `32b0234` ✓ |

Other checks:
- `git diff --stat 64b5e7d HEAD -- python generated tests Makefile pyproject.toml` is empty.
- The export's `sources[].sha256` equal the two source files.
- The export's `encoding` and `semantics` members are equal, as parsed JSON, to the two source files.

### SRV-2: MG-1 to MG-7 (migration). **PASS WITH FINDINGS**

These answers come from reading the tests and the code. The tests were not run here.

**MG-1: does every table equal the pre-migration snapshot?** Yes, as far as the test asserts.
- The test is `tests/test_s1b_baseline.py:29-34`. It compares `s1b_corpus.table_snapshot()` with `tables_v1.json`, key set
  and every value.
- The snapshot holds **28** entries, not the "26 tables" the package claims (RVF-13).
- Order is preserved for the ordered tables.
- `QUEUE_OF`, `VEC_OPS` and `EDGES` are compared sorted. `VEC_OPS` and `EDGES` are sets in the original. `QUEUE_OF`'s
  original order depended on `PYTHONHASHSEED` (plan D-1). This is acceptable.
- `tests/s1b_corpus.py`, `test_s1b_baseline.py` and the baseline JSON files were committed in `32b0234`, before the
  migration commit `b7b2724`, and have not changed since. So the comparison function was not edited after the baseline
  was written.
- `produced_at: "2e8b8df"` is a self-declared string. It cannot be verified statically.
- Not captured: LOAD.2D/LOAD.3D used to share one `FIELD_SPECS` list object (`_LD2D`), and VSUB/VMUL/VADD/VMAX shared
  `_BIN`. They are now distinct lists. Equality cannot see this (RVF-13).

**MG-2: are the Python types and public names unchanged?** Yes.
- `git diff 6783f6a 64b5e7d -- python/aix_isa/encoding.py python/aix_isa/model.py` keeps every public name. Only the
  private `_LD2D` and `_BIN` are removed, and `_SRC` and `_ST` are added.
- Types are asserted in `test_s1b_baseline.py:37-45`.
- Behavioural additions:
  - importing `model` or `encoding` now reads and validates a JSON file;
  - it can raise `SourceError` at import (`model.py`, Q/SP check);
  - `pyproject.toml` adds `package-data`.
- `encoding.py`'s docstring drops "is the normative table of §12". That anticipates S1-D8, which is still undecided.
  The source's own `description` already says "Normative within its scope".

**MG-3: do the corpus programs encode to the committed bytes and decode back?** Yes.
- The test is `test_s1b_baseline.py:48-59`.
- It encodes from the builders **and** from the stored normalized form, and decodes back to the stored fields.
- The 8 corpus cases hold 120 instructions and cover all 40 opcodes (checked by script).

**MG-4: are the negative inputs still rejected, and is the decoder's behaviour unchanged?** Yes, with weak assertions
(RVF-14).
- 27 encode negatives are checked by `pytest.raises(EncodeError)` only. Neither the reason nor the message is checked.
- 11 decode cases are compared by outcome class: `EncodeError`, `accepted` or `other:<TypeName>`.
- `"other:error"` matches any exception whose class is named `error`, not only `struct.error`.
- The recorded acceptances match `s1c-metadata-and-schema.md` §2: truncated mid-word, queue/opcode mismatch, unused flag
  bit and reserved header byte.

**MG-5: does a second decoder written only from `isa_encoding.json` agree with the codec?** Only partly (RVF-11).
- The test is `test_s1b_source.py:25-83`.
- It compares opcode, queue, and fields of kind `tref`, `u8`, `u16`, `u32`, `reg` and `f32`.
- It does **not** compare:
  - kinds `s16` (VMASK `q_off`/`k_off`), `s32` (SET*), `flag`, `qual:*`, `queue` (PUSH/POP) and `desc`;
  - the qualifier field;
  - extension entry contents (only the count, `:83`).
- The descriptor layout is checked on corpus case 0 only (`:86-98`).
- The codec itself never reads the layout members of the source:
  - word shifts are hard-coded at `encoding.py:230-342`;
  - struct formats are hard-coded at `:142`, `:147`, `:370` and `:380`.
- So these layouts are documentation whose agreement with the codec rests on this partial test alone.

**MG-6: is the duplicate-key and malformed-source rejection adequate?**
- Duplicate keys are rejected at every nesting level (`source.py:38-53`, `object_pairs_hook`). Invalid UTF-8 and invalid
  JSON are rejected. Adequate.
- Structural validation is **not** complete, contrary to the module docstring ("A malformed source raises SourceError at
  import"). See RVF-12.
- The 14 malformed-source cases in `test_s1b_source.py:112-130` pass by construction.

**MG-7: were the pre-existing tests left unmodified?** Yes.
- `git diff 6783f6a 64b5e7d -- tests/test_encoding.py tests/test_model.py tests/test_generate.py` is empty.
- The files hold 7 + 3 + 4 = 14 test functions.

**Package §3 count, checked statically.** The test functions and parameter sets at `64b5e7d` collect to:

| File | Tests |
|---|---|
| `test_encoding.py`, `test_model.py`, `test_generate.py` | 14 |
| `test_s1b_baseline.py` | 57 |
| `test_s1b_source.py` | 26 |
| `test_s1c_semantics.py` | 36 |
| `test_s1c_spec_consistency.py` | 9 |
| **Total** | **142** |

This agrees with the recorded "142". Whether they pass is SRV-10's question, not this one.

### SRV-3: clause correspondence (sample of established facts). **FAIL** (pass criterion "no fact stated beyond its clause" not met)

**Classes sampled.** The data uses four completeness classes: `complete`, `partial`, `contradictory` and
`encoded-undocumented`. All four are sampled.

**Coverage.** Several records are byte-identical, so one review covers them all (checked by script):
- VROWMAX = VROWSUM;
- VSUB = VMUL = VADD = VMAX;
- VRCP = VLOG2 = VSIGMOID;
- SETSCALE = SETBASE = SETMASK.

Given that, every established fact of every record was in fact read against E9. The table lists **88** of them
in 84 rows, plus the general sections. Paths are relative to `isa_semantics.json` `instructions.<OP>`.

**Outcome codes.**
- **OK:** supported by the cited clause.
- **OK-b:** supported, but the basis is imprecise or incomplete.
- **BEYOND:** stated beyond its clause.
- **WRONG:** contradicted by E9.

| # | Class | Fact (path) | Value | Basis | Outcome | Note / RVF |
|---|---|---|---|---|---|---|
| 1 | complete | PUSH.dram | none | §1, §5 | OK-b | §1/§5 do not say it; §5.6 has no region operand; §8.6.4 names LOAD/STORE as DRAM accessors (RVF-25) |
| 2 | complete | PUSH.constraints[0] | edge-legal, BAD_EDGE | §8.1 | OK-b | §8.1 says "encoding error"; the fault name comes from §10, which is not cited (RVF-3b) |
| 3 | complete | POP.constraints[0] | same | §8.1 | OK-b | same |
| 4 | complete | LOOP.registers[0] | r read when r present | §5.7, §7 | OK | |
| 5 | complete | LOOP.constraints[0] | "depth ≥ 2; the maximum is an implementation parameter" | §5.7 | BEYOND | §5.7 says only "Nesting depth ≥ 2"; §11 has no such parameter (RVF-22) |
| 6 | complete | FINISH.dram | none | §1, §5 | OK-b | RVF-25 |
| 7 | complete | ENDLOOP.dram | none | §1, §5 | OK-b | RVF-25 |
| 8 | complete | SETSCALE.registers[0] | r write | §5.7, §7 | OK | |
| 9 | complete | SETBASE.registers[0] | r write | §5.7, §7 | OK | but the record is `complete` while §5.7 `imm64` contradicts §12 `s32 imm` and 32-bit registers (RVF-7) |
| 10 | partial | LOAD.2D.operands[0].domain | INP/WGT/VEC/STATE | §5.1 | OK | |
| 11 | partial | LOAD.2D.operands[0].effect | write | §5.1 | OK | |
| 12 | partial | LOAD.2D.operands[0].extent (default) | valid-fields | §5.1, §6.2 | BEYOND | established only where row0 = col0 = 0; E9 leaves row0/col0 meaning unspecified, not only nonzero values (RVF-5) |
| 13 | partial | LOAD.2D.operands[0].state.valid_region | replace from fields | §2.1, §6.2 | BEYOND | content follows §6.2 ("mark valid"); the row0 = col0 = 0 default carries RVF-5 |
| 14 | partial | LOAD.2D.operands[0].slots | 1 | §2.1 | OK | |
| 15 | partial | LOAD.2D.dram.bytes (default) | valid-fields | §6.2, §8.6.4 | BEYOND | RVF-5 |
| 16 | partial | LOAD.2D.dram.scales | per-qualifier | §4, App. A, §8.6.4 | OK | |
| 17 | partial | LOAD.2D.constraints[0] | qualifier-destination, BAD_QUALIFIER | §4 | OK-b | §4 names no fault; fault attribution needs §10/E6 (RVF-3b) |
| 18 | partial | LOAD.3D.operands[0].domain | INP/WGT/VEC/STATE | §5.1 | OK | "as above" |
| 19 | partial | LOAD.3D.dram.scales | per-qualifier | §4, App. A, §8.6.4 | OK | |
| 20 | partial | STORE.2D.operands[0].domain | ACC/VEC (+ wide → ACC, status-less case) | §5.2 (+ §6.5) | OK | case has no status (RVF-1) |
| 21 | partial | STORE.2D.operands[0].extent (default) | valid-fields | §5.2, §2.1 | BEYOND | RVF-5; §5.2 says "Write a tile" |
| 22 | partial | STORE.2D.operands[0].slots | 1; wide → 4 | §6.5 | OK | wide case has no status and no basis (RVF-1) |
| 23 | partial | STORE.2D.dram.bytes (default) | valid-fields | §8.6.4 | BEYOND | RVF-5 |
| 24 | partial | STORE.2D.constraints[0] | qualifier-store, BAD_QUALIFIER | §4 | OK-b | RVF-3b |
| 25 | partial | MMA.operands[0].domain | ACC/STATE; wide → ACC | §5.4; §6.5 | OK | case status-less (RVF-1) |
| 26 | partial | MMA.operands[0].effect | write; accumulate → read-write | §5.4 | OK | case status-less and without basis (RVF-1) |
| 27 | partial | MMA.operands[0].extent.cases[0] | row0 ≠ 0 → rows-at-row0 | §5.4 | BEYOND | §5.4 allows row0 ∈ {0, T_M, …} into a taller destination only; no constraint is recorded (RVF-6) |
| 28 | partial | MMA.operands[0].state.valid_region.cases[0] | row0 ≠ 0 → union-rows at row0 | §5.4 | BEYOND | RVF-6 |
| 29 | partial | MMA.operands[0].slots | 1; wide → 4 | §6.5 | OK | case status-less (RVF-1) |
| 30 | partial | MMA.operands[1].domain | INP/ACC | §5.4, §6.3 | OK | |
| 31 | partial | MMA.operands[1].requires[0] | p-ready if a ∈ ACC, ACC_NOT_CONVERTED | §6.3 | OK | |
| 32 | partial | MMA.operands[1].extent | operand-valid | §2.1 | BEYOND (minor) | §2.1 does not state what MMA reads; §8.4 VALID_MISMATCH presumes MMA can read beyond the valid region (RVF-34) |
| 33 | partial | MMA.operands[2].domain | WGT | §5.4 | OK | |
| 34 | partial | MMA.constraints[0] | K ≥ 1, BAD_SHAPE | E6 | OK | |
| 35 | partial | MMA.constraints[1] | K ≤ 128 if device acc_mode = fixed48, BAD_SHAPE | E6 | OK | `acc_mode` is an E5 simulator member, not a §11 parameter (RVF-20) |
| 36 | partial | MMA.constraints[2] | described, VALID_MISMATCH | §6.2, §8.4 | OK | |
| 37 | partial | MMA.T.operands[2].domain | WGT (read transposed) | §5.4 | OK | |
| 38 | partial | MMA.MASKED.operands[0].extent.cases[0] | row0 ≠ 0 → rows-at-row0 | §5.4 | BEYOND | RVF-6 |
| 39 | partial | MMA.MASKED.operands[3].domain | VEC/ACC | §5.4 | OK | |
| 40 | partial | MMA.MASKED.operands[3].requires[0] | kind-2d if mask ∈ VEC | §5.4 | OK | |
| 41 | partial | VROWMAX.operands[1].extent | operand-valid | §5.3 | OK | "over valid cols" |
| 42 | partial | VROWMAX.operands[0].domain | VEC | §5.3 | OK | |
| 43 | partial | VSUB.operands[0].effect | read-write | §5.3 | OK | "in place" |
| 44 | partial | VSUB.operands[0].extent | operand-valid | §5.3 | BEYOND | §5.3 states no extent; this is TS-2's own subject (RVF-2) |
| 45 | partial | VSUB.constraints[0] | exactly one of vec / imm | §5.3, §12 | OK | |
| 46 | partial | VNEG.operands[0].domain | ACC/VEC | §5.3, E9 | OK | |
| 47 | partial | VNEG.operands[0].extent | operand-valid | E9 | OK | "every element of the valid region" |
| 48 | partial | VNEG.operands[0].state.valid_region | preserve | E9 | OK | |
| 49 | partial | VNEG.element_semantics | IEEE 754 negate, exact | E9 | OK | verbatim from E9; see RVF-28 on the member |
| 50 | partial | VSCALE_ACC.operands[0].extent | operand-valid | §5.3 | BEYOND | §5.3 writes `acc[r, :]` (whole row) (RVF-2) |
| 51 | partial | VSCALE_ACC.operands[0].slots | 1; wide → 4 | §6.5 | OK | case status-less (RVF-1) |
| 52 | partial | VGATE.operands[0].effect | read-write | §5.3 | OK | `acc = acc ∘ src` |
| 53 | partial | VGATE.operands[1].requires[0] | kind-2d if vec ∈ VEC | §5.3 | OK | |
| 54 | partial | VCVT.operands[0].domain | INP/WGT/ACC/STATE; inplace → ACC | §5.3, E9 | OK | |
| 55 | partial | VCVT.operands[0].state.p_ready.cases[0] | inplace → set | §6.3 | OK | |
| 56 | partial | VCVT.operands[0].state.p_ready (default) | value "not-applicable" | §6.3 | OK-b | P-ready is stated only for ACC; the vocabulary is unchecked (RVF-10) |
| 57 | partial | VCVT.operands[0].extent.cases[0] | row0 ≠ 0 → rows-at-row0 | §5.3 | OK | VCVT text sets no row0 restriction |
| 58 | partial | VCVT.constraints[0] | same-tile when inplace | §5.3 | BEYOND (minor) | §5.3 describes the dst = src form; it does not make inplace with dst ≠ src illegal (RVF-23) |
| 59 | partial | VCVT.constraints[1] | described, **fault BAD_SHAPE** | §5.3 | BEYOND | no E9 clause attributes BAD_SHAPE to VCVT row0; `VCVT.faults` is `[]` (RVF-3) |
| 60 | partial | VCOPY.operands[0].extent | source-valid | §5.3 | BEYOND | "Exact copy" states no extent (RVF-2) |
| 61 | partial | VCOPY.constraints[0] | same-scratchpad | §5.3 | OK | |
| 62 | partial | VEXP2.operands[0].extent | operand-valid | §5.3 | BEYOND | RVF-2 (also VEXP2.SUM t, VRCP/VLOG2/VSIGMOID t) |
| 63 | partial | VEXP2.SUM.operands[1].effect | write | §5.3 | OK | |
| 64 | partial | VTOPK.operands[0].requires[0] | kind-row | §2.2 | OK | "VTOPK writes row tiles" |
| 65 | partial | VTOPK.constraints[0] | k ≤ T_V | §5.3 | OK | |
| 66 | partial | VTOPK.registers[0] | base_reg read when present | §5.3, §5.7 | OK | |
| 67 | partial | VCOUNT.registers[0] | r write | §5.3, §7 | OK | |
| 68 | partial | VCOUNT.operands[0].extent | operand-valid | §2.1 | BEYOND (minor) | §5.3 "Count entries of idx in [0, bound)" does not limit to valid entries (RVF-34) |
| 69 | partial | VSEL.operands[3].domain | VEC/ACC | §5.3 | OK | |
| 70 | partial | RECV.operands[0].domain | INP/WGT/VEC | §5.5 | OK | |
| 71 | contradictory | LOAD.IDX.operands[0].domain | INP/WGT/ACC/VEC | §5.1, E9 | OK | |
| 72 | contradictory | LOAD.IDX.operands[0].extent | index-rows | §6.1 | OK | |
| 73 | contradictory | LOAD.IDX.operands[1].requires[0] | kind-row, **fault BAD_SHAPE** | §2.2, §5.1 | BEYOND | kind-row is stated (§5.1 "i32 row tile"); the BAD_SHAPE attribution is stated nowhere (RVF-3) |
| 74 | contradictory | LOAD.IDX.operands[1].requires[1] | ≥ nrows valid entries, IDX_SHORT | §6.1, §8.4 | OK | |
| 75 | contradictory | LOAD.IDX.dram.scales (default) | **in-row** | §6.1, App. A | WRONG | §6.1's in-row rule applies to block-scaled formats; `f8.t` keeps its scale in the descriptor (§4, App. A), and bf16/f32/i32 have none (RVF-4) |
| 76 | contradictory | LOAD.IDX.constraints[0] / [1] / [3] | row_bytes multiple of 64; nrows ≤ T_M; index range, skip −1, IDX_RANGE | §6.1 | OK | |
| 77 | contradictory | STORE.IDX.operands[1].requires[0] | kind-row, **fault BAD_SHAPE** | §2.2, §5.2 | BEYOND | kind comes from "same index semantics as LOAD.IDX" (should cite §5.1/§6.1); fault unsupported (RVF-3) |
| 78 | contradictory | STORE.IDX.constraints[0] / [1] | duplicate indices undefined; index range | §5.2; §5.2, §6.1 | OK | |
| 79 | contradictory | VMASK.operands[0].effect | read-write | §5.3 | BEYOND (minor) | "Write −inf into acc per mask" states a partial write, not a read (RVF-17) |
| 80 | contradictory | VMASK.operands[1].domain | VEC | §5.3 | OK | |
| 81 | contradictory | SEND.operands[0].domain | INP/WGT/VEC/ACC | §5.5 | OK | |
| 82 | contradictory | SEND.dram | none (note: v1 DRAM emulation) | §5.5, §8.6.6 | OK | |
| 83 | contradictory | RECV.ANY.operands[0].effect | write | §5.5 | OK | |
| 84 | encoded-undocumented | VFILL.dram | none | §1, §5 | BEYOND (minor) | E9: VFILL's semantics are "not specified"; §1/§5 do not state "no DRAM" (RVF-24) |

The table has 84 rows covering 88 established instruction facts, because rows 76 and 78 group several LOAD.IDX and
STORE.IDX constraints. By class: complete 9, partial 61, contradictory 13, encoded-undocumented 1.

**General sections.**
- `qualifier_destinations.load` (7 facts) and `.store`: OK against the §4 table and the §4 rules.
- `fault_classes`: 12 established, all OK (§8.3, §8.4, §10, §3, §6.1).
- GR-2, GR-3, GR-4, GR-5, GR-7 and GR-8: OK.
- GR-1: OK-b. It adds "that wrote it" to §2.1.
- GR-6: BEYOND. "Neither implies the other" is a modelling principle; §2.1 and §6.3 do not state it (RVF-21).

**Tally of the 84 rows.**

| Outcome | Rows |
|---|---|
| OK | 54 |
| OK-b | 8 |
| BEYOND | 21 (of which 5 are marked minor) |
| WRONG | 1 |

Facts are affected beyond the rows, because some records are identical:
- RVF-2 affects 11 established facts;
- RVF-5 affects 5;
- RVF-6 affects 4;
- RVF-3 affects 3 (BAD_SHAPE).

No wrong clause number was found. All 34 distinct basis strings resolve to an existing heading, erratum row or appendix of the
E9 text (checked by script). The bare "§5" is used 32 times and is a chapter, not a clause (RVF-25).

### SRV-4: open items named by `unresolved` and `contradictory` facts. **PASS WITH FINDINGS**

**Internal resolution.**
- Every `unresolved` and `contradictory` fact names at least one item.
- Every name resolves to `isa_semantics.json` `open_items`. `cross_check`, `semantics.py:134-139`, enforces this, and a
  script confirmed it independently.
- No status/kind mismatches: no `contradictory` fact points at a non-contradiction item, and none the other way round.

**External definition at the E9 basis.**

| Item | Defined outside the metadata? | Where |
|---|---|---|
| TS-1, Q-1, AT-7, M-1 to M-7 | yes | `docs/review/E9-decision-record.md` §2 (`6783f6a`); TS-1, AT-7 also spec §5.3 / §16 |
| G-4 | yes | `docs/review/isa-abstraction-assessment.md`, `E8-decision-record.md`; spec §5.1, §5.2 |
| **TS-2, TS-3, TS-4, OD-1, OD-2, OD-3, OD-4** | **no** | defined only in `isa_semantics.json` `open_items`. At `6783f6a` and at `64b5e7d`, `git grep` finds them only in the metadata, the export and one test comment. They first appear in documents later on the branch |

**Orphans.** Under the plan's definition ("names an open item that exists") there are none. Seven items, however, exist
only as self-definitions of the artifact under review (RVF-26).

**Further observations.**
- **M-7** is classified `question` in the metadata. The E9 decision record lists M-7 under "Prose / encoding mismatch"
  together with M-1 to M-6. M-7 is declared in `VTOPK.open` but **no fact carries it**: `VTOPK.operands[1].domain` is
  established ACC. M-7 is the only item that no fact uses (RVF-27).
- **M-5** is declared in `SEND`, `RECV` and `RECV.ANY` `open`. It is reached only through the `faults` string
  `BAD_OPCODE`, not through any fact's `open`. `fault_classes.BAD_OPCODE` is `contradictory` (M-5).
- **NPD-1 to NPD-6** are cited only in the free text `numerics.note`. They are not in `open`, so `cross_check` does not
  see them. They are defined in the E8 records.
- **M-8** is cited by the review package (§6, S1-D10) and the plan (§2 "M-8 now resolved by E10"). It has **no record**
  in the E9 metadata or in any document at `64b5e7d`. *Context only:* it is defined later on the branch.
- The **TS-2** note says the attribute an instruction leaves is stated "for LOAD.2D/3D (§6.2)". Yet
  `LOAD.3D.operands[0].state.valid_region` is `unresolved` (G-4). The metadata is internally inconsistent here (RVF-26).

### SRV-5: SCP-1 (absence is not permission). **PASS WITH FINDINGS**

What was searched:
- `semantics.py`, `source.py`, `encoding.py`, `__main__.py`, `generated/aix_isa.h` and `generated/aix_isa_pkg.sv`, by
  reading;
- the schema and the five review documents, by reading and by `grep` for absen|permit|allowed|legal|default.

**No code path evaluates constraints, so none reads a missing constraint as "permitted".** The generated headers carry
no metadata. Related findings:

1. **Absence of a `status` is read as "established".** `semantics.py:206` and `:220` use
   `c.get("status", "established")`. A case without a status therefore contributes to `derived.access_summary`. The schema
   makes `case.status` optional (`$defs.case` requires only `when`). Ten such cases exist, and seven of them have no
   basis. This is the same failure as SCP-1, applied to status (RVF-1).
2. **Absences in the data with no open item**, which a consumer would read as "no requirement":
   - 31 VEC-capable tile operands have no tile-kind requirement, and TS-4 is applied only to VROWMAX/VROWSUM dst and
     VCOUNT idx (RVF-8);
   - SETBASE `imm64` against `s32` (RVF-7);
   - LOOP `step = 0` in a `complete` record (RVF-35);
   - MMA has no `row0 ∈ {0, T_M, …}` constraint (RVF-6).
3. **The export carries no consumer rule** stating SCP-1 or SCP-4. The plan (SC-1) defers this to the next schema
   revision.
4. **The documents present absence as conditionally acceptable** ("acceptable in a `partial` record", plan §2 SC-7). That
   invites the converse reading for `complete` records, where absences also exist (RVF-35).

### SRV-6: SCP-2 (data effect, state effect and ordering classification are distinct). **FAIL** (pass criterion "`access_summary` labelled as ordering" not met), with findings

**Data effect and state effect: separated.**
- `operand.effect` and `operand.state.{valid_region, p_ready}` are separate members in `$defs.operand`.
- State requirements (`requires`) are separate from reads. No record reduces a `p-ready` requirement to a read.
- `test_s1c_semantics.py:146-154` asserts this on VCVT, MMA and VNEG.

**Ordering classification: there is no member for it.**
- `effect` is the only access fact.
- `derived.access_summary` is computed from `effect` (data effect) and `domain` (`semantics.py:225-239`).
- `$defs.access_summary` and `properties.derived` carry no `description` or label at all. The only label is the code
  docstring "(queue -> reads / writes) derived from ESTABLISHED operand domains" (`semantics.py:4`, `:226`).
- The summary is tested against the §1 and §2.2 tables (`test_s1c_spec_consistency.py:85-106`). E9 defines those tables
  as summaries of operand **domains**, that is, (scratchpad, queue) **permissions** (E7/AT-6). So the summary is
  data-effect-derived, compared against permissions, and labelled as neither (RVF-9).

**Collapse inside `effect`.** `VMASK.operands[0].effect` is `read-write`, but §5.3 states only a masked write. The
conservative ordering-style choice is stored as a data effect (RVF-17).

**Derivation does not follow the documented semantics.** `_effects` and `_domain` take the **union** of the default and
all cases. The documented predicate semantics are first-match (`s1c-metadata-and-schema.md` §3). The union only
over-approximates, but it is not the documented reading (RVF-9).

### SRV-7: SCP-3 (no predicate atom on a valid-region-derived or runtime quantity). **PASS WITH FINDINGS**

**Distinct atoms in the data.** These cover `when`, `applies_when` and `present_when`, and were extracted by script:

| Atom kind | Atoms |
|---|---|
| encoded field, `eq` | `accumulate` = true, `inplace` = true, `wide` = true; `region.dtype` = f8.b32 / f4.b32 |
| encoded field, `present` | `vec`, `val`, `base_reg`, `r` |
| encoded field, `ne` | `row0` ≠ 0, `col0` ≠ 0 |
| operand scratchpad | `operand a/dst in [ACC]`, `operand mask/vec in [VEC]`, `operand_in [ACC]` |
| device | `device acc_mode` = fixed48 |

**No atom references a valid region, N, K or any other valid-region-derived quantity.**

Findings:
- `row0` and `col0` are loop-variant fields (`isa_encoding.json` `incr_fields`; spec §5.7 and §12 extension words). Their
  effective value is `field + Σ iₗ·stepₗ`, set per iteration at dispatch, and with a register-form loop it depends on
  runtime registers. Neither the schema nor the documents say whether an atom is evaluated on the encoded value or on the
  effective value. Not a valid-region quantity, but a runtime-dependent one (RVF-18).
- The scratchpad code of a tile reference is not loop-variant: the increment kinds touch only the slot. So
  `operand … in` atoms are static.
- `region.dtype` is a descriptor-table value. `cross_check` admits it (`semantics.py:143`), but it is not in the
  documented atom list (RVF-19).
- `device acc_mode` names an E5 simulator member. §11 defines no such descriptor parameter, and the device-atom namespace
  is undefined (RVF-20).
- **The constraint vocabulary does carry a valid-region-derived quantity**: `operand-extent` with `quantity: "K"` (MMA
  k-nonzero, k-max-fixed48). It is a constraint, not a predicate, so SCP-3 is not violated. It is relevant to SC-10: the
  schema already represents one runtime-derived extent in constraints.

### SRV-8: SCP-5 (no numerical value, metric or profile field). **PASS WITH FINDINGS**

**Schema (`metadata.schema.json`).** No member for accuracy, ulp, tolerance, metric, reference, special values, NPF- or
PGR- fields (grep). The only numerics member is `instruction.numerics {basis, note}`.

**Data.** All integers are legality or shape constants:

| Location | Values |
|---|---|
| `value` | 64, 128, 1 |
| `skip_value` | −1 |
| `slots` | 4 |
| `default` | 1 |
| `ne` | 0 |
| `source_version` | 1 |

There is no metric, tolerance or profile value. The `MMA*` `numerics` objects reference §9, E1 and E5 and name NPD-1 to
NPD-6 as open.

Findings (RVF-28):
- **`element_semantics` is a numerics carrier.** `VNEG.element_semantics.statement` ("IEEE 754 negate … NaN and ±0
  included; exact") is a bit-level numeric rule. It is normative E9 text, so it is not wrong. But
  `s1c-metadata-and-schema.md` §3 says "Numerics are referenced … and never represented". The free-text members `note`
  and `statement` can likewise carry numerics, and the schema does not prevent it.
- **References by clause are incomplete.**
  - SFU ops: §9 accuracy and the `VEXP2` exact-zero rule.
  - VROWMAX: E6 `+0 > −0` tie.
  - VROWSUM and VEXP2.SUM: E1 lane order.
  - Dequantizing loads: §4, §9.
  - None of these records carries a `numerics` reference. Only MMA, MMA.T and MMA.MASKED do.

### SRV-9: SC-1 to SC-10. See the verdict table in §4.

**SC-6 counts verified.** Counting every object with a `status` member inside `instructions`, including status-bearing
`cases`, gives exactly **320 established, 86 unresolved, 8 contradictory and 69 not-applicable**. The per-opcode figures
of `s1c-metadata-and-schema.md` §4 also match. The counts depend on a counting rule that is not stated anywhere. They
exclude:
- the 10 status-less cases (RVF-1);
- `general_rules`: 8 established;
- `fault_classes`: 12 established, 1 contradictory;
- `qualifier_destinations`: 8 established, 1 contradictory.

So the source holds 348 established and 10 contradictory status-bearing facts in all. Counting top-level facts only
(excluding all cases) would give 314 / 75 / 5 / 69.

---

## 3. Discrepancies

Severity scale:
- **blocking:** an established fact that is unsupported or wrong, failing the SRV-3 pass criterion, which a consumer
  would rely on;
- **significant:** an enforcement or expressiveness defect, or a documented claim that is untrue;
- **minor:** a local inaccuracy or a weak test;
- **editorial:** wording or reference only.

**RVF-1 (significant). Status-less cases are treated as established and escape the basis check.**
- **Location:** `metadata.schema.json` `$defs.case` (`status` optional); `semantics.py:206`, `:220`
  (`c.get("status", "established")`); `semantics.py:129-135` (checks only dicts that have `status`).
- **What is wrong:** ten cases have no status:
  - STORE.2D src domain and slots;
  - MMA acc domain, effect and slots;
  - MMA.T acc effect;
  - MMA.MASKED acc effect;
  - VSCALE_ACC acc slots;
  - VCVT dst domain;
  - VCVT src effect.

  Seven of them have no `basis`. `derived.access_summary` consumes them as established. "Only `established` may be relied
  on" (SC-1) and "every established fact has a clause basis (enforced by `cross_check`)" (s1c doc §4) are therefore not
  enforced for cases, and SC-6's counts silently exclude them.
- **Evidence:** script listing (SRV-5 item 1); `test_s1c_semantics.py:151-152` relies on two of these cases.

**RVF-2 (blocking). Written extents are established beyond §5.3, contradicting the metadata's own TS-2.**
- **Location:** 11 facts:
  - `operands[0].extent = operand-valid` in VSUB, VMUL, VADD, VMAX, VSCALE_ACC, VEXP2, VEXP2.SUM, VRCP, VLOG2 and VSIGMOID;
  - `VCOPY.operands[0].extent = source-valid`.
- **What is wrong:** §5.3 states no extent for these instructions. Only VNEG has one, through E9 ("every element of the
  valid region"). VSCALE_ACC's text `acc[r, :]` literally denotes the whole row. TS-2's own title is "Valid-region
  attribute **and written extent** of instructions without rows_valid / cols_valid fields". The same metadata correctly
  leaves VROWMAX dst, VGATE acc, VMASK acc, VSEL dst, VTOPK idx/val and RECV dst extents unresolved (TS-2).
- **Evidence:** SRV-3 rows 44, 50, 60, 62; `open_items.TS-2`.

**RVF-3 (blocking). Fault attributions are stated by no E9 clause.**
- **Location:**
  - `LOAD.IDX.operands[1].requires[0].fault = BAD_SHAPE`;
  - `STORE.IDX.operands[1].requires[0].fault = BAD_SHAPE`;
  - `VCVT.constraints[1].fault = BAD_SHAPE` (a `described`, `checkable: false` constraint).
- **What is wrong:** §10 lists BAD_SHAPE only as a "decode" fault, and E6 attributes it only to MMA K. Nothing attributes
  it to a non-row index tile or to VCVT `row0`. Two internal inconsistencies follow:
  - `LOAD.IDX.faults` lists BAD_SHAPE only because of the invented attribution;
  - `VCVT.faults` is `[]` although its constraint names BAD_SHAPE. `cross_check` does not check that constraint faults
    are a subset of record faults.
- **RVF-3b (minor), the same pattern with weaker impact:**
  - `qualifier-destination` and `qualifier-store` attach BAD_QUALIFIER with basis §4 only, though §4 names no fault (§10
    and E6 imply it);
  - `edge-legal` attaches BAD_EDGE with basis §8.1 only, which says "encoding error".

**RVF-4 (blocking). LOAD.IDX scales are "in-row" for every qualifier.**
- **Location:** `LOAD.IDX.dram.scales` (default `in-row`, cases only for f8.b32 and f4.b32 under M-6).
- **What is wrong:** §6.1 requires in-row scales for **block-scaled** formats used with LOAD.IDX.
  - `f8.t` has "one FP32 scale per tensor (scale in descriptor)" (§4 table; Appendix A "FP32 scale in the descriptor").
    §6.1 itself uses `f8.t` with LOAD.IDX for Engram rows.
  - `bf16`, `f32` and `i32` have no scales.
  - The established default is therefore wrong for `f8.t`, and meaningless for unscaled qualifiers.
- **Evidence:** spec lines 119, 242, 244, 601.

**RVF-5 (significant). `row0 = col0 = 0` is treated as the specified case.**
- **Location:**
  - LOAD.2D: `operands[0].extent`, `state.valid_region`, `dram.bytes`;
  - STORE.2D: `operands[0].extent`, `dram.bytes`.

  Each is established by default and unresolved only when `row0 ≠ 0` or `col0 ≠ 0`.
- **What is wrong:** E9 §5.1 and §5.2 say the fields' "addressing meaning is not specified in v0.1 (open item G-4)". It
  does not say that zero is neutral. The reading is plausible, since any offset interpretation makes zero neutral, but it
  is an assumption, not a clause. `test_s1c_semantics.py:138-143` hard-codes the shape.

**RVF-6 (significant). The MMA `row0` cases extend beyond the §5.4 addendum.**
- **Location:** `MMA` and `MMA.MASKED` `operands[0].extent.cases[0]` and `state.valid_region.cases[0]`.
- **What is wrong:** they are established for every `row0 ≠ 0`. §5.4 restricts the form to `row0 ∈ {0, T_M, …}` and a
  taller destination. No constraint records that restriction, and the schema's `multiple-of` takes an integer `value`,
  not a device parameter, so it cannot express it.

**RVF-7 (significant). An E9 prose/encoding mismatch is not recorded.**
- **Location:** `SETBASE` (`completeness: complete`).
- **What is wrong:**
  - §5.7 has `SETBASE r, imm64`;
  - §12 encodes `s32 imm`;
  - registers are 32-bit (§5, §7).

  This is the same type of mismatch as M-1 to M-4, but there is no open item and no `contradictory` fact, and the record
  claims `complete`.

**RVF-8 (significant). Tile-kind requirements are absent with no open item.**
- **Location:** 31 VEC-capable operands without a `kind-row` or `kind-2d` requirement, among them:
  - VSUB/VMUL/VADD/VMAX `vec` ("per-row", §5.3; per-row vectors are 2-D VEC tiles, §2.2);
  - VSCALE_ACC `vec`;
  - VEXP2 and VEXP2.SUM `vec`;
  - VMASK `vec`;
  - VCOPY;
  - VSEL;
  - LOAD.*/STORE.* VEC operands.
- **What is wrong:** TS-4 is applied only to VROWMAX/VROWSUM dst and VCOUNT idx. Plan of record D-5 shows it was added to
  VCOUNT and VROWMAX/VROWSUM to satisfy the cross-check "partial with every fact established", not as a uniform rule. A
  consumer reads the absence as "no requirement" (SCP-1).

**RVF-9 (significant). `derived.access_summary` is unlabelled, and its derivation does not match the proposed label.**
- **Location:** `$defs.access_summary` and `properties.derived` (no description); `semantics.py:202-239`.
- **What is wrong:**
  - It is computed from data `effect` and `domain`.
  - It is checked against the permission tables of §1 and §2.2.
  - It uses a union over cases, whereas predicates are documented as first-match.
  - It is not labelled as an ordering classification, so the SRV-6 criterion fails.
  - It could not truthfully be labelled one without changing its derivation: E4 makes UNTOKENED checks by operand
    reference.

**RVF-10 (significant). Value vocabularies presented as closed are free strings.**
- **Location:** `$defs.fact.default → $defs.value` (any string, integer, boolean or null).
- **What is wrong:**
  - `operand.effect.default`, `state.p_ready` (doc: "set · clear · not-applicable"), `extent` and `dram.bytes/scales`
    are unconstrained. Only `case.effect` has an enum.
  - A misspelt effect default would vanish from `access_summary` (`_effects` matches exact strings).
  - The extent and DRAM vocabularies are defined nowhere: `valid-fields`, `operand-valid`, `source-valid`,
    `rows-at-row0`, `index-rows`, `index-entries`, `in-row`, `per-qualifier`.

**RVF-11 (significant). The S1-b second decoder (MG-5) covers only part of the layout.**
- **Location:** `test_s1b_source.py:63-98`.
- **What is wrong:** see SRV-2, MG-5. The kinds `s16`, `s32`, `flag`, `qual:*`, `queue` and `desc`, the qualifier field
  and the extension entry contents are not compared, and the descriptor layout is checked on one case. The codec does not
  read the layout members (`encoding.py:142`, `:147`, `:230-342`, `:370`, `:380`). Yet the source's `description` calls
  the file "Normative within its scope", which S1-D8 would ratify.

**RVF-12 (minor). Gaps in `source.py` structural validation.**
- **Location:** `source.py:81-133`.
- **What is wrong:** the docstring says a malformed source "raises SourceError at import". Gaps:
  - `header_layout`, `descriptor_layout`, `word_layout`, `sub_positions`, `tref_layout` and `extension` are checked for
    presence only;
  - `st["extension"]["opcode"]` is read unchecked, giving a KeyError or TypeError;
  - `absent_u64` is unchecked (ValueError at import);
  - a non-string `kind` gives an AttributeError;
  - `clauses`, `description` and `isa_version` are unchecked;
  - no width checks: queues against 3 bits, scratchpads against 4, qualifier tables against 7, `incr_fields` against 6,
    dtypes against 8;
  - fields of kind `flag` are not checked against `flags` (a KeyError at encode time, `encoding.py:211`, `:316`).

**RVF-13 (minor). Snapshot count and aliasing.**
- **Location:** package §4 MG-1 and s1c doc §2 ("26 tables").
- **What is wrong:**
  - `tables_v1.json` holds 28 entries.
  - The aliasing of `FIELD_SPECS["LOAD.2D"] is FIELD_SPECS["LOAD.3D"]` (and the `_BIN` group) is lost. That is
    unobservable by equality and is neither tested nor recorded.

**RVF-14 (minor). Negative-corpus assertions are weak.**
- **Location:** `test_s1b_baseline.py:62-77`.
- **What is wrong:** only the exception type is asserted, and `other:error` matches any exception class named `error`.

**RVF-15 (minor). `not-applicable` is used to mean "no effect".**
- **Location:** `state.p_ready` of ACC-capable read operands: STORE.2D/STORE.IDX src, VROWMAX/VROWSUM src, MMA* a,
  VCVT src, VTOPK src, VSEL a/b/mask, VGATE vec, SEND src.
- **What is wrong:** the documented meaning is "the attribute does not exist for this operand". It does exist on ACC.
  These facts are part of the 69.

**RVF-16 (minor). `not-applicable` is asserted for operands with an unresolved domain.**
- **Location:** `VEXP2.SUM.operands[1].state.p_ready` (domain OD-3); `RECV.ANY.operands[0].state.p_ready` (domain OD-4).
- **What is wrong:** if either domain includes ACC, P-ready applies. VGATE and VMASK acc, with unresolved domains, use
  TS-1 with `applies_when` instead.

**RVF-17 (minor). VMASK acc effect is `read-write`.**
- **What is wrong:** §5.3 says "Write −inf into acc per mask". A partial write is recorded as a data read (SCP-2).

**RVF-18 (minor). Predicates on loop-variant fields have no defined evaluation point.**
- **What is wrong:** `row0 ≠ 0` and `col0 ≠ 0` sit on loop-variant fields (§5.7, §12 extension words, `incr_fields`). It
  is unstated whether atoms evaluate on the encoded value or on the effective value at dispatch.

**RVF-19 (minor). Undocumented `region.dtype` pseudo-field.**
- **What is wrong:** a descriptor-table value is accepted as a predicate field (`semantics.py:143`). It is not in the
  documented atom list (s1c doc §3).

**RVF-20 (minor). Undefined device-atom namespace.**
- **What is wrong:** `device acc_mode` is an E5 simulator member (`DeviceConfig.acc_mode`), not a §11 descriptor
  parameter.

**RVF-21 (minor). General-rule wording.**
- GR-6 states a modelling principle ("neither implies the other") as established with basis §2.1, §6.3, which do not
  state it.
- GR-1 adds "that wrote it" to §2.1 (editorial).

**RVF-22 (minor). LOOP depth statement.**
- **What is wrong:** `LOOP.constraints[0].statement` adds "the maximum is an implementation parameter". §5.7 says only
  "≥ 2", and §11 lists no such parameter.

**RVF-23 (minor). VCVT same-tile constraint.**
- **What is wrong:** `VCVT.constraints[0]` makes `dst = src` a legality constraint whenever `inplace` is set. §5.3
  describes the in-place form; it does not state that the other combination is illegal.

**RVF-24 (minor). VFILL `dram: none` is established.**
- **What is wrong:**
  - E9 says VFILL's semantics are "not specified".
  - The basis §1, §5 does not state "no DRAM access"; §8.6.4 is the closest clause.
  - `test_nothing_about_vfill_is_established` (`test_s1c_semantics.py:124-128`) checks operands only, so its name
    overstates.

**RVF-25 (editorial). Chapter-level basis.**
- **What is wrong:** the basis "§5" (32 uses, including every `dram: none` with "§1, §5") cites a chapter, not a clause.

**RVF-26 (minor). Self-defined open items and an inconsistent note.**
- **What is wrong:**
  - TS-2, TS-3, TS-4 and OD-1 to OD-4 are defined only inside the artifact under review. No E9 or `64b5e7d` record
    defines them.
  - The TS-2 note says LOAD.3D's valid-region attribute is stated (§6.2), while `LOAD.3D…valid_region` is `unresolved`
    (G-4).

**RVF-27 (minor). M-7 classification and use.**
- **What is wrong:**
  - The E9 decision record groups M-7 with the mismatches M-1 to M-6. The metadata makes it a `question`.
  - It is declared on VTOPK but carried by no fact. `VTOPK.operands[1].domain` is established ACC although M-7 questions
    it.

**RVF-28 (minor). Numerics referencing is incomplete, and members invite numerics.**
- **What is wrong:**
  - `element_semantics`, `note` and `statement` can carry numerics; VNEG's already does. This contradicts s1c doc §3,
    "never represented".
  - SFU, VROWMAX, VROWSUM, VEXP2.SUM and dequantizing records carry no §9/E1/E6 reference.
  - NPD-1 to NPD-6 appear only in free text.

**RVF-29 (minor). Versioning: the implementation and the policy text diverge.**
- **What is wrong:**
  - The policy calls a new vocabulary value an additive minor change that a reader "may opt in to reading, ignoring
    unknown members". `read_export(allow_newer_minor=True)` tolerates unknown members only, and rejects an unknown enum
    value (`semantics.py:77`, `:99`).
  - `ISA_VERSION` is hard-coded (`semantics.py:26`), duplicating `isa_encoding.json.isa_version`.
  - `specification_revision` is bound to the specification's declared current revision by no check. It is only
    hard-coded in `test_s1c_semantics.py:33`.
  - *Context only:* this is the gap through which the branch-head spec (E13) and the E9 metadata diverge.

**RVF-30 (minor). The export's `encoding` member is effectively unvalidated by `read_export`.**
- **What is wrong:** the schema gives it only 7 required keys, with no `properties` and no `additionalProperties`, and
  `read_export` does not call `validate_encoding_source`. s1c doc §6, "rejects … any schema violation", is literally true
  but vacuous for this member.

**RVF-31 (editorial). Dangling document reference.**
- **What is wrong:** the `check_version` docstring (`semantics.py:278`) cites `docs/isa-s1/metadata-versioning.md`, which
  exists neither at `64b5e7d` nor at branch head.

**RVF-32 (editorial). Ambiguous ledger reference.**
- **What is wrong:** package §3 cites the "`README.md` ledger". The top-level `README.md` has no ledger; the ledger is
  `docs/isa-s1/README.md` §"Execution ledger", which exists only on the branch after `64b5e7d`.

**RVF-33 (editorial). Redundant code.**
- **What is wrong:** `semantics.py:178-179`. The second set comprehension is a subset of the first.

**RVF-34 (minor). Read extents are interpretive.**
- **What is wrong:**
  - `operand-valid` with basis §2.1 is applied to MMA a/b and to most source operands, but §2.1 does not state what an
    instruction reads.
  - §8.4 VALID_MISMATCH presumes MMA may read beyond the producer's valid region.
  - E9 does not define how MMA's K is obtained.
  - VCOUNT idx `operand-valid` is not stated by §5.3.

**RVF-35 (minor). `complete` records contain unspecified cases.**
- **What is wrong:** `complete` is defined only by the absence of unresolved or contradictory facts. It is not defined as
  "fully specified". Examples:
  - LOOP register form with `step = 0` (`⌈R[r]/step⌉`) is unspecified;
  - static `LOOP n` with `n = 0` is not stated (§7 covers count register 0);
  - SETBASE (RVF-7).

  Read together with SC-7's "absence acceptable in a `partial` record", this invites treating absence in a `complete`
  record as permission.

**Counts (35 numbered items):**

| Severity | Count | Items |
|---|---|---|
| blocking | 3 | RVF-2, RVF-3, RVF-4 |
| significant | 8 | RVF-1, RVF-5 to RVF-11 |
| minor | 20 | RVF-12 to RVF-24, RVF-26 to RVF-30, RVF-34, RVF-35 |
| editorial | 4 | RVF-25, RVF-31, RVF-32, RVF-33 |

RVF-3b (minor) is counted inside RVF-3. The GR-1 wording (editorial) is counted inside RVF-21.

---

## 4. Verdicts on the proposed dispositions (plan §2)

| # | Proposed disposition | Verdict | Reason and evidence |
|---|---|---|---|
| SC-1 | Sufficient; add SCP-4 as a consumer rule in the export header at the next revision; `cross_check` already rejects established-without-basis | **AMEND** | The rule is not enforced for case objects: `status` is optional in `$defs.case`, `access_summary` defaults a missing status to `established` (`semantics.py:206`, `:220`), and the basis check skips them (RVF-1). `not-applicable` is also used outside its documented meaning (RVF-15, RVF-16). Amendment: require `status` on every case, or define inheritance explicitly and enforce it; state SCP-1 and SCP-4 in the export together. |
| SC-2 | Sufficient for field-, operand-domain- and device-conditioned cases; not for runtime-state; no expression language | **AMEND** | Agree on no expression language and no runtime-state predicates. But: atoms sit on loop-variant fields with no defined evaluation point (RVF-18); the `region.dtype` pseudo-field is undocumented (RVF-19); the device namespace is undefined (RVF-20); the derivation uses a union, not the documented first-match (RVF-9). The disposition should define the atom domains (static encoded value, descriptor value, device parameter) and the evaluation point. |
| SC-3 | Acceptable as documented facts, if non-executable and never narrowing or widening legality by omission | **AMEND** | Acceptable in principle. However, `VCVT.constraints[1]` is a `described`, `checkable: false` entry that asserts a fault (BAD_SHAPE) no clause gives (RVF-3), and `LOOP.constraints[0]` adds text beyond §5.7 (RVF-22). Amendment: a `described` constraint carries `fault: null` unless the cited clause names the fault, and its statement must not exceed the clause. |
| SC-4 | Keep derived; label it as the ordering access classification by reference | **DISAGREE** (with the label; agree to keep it derived) | It is computed from data `effect` and `domain` and checked against the §1/§2.2 permission tables (RVF-9). Labelling it as an ordering classification by reference would mislabel it: the derivation does not use references (cf. E4). It should be labelled as what it is, a queue-level summary of established domains and data effects compared with the E9 permission tables. Any ordering classification must be a separately derived and separately labelled fact (SCP-2). |
| SC-5 | Accept; each applied erratum bumps `specification_revision`; a vocabulary change bumps the schema minor | **AMEND** | The policy is sound. Gaps: (1) nothing binds `specification_revision` to the specification's declared current revision, only a hard-coded test value (RVF-29); (2) the newer-minor path rejects new enum values although the policy calls them additive (RVF-29); (3) `ISA_VERSION` is duplicated. The erratum names in the disposition (E-K3, E-TW, E-VF, E-RR) are not E9 objects; context only. |
| SC-6 | Accept as the recorded state at `64b5e7d`; facts move to established only through the S1-c route with the applied clause as basis | **AMEND** | The counts match exactly under an unstated rule (SRV-9). But (1) 10 status-less cases and the 30 status facts outside `instructions` are excluded; (2) the review found established facts beyond or against their clause (RVF-2, RVF-3, RVF-4, plus RVF-5 and RVF-6). Accept the counts as a description of `64b5e7d` only with the counting rule stated, and not as evidence of clause correspondence until those facts are corrected or the owner waives them explicitly. |
| SC-7 | SCP-1 governs; absence acceptable in a `partial` record; legal cases a consumer could misread get a `described` fact citing the clause | **AMEND** | Agree that SCP-1 governs. Scoping absence to `partial` records invites the converse for `complete` records, which also contain unspecified cases (RVF-7, RVF-35). Unflagged absences exist in `partial` records too (RVF-8, RVF-6). Amendment: absence never means permission in any record; define `complete` as "no unresolved or contradictory fact among those recorded", not "fully specified"; give every known gap an open item. The E-K3 N = 0 example is not an E9 fact; context only. |
| SC-8 | Vocabulary suffices for E11 rule 2 and VFILL (clear); not for the E-K3 exception; record it as `described`; no N member | **AMEND** | Against E9, no fact needs "clear" (TS-1 is unresolved), so the claim cannot be confirmed from the E9 data. More importantly, the `set` / `clear` / `not-applicable` vocabulary is **not in the schema**: `p_ready` is a free `value` string (RVF-10). "Without a new member" is true only because nothing is checked. Amendment: close the `p_ready` (and `effect`, `extent`) vocabularies in the schema before relying on them. The E11 and E-K3 references are context only. |
| SC-9 | Confirmed: E10 metric, reference, special values and profile fields stay out; VMAX and §9.1 rows referenced by clause only | **AMEND** | No metric or profile member exists (SRV-8). But `element_semantics`, `note` and `statement` are members that invite numerics, and VNEG already uses one for a bit-level rule (RVF-28). Clause references are missing for the SFU, VROWMAX, VROWSUM and dequant records. "VMAX N1/Z1 and §9.1" are not E9 objects; context only. |
| SC-10 | A metadata-expressiveness limitation, preserved; N = 0 not an instruction-field predicate; if represented, a `described` fact; later modelling for S1-D11 | **AMEND** | Agree with not encoding a runtime-derived N as an instruction-field predicate: no atom references a valid-region quantity (SRV-7). The record should also say two things. First, the constraint vocabulary already carries a valid-region-derived extent (`operand-extent`, `quantity: K`), so the limitation is specific to predicates. Second, the existing `row0`/`col0` atoms are runtime-dependent through loop increments (RVF-18). Both belong in the S1-D11 question. N = 0 and E-K3 are not E9 facts; context only. |

---

## 5. Not done, or could not be checked

- **No execution.** `make test`, `make check-gen`, `pytest` and `python -m aix_isa` were not run (SRV-10 is separate).
  - The 142 figure was confirmed only as a static count of collected tests, not as passing.
  - MG-1 to MG-5 are answered from what the tests assert, not from their outcome.
  - Export determinism and the byte-identity of a regenerated export were not reproduced. The committed export was
    checked to embed the two sources exactly (parsed-JSON equality) and to carry their hashes.
- **Baseline provenance.** `produced_at: "2e8b8df"` in the baseline files is self-declared. That the baseline was
  produced by the unchanged codec could not be verified without executing at `2e8b8df`.
- **Clause correspondence is an interpretation.** "BEYOND" judgements are this reviewer's reading of E9 text. RVF-5 in
  particular rests on a strict reading (the plausible "zero is neutral" reading is not stated).
- **Not checked:**
  - the RTL, the simulator or any implementation behaviour (no basis under E9 rules);
  - `aix-arch` documents;
  - any proposal or erratum after E9, except to label context.
- **Generated views.** `generated/aix_isa_pkg.sv` and `aix_isa.h` were verified by hash, and found equal to main
  `6783f6a`. Their content was not re-derived.
- **Helper files.** For read-only analysis, this reviewer created temporary helper files in its own review directory:
  two counting scripts and an extract of `git archive 64b5e7d` used for the workspace comparison. They were deleted after
  use. Nothing was written to the repository or to the pinned workspace.
