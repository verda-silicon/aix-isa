# VFILL final wording (AT-7): the bounded domain

> **Applied as E12** (`ec0aca6`, application candidate, not merged). See `../application/application-record.md`.

**Status. Final wording for application review. Not applied; main (`6783f6a`) unchanged.** The ISA owner accepted
the bounded domain in this release. This record supersedes `../vfill-clarification-proposal.md` §7 (revision 3)
where they differ; §1–§7 of that file are kept as the record.

- **Number.** Assigned at application.
- **Base.** v0.1.0-E9: `VFILL` is encoded-undocumented (E9 AT-7: "An encodable `VFILL` is not thereby a conformant
  executable instruction").
- **Independent of** E10, E11, K-3, the tile-write ordering clarification, the reset proposal and S1-c, and of the
  compiler's peeled-source lowering (§6).
- **Unchanged.** The encoding (opcode 27; fields `dst`, `rows_valid`, `cols_valid`, `imm`), the goldens, every
  fault code. No hardware fault is newly mandated.

## 0. Owner decisions taken into this text

| # | Decision | Earlier option |
|---|---|---|
| VF-1 | Domain: one ACC slot or a 2-D VEC tile, with 1 ≤ `rows_valid` ≤ tile rows and 1 ≤ `cols_valid` ≤ tile columns, and a bit-exact binary32 immediate | V-2 (tier 2) accepted |
| VF-2 | The existing golden forms G-1 to G-3 are named explicitly as in the domain | V-1 |
| VF-3 | Row-tile destinations, INT32 results and zero extents stay **outside** the approved domain | V-3, V-4, V-5: not in the domain; undecided |
| VF-4 | `dst` in INP, WGT or STATE, and an extent beyond the tile, are **illegal** under this clarification | V-7 = illegal |
| VF-5 | **H-a:** no newly mandated hardware fault for executing an out-of-domain or illegal form. A verifier diagnostic stays distinct from a hardware fault | V-6 = H-a (H-b kept in the record) |
| VF-6 | `P-ready`: a `VFILL` into ACC clears it, coordinated with E11 rule 2 and the K-3 exception (§3) | — |

## 1. Final text (new §5.3 row and paragraph)

> **`VFILL dst, imm, rows_valid, cols_valid`** (erratum E-VF)
>
> **Domain.** `dst` is one ACC slot, or a 2-D VEC tile. 1 ≤ `rows_valid` ≤ the number of rows of `dst`'s tile
> shape, and 1 ≤ `cols_valid` ≤ its number of columns (§2.2). `imm` is any 32-bit pattern, read as an IEEE
> binary32 value (E1).
>
> **Semantics.** Within the domain:
> - The instruction writes the 32-bit pattern of `imm`, unchanged, into every element of rows `[0, rows_valid)` and
>   columns `[0, cols_valid)` of `dst`. No conversion and no rounding take place. In particular the sign of zero and
>   every NaN payload are kept bit for bit.
> - The written elements are FP32 elements.
> - After completion, the valid region of `dst` is `(rows_valid, cols_valid)`. Elements outside it are undefined
>   (§2.1).
> - A `VFILL` into an ACC tile clears that tile's `P-ready` attribute at its completion.
> - It accesses no DRAM byte. It writes `dst` for §8.2 and §8.4, and its token obligations are those of any VEC
>   write (E4).
> - It writes one slot. `VFILL` has no `wide` and no `row0` operand (§12); a wide tile needs one `VFILL` per slot.
>
> **Forms in the domain exercised by the reference kernels** (informative): a 2-D VEC tile with
> `rows_valid = 64`, `cols_valid = 1`, `imm = 0xF149F2CA` (the binary32 value −1.0000000150474662 × 10³⁰); the same
> with `imm = 0x00000000` (+0); and one ACC slot with `rows_valid = 64`, `cols_valid = 128` (full) and
> `imm = 0x00000000`.
>
> **Illegal forms.** A `VFILL` whose `dst` is in INP, WGT or STATE, or whose `rows_valid` or `cols_valid` exceeds
> the tile shape, is illegal.
>
> **Outside the domain.** A `VFILL` into a VEC row tile, one whose result is meant as INT32 elements, or one with
> `rows_valid = 0` or `cols_valid = 0`, is not specified in v0.1. It is neither legal nor illegal.
>
> **Handling.** Neither an illegal nor an out-of-domain `VFILL` is a conformant instruction. Its execution is not
> specified: v0.1 states nothing about its effects, about the state of any tile or DRAM afterwards, about whether
> later instructions execute, or about the status word. No fault code is assigned to it, and hardware is not
> required to detect it. A verifier, or the reference simulator in conformance-checking mode, may report it as a
> diagnostic, which is not a fault code of §10 and not in the status word (as `UNORDERED_DRAM_ACCESS`, §8.4).

## 2. Golden coverage (required, retained)

The three FlashAttention goldens of `aix-compiler` `973888d` contain `VFILL` three times each, with identical
operands (`../vfill-clarification-proposal.md` §6.1); the other nine goldens contain none.

| # | `dst` | `imm` | Extent | In the domain? |
|---|---|---|---|---|
| G-1 | VEC slot 0 (2-D, declared by the kernel) | `0xF149F2CA` | 64 × 1 | **yes** |
| G-2 | VEC slot 1 (2-D) | `0x00000000` | 64 × 1 | **yes** |
| G-3 | ACC slot 1 | `0x00000000` | 64 × 128 (full) | **yes** |

| Golden | SHA-256 (unchanged) |
|---|---|
| `fa_nkv1.aix` | `092a9e54868c71620c66300d18b15255e1111e6cb4ea4cfefc8a1c4873022468` |
| `fa_nkv4.aix` | `92ead7ab3b9bd7b23ab9a8ecad0016e25875710b9dabd3af59f6a387a61bb9d0` |
| `fa_nkv8.aix` | `15062852b370c9362773b16fe82912bdd9bb5881216f8f65531e5dd4546c340e` |

The VEC slot kind (2-D or row) is fixed by the device descriptor and is not visible in the stream. G-1 and G-2 are
in the domain when the descriptor makes those slots 2-D, as the kernel declares. This closes the specification-
coverage obligation P1B-6a for these goldens, on application.

## 3. `P-ready` coordination

| Text | Relation |
|---|---|
| E9 | `P-ready` clearing unstated (TS-1). This clarification states the `VFILL` case itself, so it does not depend on E11 |
| E11 (proposed) rule 2 | lists "`VFILL` into ACC, if AT-7 is accepted" among clearing writes. **Consistent**: if both are applied, they say the same |
| E11 amendment A-K1 (K-3 exception) | applies only to an `MMA` with N = 0. **Not applicable** to `VFILL` |
| E11 rule 6 (metadata-only writes) | not reached: zero-extent `VFILL` is outside the domain |
| Reset proposal | after reset `P-ready` is clear; unrelated to `VFILL` |

## 4. Diagnostics against faults (H-a)

| Item | Status |
|---|---|
| Hardware fault for an illegal or out-of-domain `VFILL` | **none mandated** (H-a). No §10 code gains a trigger |
| `BAD_SHAPE` (H-b) | **not adopted.** Kept in the record as the alternative, which would add a hardware detection obligation (RF-10 feasibility input remains open) |
| Verifier / simulator diagnostic | permitted; statically decidable for `dst` scratchpad, row versus 2-D kind (from the descriptor), extents against the tile shape and zero extents. "Meant as INT32" is decidable only where the consumer is known |
| `UNTOKENED_*` (simulator only) | apply to every `VFILL` by reference, independent of the domain |

## 5. Semantic impact

| Change | Class | Who could become non-conformant | Programs affected |
|---|---|---|---|
| Bounded domain specified (ACC and VEC 2-D, nonzero in-tile extents, bit-exact binary32) | **newly established** (encoded-undocumented → specified) | an implementation that converts, rounds or canonicalizes `imm`, or sets another valid region | the FA goldens gain a specified meaning |
| `P-ready` cleared by `VFILL` into ACC | **newly established** | an implementation that keeps `P-ready` across a `VFILL` | none |
| INP / WGT / STATE destinations and beyond-tile extents illegal | **newly established** prohibition | streams using them (they had no specified meaning) | none of the goldens |
| Row tiles, INT32, zero extents outside the domain | unchanged (unspecified) | — | — |
| No new hardware fault (H-a) | — | none | — |

**Current RTL behaviour is not legalized by this text.** RF-10 stays a feasibility request.

## 6. Independence from compiler lowering

The M2-B P1 stream is peeled and emits no `VFILL` (`p1-provisional-authorization.md` §1). Acceptance of this
clarification does not depend on, and does not change, that lowering. It matters to the `VFILL`-form reference
comparison only (architecture SZR-3 (a), PLG-C).

## 7. Proposed §16 row

> | E-VF (number at application) | (date) | newly established semantics for an encoded-undocumented instruction (§5.3); prohibition of two destination/extent classes. No opcode, field, edge, fault code or encoding change | `VFILL dst, imm, rows_valid, cols_valid` is specified for one ACC slot or a 2-D VEC tile with 1 ≤ `rows_valid`, `cols_valid` ≤ the tile shape: it writes the binary32 pattern of `imm` bit for bit into rows `[0, rows_valid)` × columns `[0, cols_valid)`, sets the valid region to that extent, clears `P-ready` of an ACC `dst`, and accesses no DRAM. The reference kernels' three forms are in this domain. `dst` in INP, WGT or STATE, or an extent beyond the tile, is illegal. Row-tile, INT32 and zero-extent forms remain unspecified. An illegal or unspecified `VFILL` is not conformant; its execution is not specified, no fault is mandated, and a checker diagnostic is not a fault code. |
