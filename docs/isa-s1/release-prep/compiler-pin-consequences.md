# How a validated E13 merge would change the compiler's semantic pins and provisional authorizations

**Status. Statement of consequences, for the compiler and release owners; nothing is merged, authorized or
re-pinned here.** A merge to main is not part of this release. Compiler metadata adoption stays unauthorized.
Prefix `CPC-`, checked against every branch of the eight repositories.

## 1. The pins today (read only)

`aix-compiler` `m2b/p1-a1r` at `f09f1dba` (A1R acceptance; `tests/` identical to the submitted `95599d6d`):

| Pin file | aix-isa content pinned |
|---|---|
| `tests/semantic_pins.json` `isa` | grant `145a809f` (`closure/p1-provisional-authorization.md`, blob `2db92546`); pinned record `a5ba351c` (`application/pinned-authorization-record.md`, blob `7e2b076c`); granted PA-1, PA-2 (with (c)), PA-3, PA-5, PZ-1 (bounded M2-B-0 stream only); declined PA-4; not authorized: non-zero `row0`/`col0` (G-4), the general addressing meaning of `row0`/`col0` and the `LOAD.3D` third dimension (AT-8, §8.6.4), PZ-1 outside the stream; status "provisional; not ISA text" |
| `tests/pins.json` `aix-isa` (executable) | `main` `6931515b` (v0.1.0-E8): `__init__.py`, `asm.py`, `encoding.py`, `model.py` |

## 2. While the E13 candidate is validated but not merged (the state this release can reach)

| # | Consequence |
|---|---|
| CPC-1 | **No pin changes.** Every lapse rule is keyed to a merge to main, or to rejection. A validated, unmerged candidate on `isa-s1/implementation` lapses nothing, and `semantic_pins.json` stays correct as written |
| CPC-2 | **No metadata basis for the compiler.** The migrated draft export describes v0.1.0-E13 under draft schema 0.2.0. The compiler does not adopt it (`docs/159` XST-11), and no PA or PZ becomes a metadata fact (plan R2-15) |

## 3. If the validated E13 state were merged to main (hypothetical; not authorized)

Main would then be v0.1.0-E13 (E10 to E13 applied, the corrected S1-c metadata migrated, and the S1-b declarative
encoding source), with no E-S1D9 and no E-RR.

| # | Item | Effect |
|---|---|---|
| CPC-3 | **PA-5** (`VMAX`, `VROWMAX` maximum semantics) | **Lapses.** Its condition, "E10 is accepted and merged to main" (pinned record §3), is met. The E10 §5.3 `VMAX` and `VROWMAX` rows govern, with content identical for the stream (record §3 note). The compiler moves its basis from PA-5 to E10 §5.3 at the merged commit; the `maximumf` correspondence (OEC-6) is unchanged |
| CPC-4 | **PA-1, PA-2 (incl. (c)), PA-3** | **Unchanged, still provisional.** They lapse only at E-S1D9 merge or rejection, and an E13 merge contains no E-S1D9 |
| CPC-5 | **PZ-1** | **Unchanged, still provisional, still bounded to the stream.** No erratum E10 to E13 states the addressing meaning of `row0`/`col0` (G-4 open), so nothing in the merge replaces it |
| CPC-6 | **PA-4** | still declined: E10 as merged still defers the fused semantics (E10-R1 deferred) |
| CPC-7 | **Not-authorized list** | unchanged (G-4, AT-8, PZ-1 outside the stream) |
| CPC-8 | **Resulting provisional set** | {PA-1, PA-2 (incl. (c)), PA-3, PZ-1}. Lapsed: PA-5 (superseded by applied E10). Declined: PA-4 |
| CPC-9 | **`semantic_pins.json` re-pin (DR-5)** | the compiler owner re-pins `isa` to the merge commit, records PA-5 as lapsed with E10 §5.3 as its replacement, and keeps `145a809f` and `a5ba351c` as the record of the remaining grants. Pinned record §6 asks for the re-pin after E10 **and** E-S1D9 merge; an E13-only merge is the partial case and needs only the PA-5 change |
| CPC-10 | **`pins.json` (executable)** | a merge of `isa-s1/implementation` brings the S1-b changes to two of the four pinned files (`encoding.py`, `model.py`; `git diff --stat 6931515 f438031`: 41 insertions, 108 deletions). S1-b's evidence is binary compatibility with the original tables, not file identity, so the content hashes differ. Re-pinning the executable dependency, and any re-run that follows, is the compiler owner's decision. The encoding itself (`isa_encoding.json`) and the generated SV/C views are byte-identical to main |
| CPC-11 | **E11, E12, E13 as merged text** | no PA depends on them. E12 makes the bounded `VFILL` domain normative; whether the compiler's S5 class-Z treatment (P-3, `docs/159` XST-15) may rely on it is the compiler and architecture owners' decision, and the class-E-only position stays consistent. E13 obligation 5 (cross-queue write-write ordering) becomes a normative obligation on emitted streams; checking it is the compiler's |
| CPC-12 | **Metadata** | the merged draft export still does not authorize compiler metadata adoption; that needs its own decision |
