# E13 integration to main: record

**Status. Integrated by owner authorization.** The authorization was conditional on three things: VB-4-R passes,
all evidence applies to the exact candidate, and no divergence is unreviewed. All three hold:
- VB-4-R passed, 36 / 36 (`validation/vb4r.log`).
- VB-1 to VB-3 ran on the candidate `154e9e3`, and VB-4-R checked the candidate's blobs.
- No path outside `docs/` changed between the candidate and the merged head. The script checked this at run time,
  and it was checked again after the merge.

## 1. Release identities

| Item | Value |
|---|---|
| **Main integration commit** | `01f24a3182ca15b6817c132b728851bd13aec800` (merge of `isa-s1/implementation` at `fcf324f` into main `6783f6a`; `[skip ci]`, no workflow run triggered) |
| Validated candidate | `154e9e37cb2150a087c09d99f285505fc68c88ca`. Main's tree equals it outside `docs/` |
| **Semantic (specification) revision** | **v0.1.0-E13**. E10 `6371210`, E11 `fd9dd86`, E12 `ec0aca6` and E13 `d82792a` are as applied on the branch. Revision v0.1.0-E9 stays the text at `6783f6a` and keeps its meaning |
| Metadata | `isa_semantics.json` `specification_revision` v0.1.0-E13, SHA-256 `87ae68f9…a9ae5`; draft export `ee8ca1b9…4721`; **draft schema 0.2.0** (not frozen; not a compiler basis) |
| **Encoding version** (kept separate from the semantic revision) | **1, unchanged.** `ISA_VERSION` 0.1.0, unchanged. `isa_encoding.json` `1db05dbf…96c3` (introduced to main by this merge with S1-b; byte-identical to the accepted baselines). `aix_isa_pkg.sv` `31bbb21b…f7b0` and `aix_isa.h` `d11e6bb7…28fc` are byte-identical to the previous main |

## 2. What the merge brings to main besides E10 to E13

- S1-b, the declarative encoding source, with its binary-compatibility evidence.
- The S1-c metadata in its corrected and migrated form, with the docs records of ISA-S1.

S1-D8 is "amend the specification's provenance sentence at merge". It is **not done**: the specification text is the
validated one, and an amendment would be a functional edit outside this authorization. **S1-D8 stays open.**

## 3. Not done

- E-S1D9 and E-RR are not applied to main. E-RR is prepared as a separate candidate (`../../release-prep/E-RR-candidate.md`).
- No S1-d, no S1-e, no codec expansion, no encoding revision change, no remote CI.
- No compiler metadata adoption.
