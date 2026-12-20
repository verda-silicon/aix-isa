# E15 (W-F1) integration record and downstream applicability

| Item | Value |
|---|---|
| main merge commit | **`d9b7f8666932d7f0e30aefdd03441d412280244c`** (`--no-ff`; parents `153e077`, `b1c565a`; tree identical to `b1c565a`); `[skip ci]`, no CI run triggered |
| Semantic revision | **v0.1.0-E15** (2026-12-20 UTC). v0.1.0-E14 is the specification at `153e077` and keeps its meaning |
| Encoding identity (separate) | encoding version **1** and `ISA_VERSION` **0.1.0**, both unchanged; `isa_encoding.json` blob `aab12627…` (SHA-256 `1db05dbf…`); views byte-identical to `153e077` (WV-4) |
| Spec | blob **`be29da4c12c34067784a207254bd565f851f5a91`**, SHA-256 `a6819d9140ea7f9ea33adbc9b255f12f5f225bd329cb86ef0339b7c067de27cb` |
| Preserved | the E5 row of §16 is byte-identical (SHA-256 of the line `607b7aa5…a01e`); the E14 §10.1 to §10.5 span is unchanged (`f8949df2…4987`) |
| Metadata | `specification_revision` → v0.1.0-E15 only; draft export `21f222c4…b98e` |
| Validation | `validation/`: WV-1 to WV-4, each run once, all met (candidate `290a79d`, WV-1 commit `2c87bc6`) |
| Reviews | revision 1 got gate no (WRV-1 blocking, on provenance) before any execution; revision 2's delta review got gate yes |

## Applicability limits (sent to the downstream owners)

| # | To | Statement |
|---|---|---|
| WA-1 | all | E15 is **informative only**. No `MMA` result, tolerance, instruction or encoding changed. The `fixed48` definition (E5), E1, E6 and §9's whole-kernel tolerance are as at E14 |
| WA-2 | all | E5's accuracy sentence ("relative to E1's binary32 sums … bounded by `2^-23 · 128 · …` in general") is **superseded and false**. Do not cite it as a bound. No `fixed48`-versus-E1 bound is stated |
| WA-3 | RTL owner, Architecture | the analytical statements in the §9 bullet are informative derivations from E5, independently verified (exact arithmetic, about 108,000 cases), and are not ISA requirements. AD-3 / W-5 qualification and Q-5 remain the RTL owner's. W-8 (the sign of an exact-zero `fixed48` result) stays open |
| WA-4 | RTL owner | RTL bit-exactness to `fixed48` is recorded as tcta's and aix-rtl's implementation claim, not an ISA guarantee |
| WA-5 | compiler owner | no re-pin of the encoding. The semantic revision is v0.1.0-E15. PA-1 to PA-3 and PZ-1 are unchanged (E15 discharges nothing); PA-4 is declined; PA-5 is superseded by E10 |
| WA-6 | all | E-S1D9 is **not** applied. Its lane is stopped at a local schema blocker awaiting the owner (`isa-s1/e15-candidate` `fc509b1`). It takes the next free number at its own application (E16 or later) |
