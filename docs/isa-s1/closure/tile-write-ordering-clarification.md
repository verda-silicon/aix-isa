# Clarification proposal: ordering of conflicting cross-queue tile writes (B-1), and the write classification of tile accesses

> **Applied as E13** (`d82792a`, application candidate, not merged), with the obligation 5 wording changed so that a
> later ordered write specifies only what it writes. See `../application/application-record.md` §3 and `../application/checker-acceptance-b1-c10q1.md`.

**Status. A separate clarification direction approved by the ISA owner; this is the proposed wording, for
wording and application review. Not applied.** Independent of E10, E11, K-3, VFILL and the reset proposal.

- **Raised by.** The RTL owner as B-1 (`aix-rtl` `36d43e4`, `docs/assessment/rtl-e8-conformance-assessment.md`
  l. 475: "Is an unordered cross-queue WAW on a tile non-conformant by itself, or only when a later read observes
  it? §8.2 has no standalone WAW clause"), and as the C-10 request to confirm empty-extent `LOAD` writes
  (`docs/rtl-e8/closure-continuation-results.md` §7.3).
- **Base.** v0.1.0-E9 (main `6783f6a`), §8.2, §8.4, §8.6.
- **Kind.** A **semantic clarification** of §8.2 (a new standalone obligation statement). Not editorial.
- **Unchanged.** No instruction, opcode, field, token edge, encoding or fault code. **No new fault code and no
  hardware detection obligation.**

## 1. Historical status under E8 and E9 (preserved)

| Clause | Text | What it settles for a standalone cross-queue WAW |
|---|---|---|
| §8.2, introduction | "every conflicting access must be ordered" | "conflicting" is defined for DRAM (§8.6.4 item 4: overlap and at least one store), **not for tiles** |
| §8.2 obligation 1 | "A queue may read a tile only when the tile's most recent write, if made by another queue, happens-before the read." | a read after two unordered writes has no defined "most recent write". It says nothing when no read follows |
| §8.2 obligation 2 | "A queue may overwrite a tile only when every read of the previous contents by another queue … happens-before the overwrite." | write-after-read only |
| §8.4 | tracks a last writer and outstanding readers; `UNTOKENED_READ`, `UNTOKENED_WRITE` ("a write while readers are outstanding") | no write-after-write check |
| §8.6.4 item 4 | DRAM conflicts are read-after-write and write-after-read pairs | cross-queue DRAM WAW cannot occur (every store is in the STORE queue) |

**Finding: under E8 and E9, whether an unordered cross-queue write-after-write on a tile, not observed by a later
read, is non-conformant is ambiguous.** The introduction's "every conflicting access" can be read to include it;
the numbered obligations do not state it. Neither reading is adopted for the historical revisions.

- **No retrospective relabelling.** Evidence classified under E8/E9 as "conditional on B-1" (for example the RTL
  monitor's `conditional_B1` marking and the x040 class `N?`) keeps that classification. It is neither converted to
  "non-conformant" nor to "conformant" by this clarification.
- The compiler's practice of treating WAW as ordered (B-1 note) was compiler policy under E8/E9, not ISA.

## 2. Proposed text

### 2.1 Addition to §8.2 (new obligation 5)

> 5. **Ordered before a conflicting tile write** (erratum E-TW). Two accesses to the same tile by different queues
>    *conflict* when at least one of them is a write of the tile. Obligations 1 and 2 order a write against reads.
>    In addition, for every two writes of the same tile by different queues, the write intended to be first must
>    happen-before the other (§8.6.3), whether or not any later instruction reads the tile. Writes of one tile by
>    one queue are ordered by program order (§8.6.2) and need no token.
>
>    A stream with an unordered cross-queue write-write conflict on a tile is not conformant. After such a
>    conflict, the contents, valid region and `P-ready` attribute of the tile are unspecified until a later write
>    that every earlier write happens-before. It is a programming error, not a hardware fault, and hardware is not
>    required to detect it (§8.4).

### 2.2 Addition to §8.2 (write classification for obligations 1, 2 and 5)

> **Tile writes and reads for ordering** (erratum E-TW). For obligations 1, 2 and 5 and for §8.4, an instruction
> **writes** a tile when §5 gives it that tile as a destination operand (a `dst`, an `acc`, or an in-place operand),
> and **reads** a tile when §5 gives it as a source operand, by reference (E4). In particular:
> - a `LOAD.*` whose execution sets the valid region of its `dst`, including to an empty region, writes `dst`, even
>   if it writes no element and accesses no DRAM byte;
> - an `MMA` with no output columns writes `acc` (and reads it when accumulating), as the K-3 clarification states;
> - an in-place operand is read and written.
>
> This classification states ordering obligations only. It does not make any instruction form legal, it does not
> state any data or tile-attribute effect, and it does not require any physical access. In particular it does not
> decide whether a `LOAD.*` with an empty extent, or any other zero-extent form, is legal; it applies to such an
> instruction wherever another clause makes it legal and its execution updates tile metadata.

### 2.3 Addition to §8.4 (simulator and verifier)

> Erratum E-TW adds: in conformance-checking mode, a checking simulator or static verifier may report an unordered
> cross-queue write-write conflict on a tile. Any such report is a diagnostic. It is not a fault code of §10, it is
> not in the status word, and hardware is not required to detect the condition. A kernel with such a conflict is not
> conformant whether or not a particular checker detects it. The tile checks of this section remain sufficient, not
> necessary (they test for a `POP` on the direct edge).

The diagnostic identifier, if any, is assigned at application, as for `UNORDERED_DRAM_ACCESS`. This record does not
name one.

## 3. Consistency

| Clause | Consistent? | Note |
|---|---|---|
| §8.2 cumulative reading (E8) | yes | one token may discharge obligation 5 together with 1, 2 and 4 |
| §8.2 obligation 3 (per-edge FIFO order) | yes | unchanged |
| §8.6.2 same-queue program order | yes | same-queue writes need no token |
| E4 (checks on references) | yes | 2.2 restates it for writes |
| K-3 clarification (item 2, K-R1) | yes | an N = 0 `MMA` is a writer of `acc`; obligation 5 applies to it, without any data or attribute effect (K-3 item 4) |
| E11 (proposed) rule 6, metadata-only writes clear `P-ready` | yes | classification and attribute effect are stated separately; 2.2 states no attribute effect |
| VFILL final wording | yes | a `VFILL` writes `dst`; its token obligations are those of any VEC write |
| §8.6.4 DRAM | yes | DRAM conflicts are unchanged (obligation 4) |
| §10 fault codes | yes | no code added |

## 4. Semantic impact

| Change | Class | Who could become non-conformant | Programs affected |
|---|---|---|---|
| Unordered cross-queue tile WAW non-conformant (obligation 5) | **semantic clarification** of an ambiguity | a **stream** with such a conflict and no read after it: it had an ambiguous status and becomes non-conformant prospectively. No implementation obligation | compilers that already order WAW (the compiler's stated practice) are unaffected |
| Write classification by reference, metadata-only `LOAD` and N = 0 `MMA` included | clarification (E4, K-3) | a checker that ignores metadata-only writes (C-10). A §8.4 verdict already required them by E4 | none |
| No legality from classification | clarification | none | none |
| Diagnostic, not fault code | clarification | none | none |

## 5. Proposed §16 row

> | E-TW (number at application) | (date) | semantic clarification (§8.2 new obligation 5 and write classification; §8.4). No instruction, opcode, field, edge, fault code or encoding change | Under v0.1.0-E9 and earlier, whether an unordered write-after-write on a tile by two queues, with no later read, was non-conformant was ambiguous (§8.2 defined conflicts for DRAM only). From this revision, two writes of one tile by different queues must be ordered by happens-before whether or not the tile is read; an unordered conflict leaves the tile's contents and attributes unspecified and makes the stream non-conformant. For ordering, an instruction writes every tile §5 gives it as a destination and reads every source, by reference: a `LOAD.*` that sets its `dst`'s valid region (even to empty) writes it, and an `MMA` with N = 0 writes `acc`. The classification makes no form legal and states no data or attribute effect. Detection is a checker diagnostic, not a fault, and hardware need not detect it. Raised by the RTL owner as B-1 and C-10. |
