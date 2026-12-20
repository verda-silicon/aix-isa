# E16 consumer applicability: the 19 `P-ready` facts and the `VCVT` in-place case that the metadata cannot state

**Audience.** Every consumer of `generated/draft/aix_isa_metadata.json` or `python/aix_isa/data/isa_semantics.json`:
compiler verifiers, checkers, simulators, test generators and RTL conformance tooling.

**Scope.** Metadata at v0.1.0-E16 (schema 0.2.0, unchanged). This record states no ISA semantics. The normative text
is the specification, §6.3 *P-ready transitions* (erratum E16).

## 1. What changed in the metadata

| Class | Facts | Machine-readable value | May be relied on |
|---|---|---|---|
| Destination writes (§6.3 rule 2; rule 6 for `LOAD.IDX`) | 16 operand facts: `LOAD.IDX dst`, `VSUB src`, `VMUL src`, `VADD src`, `VMAX src`, `VNEG src`, `VSCALE_ACC acc`, `VGATE acc`, `VCOPY dst`, `VMASK acc`, `VEXP2 t`, `VEXP2.SUM t`, `VRCP t`, `VLOG2 t`, `VSIGMOID t`, `VSEL dst`. Also the `VCVT dst` case `dst` in ACC (not in place) | `established`, `clear`, `applies_when` ACC, basis §6.3, E16 | **yes**, as stated: at the instruction's completion, for an ACC operand; a faulting instruction sets and clears nothing (GR-12) |
| In-place conversion (rule 1): **XP-5** (revision 2) | `VCVT dst` case `inplace = true` | `unresolved` [XP-5, OQ-2], no value (until revision 1 it was `established` `set`, S1-c) | **no, from the data.** Rule 1 sets `P-ready` only for a legal ACC in-place conversion with `dst = src` (`VCVT t, t, bf16.inplace`); this is carried as the established described constraint `inplace-p-ready`. The `inplace` field alone is **not** evidence of the effect: schema 0.2.0 has no tile-identity atom, and the form with `dst ≠ src` is open (OQ-2) and unsupported (owner, 2026-12-20; ERV16-1) |
| Reads (rule 3): **XP-3** | 16 operand facts: `STORE.2D src`, `STORE.IDX src`, `MMA a`, `MMA.T a`, `MMA.MASKED a`, `MMA.MASKED mask`, `VROWMAX src`, `VROWSUM src`, `VGATE vec`, `VCOPY src`, `VTOPK src`, `VSEL a`, `VSEL b`, `VSEL mask`, `SEND src`, `VCVT src` (its `inplace` case cites OQ-2 and XP-3) | `unresolved`, no value | **no** |
| Accumulators (rule 2 with A-K1): **XP-4** | 3 operand facts: `MMA acc`, `MMA.T acc`, `MMA.MASKED acc` | `unresolved`, no value | **no** |

The 16 + 3 = **19** facts, and the `VCVT dst` case `inplace = true` (XP-5), are limits of schema 0.2.0. They are not an open question of the specification, except that the XP-5 case also covers the `dst ≠ src` form, which is open (OQ-2); for `dst = src` it is a representation limit only.
- Schema 0.2.0 has no `p_ready` value for "unchanged".
- It has no atom that states whether a source is the same tile as a destination of the same instruction.
- It has no atom for N, which is runtime-derived (SC-10).

## 2. How the export marks the difference

- **Each of the 19 facts** carries a `note` that begins "Representation limit (XP-3)" or "Representation limit
  (XP-4)" and ends "This fact asserts nothing: not set, clear, unchanged or not-applicable, and no permission."
- **Open items XP-3, XP-4 and XP-5** are titled "Not expressible: …" and carry the representation-limit note.
- **Consumer rule (4)** in `semantics.description` says that an open item titled "Not expressible" (XP-n) is a limit of
  the schema, not an open question of the specification, and that a fact citing it fails closed.
