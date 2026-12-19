# K-3 normative clarification: `MMA` with no output columns (N = 0)

**Status. This is the proposed normative wording, for exact-wording review. It is not applied to
`spec/aix-isa-v0.1.md` and not merged.** The text implements owner decisions D-K1 to D-K4, which were taken on the
disposition record `k3-mma-n0-disposition.md` (`c48b762`).

- **Independence.** It is reviewable on its own, separately from E10, E11 and VFILL.
- **Numbering.** The erratum number is assigned at acceptance: it takes the next free number. If it is accepted
  before E10 and E11, it becomes E10, and those drafts are renumbered.
- **Base.** v0.1.0-E9 (main `6783f6a`).
- **Kind.** A **semantic clarification**. It is not editorial: it gives a previously unspecified form its legality
  and its effects, and it adds two narrow exceptions to existing tile-state clauses (§3).
- **Unchanged.** No encoding, field, opcode, fault code, token edge, metadata, schema or numerical default
  changes.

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
> 1. **Scope and N.** This paragraph applies to `MMA`, `MMA.MASKED` and the `row0` form of `MMA`. It also applies
>    to `MMA.T` when T_K = T_N. In each case it applies with `accumulate = 0` and with `accumulate = 1`.
>    - N is the number of columns of the valid region of `b`.
>    - For `MMA.T` with T_K = T_N, N is the number of rows of the valid region of `b`, which is read transposed.
>    - For `MMA.T` with T_K ≠ T_N this paragraph states nothing.
> 2. **Legality.** An instruction in scope with N = 0 is legal when it meets every requirement that applies to the
>    same instruction with N ≥ 1. These include:
>    - the operand domains (§5.4, §6.3, §6.5);
>    - K ≥ 1, and K ≤ 128 under `fixed48` (E6);
>    - agreement of K between `a` and `b` (§6.2, §8.4);
>    - `P-ready` of an A operand in ACC (§6.3);
>    - the token obligations and tile checks, which apply by operand reference (§8.2, §8.4, E4). For these, `acc`
>      is accessed as it is when N ≥ 1: written when `accumulate = 0`, read and written when `accumulate = 1`.
> 3. **Zero work.** It computes no element of a product and writes no element of `acc`. No element of `a`, `b`,
>    `mask` or `acc` needs to be read.
> 4. **Accumulator state.** The data and the valid region of `acc` are unchanged. With `wide = 1` this holds for
>    each of its four slots.
>    - Every element keeps its value.
>    - Elements that were valid remain valid, and elements that were invalid remain invalid.
>    - No new valid element is produced.
>
>    For this instruction, the last sentence of §2.1 ("Elements outside the valid region are undefined after the
>    instruction") and the valid-row union of the `row0` form ("the tile's valid rows grow to cover the union") do
>    not apply. This paragraph does not state the instruction's effect on the `P-ready` attribute of an ACC `acc`.
> 5. **Completion and ordering.** It is a work instruction for §8.6. Issue, completion (§8.6.1), the
>    producer-prefix rule and same-queue effects (§8.6.2), and happens-before (§8.6.3) apply to it unchanged.
>    - Its completion requires no element effect.
>    - After its completion, nothing attributable to it may:
>      - change architectural state;
>      - affect the result of any instruction;
>      - affect any access, by any instruction, to a tile whose reuse §8.2 and §8.6 permit after it.
>    - In particular, a later `MMA` computes its result from its own operands (§5.4).
>    - Activity internal to an implementation that has none of these effects is not prohibited by this paragraph.

**What the text does not decide:**
- M = 0, K = 0 (still `BAD_SHAPE`, E6), and zero extents of other instructions;
- partial-tile semantics, and TS-3 for N ≥ 1;
- `MMA.T` with T_K ≠ T_N;
- how N is derived for a `wide` product;
- the `P-ready` transition questions of E11;
- a universal rule that operand reads must end at completion. Not introduced, by D-K4.

## 3. Consistency with the existing tile-state clauses (D-K3 review)

| Clause (E9 line) | Text | Conflict with "accumulator unchanged"? | Resolution |
|---|---|---|---|
| §2.1, l. 64 | "Elements outside the valid region are undefined after the instruction." | **yes, narrowly.** Applied to an instruction whose written region is empty, it would make every element of `acc` undefined | the smallest N = 0 exception: §2 item 4 disapplies the sentence for this instruction only. Unchanged for every other instruction |
| §5.4, l. 184 (`row0` addendum) | "Writes a `T_M`-row product into rows `[row0, row0+T_M)` … the tile's valid rows grow to cover the union." | **yes, narrowly.** The union would grow the valid rows with no element written | the smallest N = 0 exception: §2 item 4 disapplies the union for this instruction only. Unchanged for N ≥ 1 |
| §5.4, l. 181 | "`acc (+)= a × b`" | no. With N = 0 the product has no element, so there is nothing to assign or add | none needed |
| §5.4, l. 183 (`MMA.MASKED`) | "applies `mask` before writeback" | no. There is no writeback | none needed |
| §6.5 (wide) | "treats ACC slots `[i, …, i+3]` as one `[T_M, 4·T_N]` tile" | no | item 4 names the four slots |
| §8.6.1 | completion: "every scratchpad element and tile attribute it writes is observable …" | no. Nothing is written to the elements or the valid region | none needed |
| TS-3 (metadata open item) | the valid region of an MMA result at row 0 is unresolved | no. Item 4 states the N = 0 case only. TS-3 stays open for N ≥ 1 | none needed |

No contradiction remains that the two narrow exceptions do not resolve. Nothing is returned for that reason.

## 4. Other architecturally visible accumulator state

E9 defines exactly two tile attributes: the **valid region** (§2.1, §6.2) and **`P-ready`** of an ACC tile (§6.3).
Two further kinds of state also bear on `acc`: the element data, and the conformance-checking state of §8.4.

| State | Disposition | Status |
|---|---|---|
| Element data | unchanged (§2 item 4) | decided (D-K3) |
| Valid region | unchanged (§2 item 4) | decided (D-K3) |
| **`P-ready` of an ACC `acc`** | **not stated.** The no-op rule is not extended to it, because its transitions are not established (TS-1). The E11 draft, revision 2, rule 6 proposes that an N = 0 `MMA` into ACC *clears* `P-ready`. With the data now unchanged, that is a coordination point | **returned for review with E11** (K-R2). Not decided here |
| §8.2 / §8.4 access classification of `acc` (last writer, outstanding readers) | as for N ≥ 1, by operand reference (§2 item 2). This is the D-K2 principle: zero work creates no exception to an operand requirement. A stream therefore orders an N = 0 `MMA` as a writer of `acc` | stated in the text. **Confirmation requested** (K-R1), because it is a consequence the decisions imply rather than one they name |
| `P-ready` of a STATE `acc`; tile kind; element type | not applicable: STATE has no `P-ready`; `acc` has no kind attribute; the element type is FP32 by scratchpad (§2.2) | nothing to decide |
| Operands `a`, `b`, `mask` | read-only operands: no attribute is written | nothing to decide |

## 5. Semantic impact

| Change | Class | Effect on implementations | Effect on programs |
|---|---|---|---|
| N = 0 legal; zero work | **semantic clarification** (unspecified → specified) | an implementation that faults, writes `acc`, or affects later instructions becomes non-conformant. **The v1 RTL at `aix-rtl` `0641809` (K-3) is affected** | none loses meaning. Streams using N = 0 gain a meaning |
| Accumulator data and valid region unchanged; the §2.1 and `row0`-union exceptions | **semantic**, new | an implementation that clears, invalidates or extends `acc` on N = 0 | a program may rely on `acc` across an N = 0 `MMA` |
| Operand requirements unchanged (`P-ready` and tokens included) | clarification | none | none |
| Completion: effect-based, no residual-read rule | clarification | residual internal activity is allowed only without effect. A stricter internal invariant is acceptable | none |
| Encoding, E6, fault codes, metadata, schema | none | — | — |

**Metadata after acceptance (not done now).** The `MMA` records would gain an established N = 0 case. The draft
predicate vocabulary (`{field, eq|ne|present}` and others) cannot express "N = 0", because N is derived from a
valid region and is not a field. This is a schema point for S1-D11 (SC-10, added to `s1c-review-package.md`).

## 6. Proposed §16 row

> | E-K3 (number at acceptance) | (date) | semantic clarification (§5.4; exceptions to §2.1 and the §5.4 `row0` union for this form only). No instruction, opcode, field, fault code, edge or encoding change | Under v0.1.0-E9 and earlier, an `MMA` with no output columns (N = 0) was unspecified. From this revision, an `MMA`, `MMA.MASKED`, `row0` form, or `MMA.T` with T_K = T_N, with N = 0, is legal when it meets every requirement of the N ≥ 1 form, `P-ready`, K ≥ 1 (E6) and token obligations included. It is zero work: no element of `acc` is computed or written, and no operand element need be read. The data and the valid region of `acc` are unchanged, with or without accumulation. It completes and orders as any work instruction, and after completion it affects no state, no result and no legally reused resource. M = 0, other zero extents, partial tiles and T_K ≠ T_N are not addressed. Raised by the RTL owner as K-3. |

## 7. Open points for the wording review

| # | Point | Proposed |
|---|---|---|
| K-R1 | §8.2/§8.4 classification of `acc` as written (or read-written) for an N = 0 `MMA` | confirm (D-K2 principle) |
| K-R2 | `P-ready` of an ACC `acc` after an N = 0 `MMA`, against E11 rule 6 | decide with E11 |
| K-R3 | Erratum number | at acceptance |
