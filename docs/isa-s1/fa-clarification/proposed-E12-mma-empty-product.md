# K-3 legality disposition and proposed erratum E12: `MMA` with N = 0

> **Superseded where they differ by the standalone priority record `../k3-mma-n0-disposition.md`.** That record
> classifies the form as *unspecified*, uses no simulator or encoding evidence as a basis, and leaves the `acc`
> valid region as architecture decision D-K3. It also requests decisions D-K1 to D-K4. This file is kept as the
> earlier text.
>
> **Later history.** Owner decisions D-K1 to D-K4 were taken on that record. The proposed wording is now
> `../k3-mma-n0-clarification.md`, which keeps `acc` data and valid region unchanged (D-K3). This draft, and §4 of
> the record, are kept unchanged as history.

**Status.** This is the ISA owner's legality disposition for the RTL owner's K-3 report, together with the smallest
normative clarification it needs. The clarification is **not applied**. `spec/aix-isa-v0.1.md`, the metadata, the
schema, the generated views and the encoders are unchanged.

- **Numbering.** "E12" is provisional, after E10 and E11. It does not depend on either of them.
- **Kind.** E12 is a *clarification that makes a non-prohibited form explicit*. It states the zero-work semantics
  of an `MMA` whose product has no output column. **It prohibits nothing.** It changes no encoding, no field, no
  fault code and no other dimension rule.
- **Source of the report.** `aix-rtl` at `0641809`, read with `git show` and not modified:
  - `docs/rtl-e8/corrective-results.md` §5 and §9;
  - `docs/rtl-e8/corrective-plan.md` §3.2 and §5.5;
  - `docs/rtl-e8/results-item1.md` (the K-3 row).
- **Evidence only.** Nothing was executed here. The RTL results are the RTL owner's, and they are cited as
  reported.

## 1. The report

These are the RTL owner's statements, not ISA findings.

- **The form.** An `MMA` whose `b` operand has a valid region with zero columns (N = 0, `n_blocks = 0`).
- **The defect.** The unit signals `done` while its A-fill engine keeps reading INP for up to 16·`n_cg` cycles.
- **K3-1.** An N = 0 `MMA` is followed at once by a legal 2-block `MMA` with a different A operand. Rows 0–4 of the
  second result equal the previous operand's product. The same happens on `base-tc0`, so the defect predates K-2.
- **K3-2.** With the same A operand the error is masked.
- **K3-3.** The slot is reused after the stray fill. The data is exact, but the stray reads overlap a later
  `LOAD`'s writes to the released INP slot.
- **K3-3 TC1.** The token checker raised a false `UNTOKENED_READ` at the N = 0 `MMA`. Its `b` tile had been written
  only by a metadata-only `LOAD`, which the checker cannot see (C-10).

The RTL owner classifies the form as "not prohibited, so legal by absence" and asks the ISA owner to confirm.

## 2. Controlling clauses

The pinned ISA is E8 `6931515`, the RTL owner's citation. The git diff from E8 to E9 (`6783f6a`) touches none of the
clauses below: its hunks are §1, the §2.2 table, the §5.1–§5.3 rows and §16. Line numbers are those of E9.

| Clause | Text (abridged) | Bearing on N = 0 |
|---|---|---|
| §5.4 `MMA` / `MMA.T` / `MMA.MASKED` | `acc (+)= a × b`; "`b` is read transposed" | defines the product. No extent field exists (§12 encoding rows: `acc`, `a`, `b`, `row0`, flags) |
| §2.1 | "Partial tiles are expressed by `rows_valid`/`cols_valid` fields on the instruction … Elements outside the valid region are undefined" | partial tiles exist. **No lower bound** on any extent is stated |
| §6.2 | "`rows_valid`/`cols_valid` bound the DRAM access … A consumer `MMA` must use the same valid bounds … the simulator checks that an `MMA` never reads a column/row the producing load did not mark valid" | the MMA shape follows the operands' valid regions. This is implied, not stated as a formula |
| §8.4 `VALID_MISMATCH` | "an `MMA` consuming columns/rows beyond the producing load's valid region" | not triggered by N = 0, which consumes nothing |
| E6 | "`MMA` with `K = 0` is `BAD_SHAPE`; `K > 128` is `BAD_SHAPE` under `fixed48`" | **the only MMA extent prohibitions.** N and M are not named |
| E4 | "an instruction that names an untokened tile faults even if its valid region is empty and no data is read" | the text already contemplates operands with an empty valid region, and subjects them to the ordinary rules |
| §8.6.1 | completion: "all of its architectural effects have taken place — every scratchpad element and tile attribute it writes is observable …" | applies to every work instruction. There is no exception for empty extents |
| §8.6.2 guarantees 1–3; §8.6.3 | issue order, the producer-prefix rule, same-queue effects, happens-before | the same |
| §10 | `BAD_SHAPE` is a decode fault | the code exists. E6 gives its MMA triggers |

## 3. Disposition

**Answer: the pinned ISA leaves the form unspecified in part. It neither explicitly permits N = 0 nor prohibits it.**