- **The established text** is carried by these, all `established`:
  - general rules GR-11 (rule 3, with the aliasing case), GR-12 (rules 4 and 5, with ES-1) and GR-13 (rule 7, with
    ES-2, and the reliance paragraph);
  - the described constraint `acc-p-ready` on `MMA`, `MMA.T` and `MMA.MASKED`, alongside E11's unchanged
    `n-zero-zero-work`;
  - the described constraint `inplace-p-ready` on `VCVT` (rule 1, `dst = src` only), with GR-4 narrowed to that form.

**Schema limit on the marking.** The schema's `open_item.kind` enumeration has no value for a representation limit.
XP-3, XP-4 and XP-5 therefore have `kind: "unresolved"`, as XP-1 and XP-2 do. A consumer that reads only `kind` or `status`
will treat them as unresolved. That is the fail-closed outcome. It is never a wrong positive value.

## 3. Analyses that cannot rely on the 19 fields

An analysis below must not take its conclusion from these fields. If it needs the conclusion, it needs an
**additional verified interpretation**:
- the consumer implements the established prose (GR-11, `acc-p-ready`) itself, with its own verified reasoning about
  tile identity and N;
- the consumer's owner reviews that implementation;
- the ISA does not certify it.

| # | Analysis | Fields it would need | What is missing from the data |
|---|---|---|---|
| CA-1 | **`P-ready` dataflow across reads**: proving that a tile is still `P-ready` after an instruction that reads it, such as `STORE.2D`, `VROWMAX`, `VROWSUM`, `VCOPY src`, `VTOPK`, `SEND`, `VSEL` or an `MMA` A read | the 16 XP-3 facts | "unchanged", and that the source is not also a destination of the same instruction |
| CA-2 | **A-operand legality** (`ACC_NOT_CONVERTED`, GR-5) decided from metadata alone, in a checker, verifier or simulator in checking mode, whenever a read or an `MMA` lies between the `VCVT` and the A read | XP-3, XP-4 | as CA-1, and CA-4 |
| CA-3 | **Any transformation justified by `P-ready` state**: removing, keeping, merging or reordering an in-place `VCVT`, or reusing a converted tile as an A operand across intervening instructions | XP-3, XP-4 | the data grant no permission (consumer rule (2), and each note) |
| CA-4 | **Accumulator state after `MMA`, `MMA.T` and `MMA.MASKED`**: whether `acc` is cleared (N ≥ 1) or unchanged (N = 0, E11) | the 3 XP-4 facts | N is runtime-derived; for `MMA.MASKED` the exception applies only where E11 applies |
| CA-5 | **Alias-sensitive reasoning**: an instruction that names one tile both as a source and as a destination (for example `VCOPY dst = src`, `VSEL dst = a`, `MMA a = acc`, `VGATE` with `vec = acc`). GR-11: the tile is not named only as a source, so rule 1 or rule 2 governs it. This makes no such form legal | XP-3 together with the destination facts | tile identity |
| CA-6 | **`VCVT` with `inplace = true`**: concluding that `t` is `P-ready` after an in-place conversion | `VCVT dst` case `inplace = true` (XP-5) and `VCVT src` case (OQ-2, XP-3) | **Fail closed.** A consumer may conclude `P-ready = set` only where it has itself established, by verified reasoning, that the instruction is a legal ACC in-place conversion with `dst` and `src` the **same** tile (then `inplace-p-ready`, rule 1, applies). Where identity is unknown, or the tiles differ, it must conclude nothing: the `dst ≠ src` form is open (OQ-2), and nothing is stated or concluded for it. The `inplace` field alone is never sufficient, and neither is GR-4 read without its `dst = src` condition |
| CA-7 | **Generated tests or conformance oracles** that assert "`P-ready` unchanged" for a read, or an `MMA` `acc` attribute, from the export | XP-3, XP-4 | as CA-1 and CA-4 |

**May be relied on:**
- the 17 `clear` destination facts, as established facts;
- GR-11 to GR-13, `acc-p-ready` and `inplace-p-ready`, as established prose with their clause basis (for `inplace-p-ready`, only under CA-6's identity condition).

## 4. Not changed by E16

- Schema 0.2.0.
- The encoding (version 1, `ISA_VERSION` 0.1.0).
- `n-zero-zero-work` (E11), byte-identical.
- Every partial-tile, zero-extent, addressing (G-4), `wide` and `row0` item.
