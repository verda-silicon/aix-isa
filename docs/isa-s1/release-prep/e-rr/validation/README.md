# E14 (E-RR) validation: VR-1 to VR-4, executed once each

| Pin | Value |
|---|---|
| Reviewed candidate `C` | `f05988249198ec8a89c0d09f80c3e7f23361390c` (revision 3 and its delta review, gate yes) |
| VR-1 commit `C+1` | `e963469c575c7e39ccb0ab07e0b77c246cd37bba` (draft export only) |
| H-4 | project-owner conditional authorization based on `aix-arch` r7 `a8524d3b` `docs/165` EHR-7, conditions met by the delta review (`../revision-3.md` §1.1, `../review-record.md`). This is not an Architecture confirmation |
| Spec | blob `1fc3bf85bdb09ba93573551a9a4029c2652ef221`; §10.1 to §10.5 span 4808 bytes, SHA-256 `f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987` |

| # | Run (UTC) | On | Result | Criterion | Log |
|---|---|---|---|---|---|
| VR-1 | 2026-12-20T07:56:43Z | `C` | exit 0. Only the draft export changed. Its delta is exactly the envelope and semantics `specification_revision` E13 → E14 and the `isa_semantics.json` source SHA-256 `87ae68f9…` → `8502cdc5…`. The new export SHA-256 is `c803268101de77500d274a412beb330bae04ab0ef8540aa1bc6baee9c6b2be53` | met | `vr1.log` |
| VR-2 | 2026-12-20T07:56:57Z | `C+1` | exit 0; `166 passed in 3.82s`; no other result class | met | `vr2.log` |
| VR-3 | 2026-12-20T07:57:06Z | `C+1` | `make check-gen` exit 0 | met | `vr3.log` |
| VR-4 | 2026-12-20 | `C+1` | 39 PASS lines and 0 FAIL; `VR-4: PASS`; exit 0. The encoding and the SV/C views are byte-identical to `01f24a3` and `aaa21e95`; the four reviewed inputs are pinned at `C` and at HEAD | met | `vr4.log` |

Each run was made once, in `bash`, with its log written outside the repository during the run and copied here afterwards. Nothing was retried or repaired.
The worktree was clean before each run. Encoding identity: `isa_encoding.json` SHA-256 `1db05dbf…96c3`, encoding version 1,
`ISA_VERSION` 0.1.0, all unchanged.