| Question | Finding | Basis |
|---|---|---|
| Explicitly permitted? | **No.** No clause names N = 0, or any zero output extent, as legal | §2.1, §5.4, §6.2 |
| Explicitly prohibited? | **No.** E6 is the only MMA extent prohibition, and it names K only. `VALID_MISMATCH` concerns consuming beyond a valid region, which N = 0 does not do | E6, §8.4 |
| Data effect determined? | **Yes, by the general clauses.** `a × b` with zero output columns has no element. The instruction computes and writes no element of `acc`, and its result depends on no element of `a`, `b` or `mask` | §5.4, §2.1 |
| Completion and ordering determined? | **Yes.** §8.6 applies to every work instruction without an extent condition. Every token, checking and ordering rule applies as to any `MMA` | §8.6.1–§8.6.3, E4, §8.2 |
| Tile-attribute effect determined? | **No.** The valid region of `acc` after any `row0 = 0` `MMA` is TS-3. The `P-ready` effect is TS-1 (or E11 §3 revision 2, if accepted) | TS-3, TS-1 |
| Supporting reading, not a basis | E6 names K = 0 alone, which suggests the authors did not mean N = 0 to be `BAD_SHAPE`. The reference simulator executes N = 0 without a fault (`tcta` `701d777` `machine.py` `_op_MMA`: `BAD_SHAPE` only for K = 0 or K > 128 under `fixed48`; it writes `acc` with valid region `(M, 0)`). Both are evidence. Neither is the basis | — |

**Is the K3-1 corruption an ISA violation?**
- **Yes, if the N = 0 `MMA` is a conformant instruction.** The following `MMA` names its own tokened, valid
  operands. §5.4 requires its result to be `a × b` of *those* operands, and rows 0–4 are not. This violates §5.4 for
  the second instruction, whatever the first instruction did.
- The defect is not excused by the first instruction being unusual. That would follow only if N = 0 were
  prohibited, and it is not (row 2 above).

**K3-3 (stray reads after completion, no data effect).**
- §8.6.1 defines completion by effects: the elements and tile attributes written, the DRAM reads sampled, the
  registers written. It does not list scratchpad reads.
- A scratchpad read after completion that affects no architectural result is therefore not, by itself, an ISA
  violation. The overlapping `LOAD` must still write its values (§5.1), and as reported it does.
- The stricter safe-reuse reading H-R6 ("a `LOAD` into a slot still being read … cannot begin writing") is an RTL
  requirement. It is the RTL owner's to keep, and the ISA neither requires nor forbids it.
- If such reads ever feed a later result, §5.4 is violated, as in K3-1.

**Not proposed: prohibiting N = 0.**
- A `BAD_SHAPE` rule for N = 0 would be a semantic change. Streams that run without a fault on the reference
  simulator, and that are conformant under §8.4's definition, would start to fault.
- It would be justified here only by the RTL defect, and the instruction forbids that reason. If the architecture
  or RTL owner wants to prohibit N = 0 on other grounds, that is a separate erratum with its own impact assessment.

## 4. Proposed E12 text

Part (a) is the clarification K-3 needs. Part (b) states, for the metadata-only `LOAD` that produces such a `b`,
what the existing clauses already imply. The ISA owner may accept (a) without (b).

**(a) Addition to §5.4.**

> *Empty product (E12).*
> - For `MMA`, `MMA.T` and `MMA.MASKED`, N is the number of output columns: the columns of the valid region of
>   `b` for `MMA` and `MMA.MASKED`, and its rows for `MMA.T` (E11 §5 when T_K = T_N).
> - An instruction with N = 0 that meets every other rule of §5.4, §6.2, §6.3 and E6 (in particular K ≥ 1) is
>   legal.
> - It computes and writes no element of `acc`. Its result depends on no element of `a`, `b`, `mask` or `acc`.
> - It is not an exception to any other rule. Its operand references are checked at issue as for any `MMA` (E4,
>   §8.4, `ACC_NOT_CONVERTED` included). Its issue, completion and ordering are as §8.6 states for every work
>   instruction.
> - Every later instruction computes its result as §5 defines it, whether or not an instruction with N = 0
>   preceded it.
> - Its effect on the valid region and on the `P-ready` attribute of `acc` is that of an `MMA` with the same
>   `acc`, `accumulate` and `row0`: TS-3 and TS-1, or E11 if accepted.

**(b) Addition to §6.2 (clarification of existing consequences).**

> *Empty loads (E12).* A `LOAD.2D` or `LOAD.3D` with `rows_valid = 0` or `cols_valid = 0`:
> - accesses no DRAM byte (§8.6.4) and writes no element;
> - writes the valid region of `dst` (§6.2), and is a write of `dst` for §8.2 and §8.4: the tile checks apply
>   to it by reference (E4).

**Deliberately not decided (open, as before):**
- M = 0 (an `a` with no valid rows) and zero extents of other instructions;
- the valid region of `acc` after an empty product (TS-3);
- `accumulate = 1` validity checks on `acc`;
- whether completion should also imply the end of scratchpad reads. That would be a change to §8.6.1, and it is
  not needed for K-3.

