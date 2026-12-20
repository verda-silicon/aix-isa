# K-3 normative clarification: `MMA` with no output columns (N = 0)

> **Applied as erratum E11** (`fd9dd86`, application candidate, not merged). "E-K3" below is the pre-application label.
> See `application/application-record.md`.

**Status. Revision 2, final wording (finalized by the ISA owner in the semantic errata closure; see §9). It is not
applied to `spec/aix-isa-v0.1.md` and not merged; main (`6783f6a`) is unchanged. Application is a separate step.** The text implements owner decisions D-K1 to D-K4, taken on the
disposition record `k3-mma-n0-disposition.md` (`c48b762`), and the final decision addendum K-R1, K-R2 and scope
on revision 1 (`499260d`).

- **Independence.** It is reviewable on its own, separately from E10, E11, VFILL and S1-c. Its one coordination
  point with E11 (`P-ready`) is written so that either can be accepted first (§8).
- **Numbering.** The erratum number is assigned at acceptance: it takes the next free number. If it is accepted
  before E10 and E11, it becomes E10, and those drafts are renumbered.
- **Base.** v0.1.0-E9 (main `6783f6a`).
- **Kind.** A **semantic clarification**. It is not editorial: it gives a previously unspecified form its legality
  and its effects, and it adds two narrow exceptions to existing valid-region clauses (§3).
- **Unchanged.** No encoding, field, opcode, fault code, token edge, metadata, schema or numerical default
  changes.

## 0. Changes from revision 1 (`499260d`)

| # | Change | Owner decision |
|---|---|---|
| R2-1 | Item 1 (scope) is bounded to forms that are otherwise legal and semantically established. It no longer names `MMA.MASKED`, the `row0` form or `wide = 1` as covered, and states that it establishes nothing for them or for partial tiles | scope |
| R2-2 | Item 2 separates the **architectural access classification** of `acc` for ordering from physical access and from tile-state change | K-R1 approved |
| R2-3 | Item 4 adds `P-ready`: the data, valid region and `P-ready` of `acc` are unchanged. The ordering classification does not clear `P-ready` | K-R2 approved |
| R2-4 | The two valid-region exceptions are kept, each limited to this instruction. The `row0` one applies only where the `row0` form is otherwise established | scope ("preserve the narrow exceptions") |
| R2-5 | §8 added: clause consistency of K-R2 with E11 revision 2. The smallest exception is added to the E11 draft (`fa-clarification/proposed-E11-s1d9.md` §3, A-K1) | K-R2 |
| R2-6 | §7: K-R1 and K-R2 closed. K-R3 (number) stays | — |

Revision 1 stays as committed at `499260d`.

## 1. Historical status (preserved)

Under v0.1.0-E9, and identically under v0.1.0-E8 (`6931515`), an `MMA` with N = 0 is **unspecified**. It is
neither explicitly legal nor explicitly illegal. The controlling-clause analysis is `k3-mma-n0-disposition.md`
§2–§3, kept unchanged.

- This clarification does **not** say that the existing ISA permitted N = 0.
- E8 and E9 keep their meaning: under them the form had no specified meaning.
- The legality below is **prospective**, from the revision that applies this clarification.

## 2. Proposed text (addition to §5.4)

