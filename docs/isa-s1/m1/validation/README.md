# M1 validation ledger (metadata-only unit; not an erratum)

This ledger is separate from the E14, E15 and E16 ledgers.

| Pin | Value |
|---|---|
| Base | main `46b8ceefdca73dd6294efae8153d6ae19cf47aff` (v0.1.0-E16) |
| Reviewed candidate `C` | `e5717df7118ee3e71a7dc0cd76882b8560fd3dff` (non-author review recorded, gate yes; `../M1-candidate.md` §5) |
| EV-1M commit `C+1` | `24b5d567f725b47ce43b2afd802514150ae26188` (draft export only) |

| # | Run (UTC) | On | Result | Criterion |
|---|---|---|---|---|
| EV-1M | 2026-12-20T16:04:12Z | `C` | exit 0. Only the draft export changed, from `d4cb82d4…8b8f` to `b54553b761a424115e06d3b9c8ecdfc41e4c871bcd8a6e859c1505adc6a7698f`, **exactly the predicted value** | met |
| EV-2M | 2026-12-20T16:04:23Z | `C+1` | exit 0; `171 passed`; no other result class | met |
| EV-3M | 2026-12-20T16:04:30Z | `C+1` | `make check-gen` exit 0 | met (see the deviation note) |
| EV-4M | 2026-12-20T16:04:43Z | `C+1` | 48 PASS, 0 FAIL, `EV-4M: PASS`, exit 0 | met |

How the runs were made:
- Each check ran in its own `bash` invocation, with its exit status captured and its log written outside the
  repository. The logs were copied here afterwards.
- Each next check was launched only after the previous log had been read and its criterion found met.
- Nothing was retried.

**Invocation deviation (EV-3M, disclosed).**
- **What ran:** `make check-gen PYTHON="env PYTHONPATH=python python3"`, not plain `make check-gen`.
- **Why it changes nothing:** the Makefile sets `PYTHON ?= python3` and `export PYTHONPATH := python`, so the
  interpreter, the environment and the recipe are the same. The log shows the executed recipe.
- **Not re-run:** the result is counted as met on that basis.

**Identity.** The following are byte-identical to `46b8cee` and `d9b7f86`:
- `isa_encoding.json` blob `aab12627…` (encoding version 1, `ISA_VERSION` 0.1.0);
- schema 0.2.0 (`830dc46b…`);
- the SV and C views.

The specification blob is `8511158d…`, revision v0.1.0-E16, unchanged.

**Known minors, not fixed:** MRV-3a (TS-3 sentence wording) and MRV-5 (test pins the limit-sentence prefix only).