## 5. Metadata-only loads: checker coverage and `P-ready`

| Aspect | Finding | Basis |
|---|---|---|
| Is a metadata-only `LOAD` a write? | **Yes.** It writes a tile attribute, the valid region, which §8.6.1 counts among an instruction's effects. §8.2 obligations 1 and 2 ("the tile's most recent write") and the §8.4 checks apply to it. E4 makes the checks reference-based, so an empty extent does not exempt it | §6.2, §8.6.1, §8.2, §8.4, E4 |
| Checker coverage | A checker that infers writes from data traffic misses these writes, in two ways. It can **falsely reject**: K3-3 TC1, an `UNTOKENED_READ` on a correctly tokened read. It can **falsely accept**: a metadata-only overwrite of a tile with outstanding readers. The `results-item1.md` SP-10 shape is this case, and §8.4 requires `UNTOKENED_WRITE` there. A checker meets §8.4 only if it records the last writer and outstanding readers from operand references at issue, whatever the extent. **This is existing ISA text, not a new requirement.** Whether the RTL debug checker should model it (C-10) is the RTL owner's decision. Until it does, its verdicts on streams with empty extents are not §8.4 verdicts | E4, §8.4 |
| Reference simulator | It records the write: `_note_write` with valid `(rows_valid, 0)` [T, `tcta` `701d777`]. Evidence only | — |
| Metadata (S1-c draft) | `LOAD.2D` `dst`: valid region "replace from fields", established (§2.1, §6.2). An empty extent is not distinguished, which is consistent with (b). The MMA records hold `k-nonzero` (E6) and no N constraint, which is consistent with §3. The export cannot distinguish "no constraint stated" from "explicitly permitted". That is a schema-review point (S1-D11; `../s1c-review-package.md`) | `isa_semantics.json` (unchanged) |
| `P-ready` | `LOAD.2D`/`LOAD.3D` cannot target ACC (E9 AT-2), and WGT has no `P-ready`, so the K-3 `LOAD` has no `P-ready` effect. The ACC writers that can be metadata-only are `LOAD.IDX` into ACC (`nrows = 0` or `cols_valid = 0`) and an `MMA` with N = 0 into an ACC `acc`. Under E11 §3 revision 2 rule 2, each **clears** `P-ready`, because the rule is by destination reference, not by element written. Without E11 the effect stays TS-1 | E9, E11 rev. 2 |

## 6. Normative impact

| Change | Class | Who could become non-conformant |
|---|---|---|
| N = 0 stated legal, with zero-work semantics | **makes a non-prohibited form explicit**. Not a prohibition | an implementation whose execution of an N = 0 `MMA` changes the result of a later instruction. Under the legal-by-absence reading this was already non-conformant (§5.4). E12 removes the argument. **The v1 RTL at `0641809` is affected (K-3, open)** |
| "Not an exception to any other rule" | clarification | none |
| (b) empty loads | clarification of consequences of §6.2, §8.6.4 and E4 | a checker that ignores metadata-only writes. A §8.4 verdict already required them |
| Programs | — | no conformant program changes meaning. Programs that use N = 0 gain an explicit basis |
| Encoding, fields, fault codes, E6, other dimension rules | none | — |

**Proposed §16 row:**

> | E12 | (date) | clarification (§5.4, §6.2). No instruction, opcode, field, fault code, edge or encoding change | An `MMA`, `MMA.T` or `MMA.MASKED` whose product has no output column (N = 0) and that meets every other rule (K ≥ 1, E6) is legal. It writes no element of `acc`, and every other rule applies to it unchanged, §8.6 completion included. It does not change the result of any later instruction. Its valid-region and `P-ready` effects on `acc` are those of the same `MMA` form. A `LOAD.2D`/`LOAD.3D` with a zero extent accesses no DRAM byte, writes no element, and writes the valid region of `dst`. It is a write for §8.2 and §8.4 (E4). Nothing is prohibited. M = 0 and TS-3 remain open. Raised by the RTL owner as K-3. |

## 7. Handoffs (see `owner-requests.md` revision 2)

- **RTL owner.** The ISA does not prohibit N = 0. K3-1 is a §5.4 violation by the following `MMA`, so K-3 remains
  an open correctness blocker under the ISA. The fix is the RTL owner's, and the ISA imposes nothing on how it is
  done. H-R6 is an RTL requirement, not an ISA one. C-10: §8.4 verdicts require metadata-only writes to be
  modelled.
- **Compiler owner.** Information only. N = 0 is not prohibited. Until K-3 is fixed, the v1 RTL corrupts an `MMA`
  that closely follows an N = 0 `MMA` with a different A operand. That is a target defect, not an ISA restriction.
  M2-B-0 uses full tiles and contains no N = 0 `MMA`.
- **Simulator owner.** No change requested. The reference simulator's handling is consistent with (a) and (b).
