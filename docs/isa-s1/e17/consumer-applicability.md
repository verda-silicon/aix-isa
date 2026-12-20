# E17 consumer applicability record (zero-offset `LOAD.2D` / `STORE.2D` addressing)

**Status:** part of the E17 candidate (`E17-candidate.md`). It applies only if E17 is accepted and applied. It is
informative: the specification (§6.7) governs. It establishes no implementation's conformance.

| # | Rule for a consumer (compiler, verifier, simulator, RTL harness, tool reading the metadata) |
|---|---|
| CA17-1 | **Membership first.** Items 2 and 3 of §6.7 apply only to an instance shown to be in the subset, using the values it executes with: `row0 = col0 = 0` (loop-variant values included); a dense qualifier in an allowed scratchpad (`f8.t` for `LOAD.2D` only; a 2-D VEC tile for VEC); `region.stride[1] = e`; 1 ≤ `rows_valid` ≤ `region.shape[0]` and 1 ≤ `cols_valid` ≤ `region.shape[1]`; extents within the tile shape; for `STORE.2D`, `wide = 0` and `rows_valid = 1` or `stride[0] ≥ cols_valid · e`. If any condition is unknown, the instance is **not** shown to be in the subset |
| CA17-2 | **In the subset:** element (i, j) is at `base + i·stride[0] + j·e`. The accessed bytes for §8.6.4 ordering are exactly the union of the element bytes; there are no scale or padding bytes. A verifier may use this set as the exact footprint |
| CA17-3 | **Outside the subset** (any nonzero `row0`/`col0`, `stride[1] ≠ e`, a block-scaled qualifier, an extent beyond `region.shape`, a zero extent, `wide = 1`, overlapping store rows, a VEC row tile, `LOAD.3D`): E17 states nothing. Do not infer an address, a footprint, a fault or a permission, and do not claim ISA conformance without a separate authorization. §8.6.4's footprint-bound paragraph allows any **known** superset. Neither `region.shape` nor E17 supplies one for these forms |
| CA17-4 | **Metadata.** The `row0 = 0 ∧ col0 = 0` (∧ `wide = false`) cases of `dram.bytes` and of the tile operand's `extent` are unresolved with open [XP-6, G-4]. They assert nothing, and are no permission to keep, drop or reorder an instruction or to assume a footprint. The rule is in the described constraint `zero-offset-addressing`. The consumer applies it after its own membership check (CA17-1). XP-6 marks a schema 0.2.0 representation limit, not an open question of the specification |
| CA17-5 | **No other effect.** E17 states no conversion, rounding, valid region or other tile-state effect. The `LOAD.2D` `dst` `valid_region` fact stays unresolved (G-4) |
| CA17-6 | **Grants.** PZ-1 stays in force, bounded to its stream, until E17 is accepted, applied and re-checked against its complete domain. A consumer that cites PZ-1 keeps citing it until then |
| CA17-7 | **Alignment.** E17 neither imposes nor removes an alignment requirement on `base` or `stride[0]` |
