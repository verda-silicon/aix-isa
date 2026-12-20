# E15 (W-F1) validation ledger: WV-1 to WV-4, executed once each

This ledger is separate from the E14 ledger and from the E-S1D9 lane.

| Pin | Value |
|---|---|
| Reviewed candidate `C` | `290a79d69dfa6a5d79578106e186d1441402c4f1` (revision 2 with its delta review, gate yes) |
| WV-1 commit `C+1` | `2c87bc6cc15c2da5a379081a3fbd7193ec991d92` (draft export only) |
| Spec | blob `be29da4c12c34067784a207254bd565f851f5a91`. E5 row SHA-256 `607b7aa5…a01e` and E14 span `f8949df2…4987` both unchanged |

| # | Run (UTC) | On | Result | Criterion |
|---|---|---|---|---|
| WV-1 | 2026-12-20T08:26:47Z | `C` | exit 0. Only the draft export changed, with exactly three lines: the envelope and semantics `specification_revision` E14 → E15, and the `isa_semantics.json` source SHA-256 `8502cdc5…` → `312d60a2…`. The new export SHA-256 is `21f222c425cb316da47042296faba38f2dc1d1a17a7d1837f2f7934e638cb98e` | met |
| WV-2 | 2026-12-20T08:26:55Z | `C+1` | exit 0; `167 passed`; no other result class | met |
| WV-3 | 2026-12-20T08:27:03Z | `C+1` | `make check-gen` exit 0 | met |
| WV-4 | 2026-12-20T08:27:03Z | `C+1` | 39 PASS and 0 FAIL; `WV-4: PASS`; exit 0 | met |

How the runs were made:
- Each ran once, in `bash`, on a clean tree.
- The logs were written outside the repository and copied here afterwards.
- Nothing was retried.

Encoding identity is unchanged: `isa_encoding.json` `1db05dbf…`, encoding version 1, `ISA_VERSION` 0.1.0.