> **`MMA` with no output columns (erratum E-K3).**
>
> 1. **Scope and N.** This paragraph applies to an `MMA`, `MMA.T` or `MMA.MASKED` instruction, with
>    `accumulate = 0` or `accumulate = 1`, whose valid region of `b` gives N = 0, **only where the same instruction
>    with N ≥ 1 is legal and its semantics are established by the other provisions of this specification.**
>    - N is the number of columns of the valid region of `b`. For `MMA.T`, N is the number of rows of the valid
>      region of `b`, which is read transposed.
>    - For `MMA.T` it applies only when T_K = T_N. For `MMA.T` with T_K ≠ T_N it states nothing.
>    - It does not establish the legality, addressing or result semantics of any form that the other provisions
>      leave unresolved. In particular it establishes nothing for `MMA.MASKED`, for a `row0` other than 0, for
>      `wide = 1`, for an `a` with no valid rows (M = 0), or for partial-tile operands, beyond the case N = 0 of a
>      form that is otherwise established.
> 2. **Legality.** An instruction in scope with N = 0 is legal when it meets every requirement that applies to the
>    same instruction with N ≥ 1. These include:
>    - the operand domains (§5.4, §6.3);
>    - K ≥ 1, and K ≤ 128 under `fixed48` (E6);
>    - agreement of K between `a` and `b` (§6.2, §8.4);
>    - `P-ready` of an A operand in ACC (§6.3);
>    - the token obligations and tile checks, which apply by operand reference (§8.2, §8.4, E4).
>
>    **Access classification.** For §8.2 and §8.4 the instruction accesses its operands as the same instruction
>    with N ≥ 1 does: it reads `a`, `b` and any `mask`; it writes `acc` when `accumulate = 0`, and reads and writes
>    `acc` when `accumulate = 1`. This classification states ordering obligations only. It requires no access to
>    any element and no change of any tile attribute, and item 4 is not affected by it.
> 3. **Zero work.** It computes no element of a product and writes no element of `acc`. No element of `a`, `b`,
>    `mask` or `acc` needs to be read.
> 4. **Accumulator state.** The data, the valid region and, for `acc` in ACC, the `P-ready` attribute of `acc`
>    are unchanged.
>    - Every element keeps its value.
>    - Elements that were valid remain valid, and elements that were invalid remain invalid. No new valid element
>      is produced.
>    - A `P-ready` `acc` remains `P-ready`, and an `acc` that is not `P-ready` remains not `P-ready`. Being written
>      for §8.2 and §8.4 (item 2) does not clear `P-ready`.
>    - Where `wide = 1` is otherwise established, this holds for each of its four slots.
>
>    For this instruction, the last sentence of §2.1 ("Elements outside the valid region are undefined after the
>    instruction") does not apply. Where the `row0` form is otherwise established, its valid-row union ("the tile's
>    valid rows grow to cover the union") does not apply to this instruction.
> 5. **Completion and ordering.** It is a work instruction for §8.6. Issue, completion (§8.6.1), the
>    producer-prefix rule and same-queue effects (§8.6.2), and happens-before (§8.6.3) apply to it unchanged.
>    - Its completion requires no element effect and no attribute effect.
>    - After its completion, nothing attributable to it may:
>      - change architectural state;
>      - affect the result of any instruction;
>      - affect any access, by any instruction, to a tile whose reuse §8.2 and §8.6 permit after it.
>    - In particular, a later `MMA` computes its result from its own operands (§5.4).
>    - Activity internal to an implementation that has none of these effects is not prohibited by this paragraph.

**What the text does not decide:**
- M = 0, K = 0 (still `BAD_SHAPE`, E6), and zero extents of other instructions, `LOAD` included (the earlier E12
  part (b) stays a separate question);
- whether `MMA.MASKED`, `row0 ≠ 0`, `wide = 1` or a given partial-tile form is established;
- partial-tile semantics, and TS-3 for N ≥ 1;
- `MMA.T` with T_K ≠ T_N;
- how N is derived for a `wide` product;
- the `P-ready` transitions of any instruction other than this one (E11);
- a universal rule that operand reads must end at completion. Not introduced, by D-K4.

## 3. Consistency with the existing tile-state clauses

### 3.1 Valid region and data (D-K3)

| Clause (E9 line) | Text | Conflict with "accumulator unchanged"? | Resolution |
|---|---|---|---|
| §2.1, l. 64 | "Elements outside the valid region are undefined after the instruction." | **yes, narrowly.** Applied to an instruction whose written region is empty, it would make every element of `acc` undefined | the smallest N = 0 exception: item 4 disapplies the sentence for this instruction only. Unchanged for every other instruction |
| §5.4, l. 184 (`row0` addendum) | "Writes a `T_M`-row product into rows `[row0, row0+T_M)` … the tile's valid rows grow to cover the union." | **yes, narrowly, where the form applies.** The union would grow the valid rows with no element written | the smallest N = 0 exception, conditional: it applies only where the `row0` form is otherwise established. It neither establishes nor changes the `row0` form for N ≥ 1 (G-4, TS-3) |
| §5.4, l. 181 | "`acc (+)= a × b`" | no. With N = 0 the product has no element, so there is nothing to assign or add | none needed |
| §5.4, l. 183 (`MMA.MASKED`) | "applies `mask` before writeback" | no. There is no writeback. The form itself is not established by this paragraph | none needed |
| §6.5 (wide) | "treats ACC slots `[i, …, i+3]` as one `[T_M, 4·T_N]` tile" | no | item 4 names the four slots, conditionally |
| §8.6.1 | completion: "every scratchpad element and tile attribute it writes is observable …" | no. No element and no attribute is written | none needed |
| TS-3 (metadata open item) | the valid region of an MMA result at row 0 is unresolved | no. Item 4 states the N = 0 case only. TS-3 stays open for N ≥ 1 | none needed |

### 3.2 Scope (owner scope direction)

| Form, with N = 0 | Counterpart with N ≥ 1 established in E9? | E-K3 applies? |
|---|---|---|
| `MMA`, `row0 = 0`, `wide = 0`, `acc` in ACC or STATE, `a` in INP or ACC | yes: §5.4 l. 181, §6.2, §6.3, E1, E6. Its result valid region (TS-3) is open, but item 4 states the N = 0 case directly | **yes** |
| `MMA.T`, T_K = T_N | yes, to the extent of "`b` is read transposed" (§5.4 l. 182). E11 NC-9 would restate the index meaning; E-K3 does not depend on it | **yes** |
| `MMA.T`, T_K ≠ T_N | no | no |
| `MMA.MASKED` | **not established by this paragraph** (owner direction: previously unresolved) | only once its N ≥ 1 form is established elsewhere |
| `row0 ≠ 0` | no (G-4, TS-3) | likewise |
| `wide = 1` | no (N for a wide product undefined) | likewise |
| partial-tile `a` (M < T_M or K < T_K) | not decided here | only where established elsewhere |

No contradiction remains that the two narrow exceptions do not resolve. Nothing is returned for that reason.

## 4. Other architecturally visible accumulator state

E9 defines exactly two tile attributes: the **valid region** (§2.1, §6.2) and **`P-ready`** of an ACC tile (§6.3).
Two further kinds of state also bear on `acc`: the element data, and the conformance-checking state of §8.4.

| State | Disposition | Status |
|---|---|---|
| Element data | unchanged (item 4) | decided (D-K3) |
| Valid region | unchanged (item 4) | decided (D-K3) |
| **`P-ready` of an ACC `acc`** | **unchanged** (item 4). The ordering classification does not clear it | **decided (K-R2)**. E11 draft amended (§8) |
| §8.2 / §8.4 access classification of `acc` (last writer, outstanding readers) | as for N ≥ 1, by operand reference (item 2): written, or read and written when accumulating. An ordering obligation only; no element access and no tile-state change implied | **decided (K-R1)** |
| `P-ready` of a STATE `acc`; tile kind; element type | not applicable: STATE has no `P-ready`; `acc` has no kind attribute; the element type is FP32 by scratchpad (§2.2) | nothing to decide |
| Operands `a`, `b`, `mask` | read-only operands: this instruction writes no attribute of them | nothing to decide |

**Ordering obligation and physical activity, kept apart.** Item 2 makes the instruction a writer of `acc` in the
§8.2 obligations, the §8.4 checks and the happens-before order. That is what a stream and a checking simulator must
respect. It says nothing about what the hardware touches. Item 3 says no element need be read or written, and
item 4 says nothing changes. A checker that models writes from data traffic sees nothing here; under item 2 it must
still record the write by reference (as E4 does for metadata-only `LOAD`).

## 5. Semantic impact

| Change | Class | Effect on implementations | Effect on programs |
|---|---|---|---|
| N = 0 legal; zero work, for established forms | **semantic clarification** (unspecified → specified) | an implementation that faults, writes `acc`, or affects later instructions becomes non-conformant. **The v1 RTL (K-3) is affected** | none loses meaning. Streams using N = 0 in an established form gain a meaning |
| Accumulator data, valid region and `P-ready` unchanged; the §2.1 and `row0`-union exceptions | **semantic**, new | an implementation that clears, invalidates or extends `acc`, or changes its `P-ready`, on N = 0 | a program may rely on `acc`, and on its `P-ready`, across an N = 0 `MMA` |
| Ordering classification by reference (K-R1) | clarification | a checker must model the write by reference | an N = 0 `MMA` must be token-ordered as a writer of `acc` |
| Operand requirements unchanged | clarification | none | none |
| Completion: effect-based, no residual-read rule | clarification | residual internal activity is allowed only without effect. A stricter internal invariant is acceptable | none |
| Encoding, E6, fault codes, metadata, schema | none | — | — |

**Metadata (not done now, and not by this clarification).** N is derived from the runtime valid region of `b`;
it is not an instruction field. An N = 0 case therefore cannot be written as an instruction-field predicate, and
must not be. This is recorded as a metadata-expressiveness limitation, SC-10 in `s1c-review-package.md`. No schema
or metadata change is made here.

## 6. Proposed §16 row

> | E-K3 (number at acceptance) | (date) | semantic clarification (§5.4; exceptions to §2.1 and the §5.4 `row0` union for this form only). No instruction, opcode, field, fault code, edge or encoding change | Under v0.1.0-E9 and earlier, an `MMA` with no output columns (N = 0) was unspecified. From this revision, an `MMA`, or an `MMA.T` with T_K = T_N, with N = 0 is legal where the same instruction with N ≥ 1 is legal and established, when it meets every requirement of that form, `P-ready`, K ≥ 1 (E6) and token obligations included. It accesses its operands for ordering as the N ≥ 1 form does. It is zero work: no element of `acc` is computed or written, and no operand element need be read. The data, the valid region and the `P-ready` attribute of `acc` are unchanged, with or without accumulation. It completes and orders as any work instruction, and after completion it affects no state, no result and no legally reused resource. It establishes nothing for `MMA.MASKED`, `row0 ≠ 0`, `wide = 1` or partial tiles; M = 0, other zero extents and T_K ≠ T_N are not addressed. Raised by the RTL owner as K-3. |

## 7. Open points for the wording review

| # | Point | Status |
|---|---|---|
| K-R1 | §8.2/§8.4 classification of `acc` as written (or read-written) for an N = 0 `MMA` | **approved**; written into item 2, separated from physical access |
| K-R2 | `P-ready` of an ACC `acc` after an N = 0 `MMA` | **approved: unchanged**; item 4; E11 exception (§8) |
| K-R3 | Erratum number | at acceptance |
| K-R4 | Exact wording of revision 2, items 1, 2 and 4, and the E11 amendment A-K1 | **finalized** (§9); A-K1 stays with the E11 review |

## 8. K-R2: clause consistency with E11 revision 2

E9 sets `P-ready` (§6.3) and states no clearing (TS-1), so E9 alone does not conflict with item 4. The conflicts
are in the E11 draft (`fa-clarification/proposed-E11-s1d9.md`, revision 2), which is not applied.

| E11 clause | Conflict with "`P-ready` unchanged"? | Resolution (amendment A-K1 to the E11 draft) |
|---|---|---|
| Rule 2: every other instruction that names an ACC tile as a destination clears `P-ready`, "whether the instruction writes all, some or none of the tile's elements" | **yes.** `acc` is named as a destination | **the smallest exception**: an instruction to which the E-K3 paragraph applies does not change `P-ready`. Every other destination write still clears |
| Rule 6: metadata-only writes clear; example "an `MMA` with N = 0 into an ACC `acc` (E12)" | **yes**, by its example | the example is removed and replaced by a pointer to the rule 2 exception. Rule 6 is otherwise unchanged (`LOAD.IDX` metadata-only still clears) |
| Rule 7: "Every change of the tile's contents or valid region is a destination write, and clears `P-ready`" | no. E-K3 changes neither | none |
| Rule 7: `P-ready` certifies the low 16 bits hold the BF16 rounding of the most recent in-place `VCVT` | no. The bits are unchanged, so the certificate stays true | none |
| "What a conformant program can rely on", third condition: "no destination write of the tile intervenes" | **yes**: it is stated as "exactly when" | changed to "no destination write that clears `P-ready` (rules 2 and 6) intervenes" |
| §4 note: "An `MMA` with N = 0 … (E12 leaves its `acc` valid region at TS-3)" | stale (E12 superseded) | replaced by a pointer to E-K3 |
| §7 impact row, §8 §16 row, metadata note ("`clear` on every ACC destination operand") | yes, by generality | each notes the E-K3 exception; the metadata note records SC-10 |
| Rules 1, 3, 4, 5 | no | none |

**Sequencing, not a contradiction.** The exception is written as "an instruction to which the E-K3 paragraph
applies". If E-K3 is accepted first, item 4 stands alone until E11 arrives with the exception. If E11 is accepted
first, the exception is empty until E-K3 is accepted, and an N = 0 `MMA` is then still unspecified. Neither order
leaves conflicting text.

**Unresolved contradictions: none.**

## 9. Final decision record (semantic errata closure)

| # | Owner direction | Text |
|---|---|---|
| KF-1 | Historical E8/E9 behaviour of an N = 0 `MMA` remains **unspecified** | §1, unchanged |
| KF-2 | Prospectively, established N = 0 `MMA` forms are legal zero-work operations | items 1–3 |
| KF-3 | Accumulator data, valid region and `P-ready` preserved | item 4 |
| KF-4 | Ordinary architectural read/write classification for token ordering, without physical access | item 2 (*Access classification*); restated generally in the tile-write ordering clarification (`closure/tile-write-ordering-clarification.md` §2.2) |
| KF-5 | Operand legality and completion requirements preserved | items 2, 5 |
| KF-6 | No expansion to unresolved masked, wide, `row0`, M = 0 or partial-tile forms | item 1 (M = 0 named explicitly in this finalization; no other wording change) |

**Only wording change at finalization:** "for an `a` with no valid rows (M = 0)" added to item 1's list. Nothing
else in items 1–5, §3 or §8 changed.

**RTL.** The RTL owner's applicability review (`aix-rtl` `36d43e4`) and its form-independent repair condition are
answered in `closure/checker-handoff-b1-c10.md` §4. The repair obligation stays bounded (`k3-rtl-handoff.md` §2).
