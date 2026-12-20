# E17 candidate validation ledger

This ledger is separate from every earlier ledger.

**Owner acceptance (2026-12-20):** EV-1E17 to EV-4E17 are accepted within their demonstrated scope. EV-4E17 is accepted
despite the sequencing deviation below, because both checks passed independently on the same pinned candidate and
neither consumes the other's output. That acceptance covers this deviation only, and is not a general relaxation of
fail-fast sequencing. The logs and timings below are unchanged. Applied: `../integration-record.md`.

| Pin | Value |
|---|---|
| Base | main `38c25e54dd966a5b16fd3072c020a301db2d2483` |
| Reviewed candidate `C` | `bafc7262a96da90c03c262896a90b50f8efebf67` (revision 2; non-author delta review gate yes; `../E17-candidate.md` §8) |
| EV-1E17 commit `C+1` | `487d383df089a5ad16e1955316c2f9e8e96d47b1` (draft export only) |

| # | Run (UTC) | On | Result | Criterion |
|---|---|---|---|---|
| EV-1E17 | 2026-12-20T16:49:10Z | `C` | exit 0. Only the draft export changed, from `b54553b7…698f` to `eff41f487318a4e036f1422adbd69b8f6bfcb7add97a99ee69786f72c0040b50`, **exactly the predicted value** | met |
| EV-2E17 | 2026-12-20T16:49:21Z | `C+1` | exit 0; `173 passed`; no other result class | met |
| EV-3E17 | 2026-12-20T16:49:32Z | `C+1` | plain `make check-gen`, exit 0 | met |
| EV-4E17 | 2026-12-20T16:49:32Z | `C+1` | 48 PASS, 0 FAIL, `EV-4E17: PASS`, exit 0 | met |

How the runs were made:
- Each check ran in its own `bash` invocation, in dependency order, with its exit status captured and its log
  written outside the repository. The logs were copied here afterwards.
- The commands were exactly as preregistered, and nothing was retried.

**Procedural deviation (disclosed; nothing re-run).**
- **Sequencing rule:** the preregistration required each check to start only after the previous log had been read and
  found met. That was not kept in two places.
- **The `C+1` commit and EV-2E17:** they were issued in one response.
  - EV-2E17 did run after the commit, on `C+1` `487d383` (commit 16:49:20Z, run 16:49:21Z). This is the required
    input, and the EV-1E17 log had been read before either was issued.
  - The commit's own output was not read before EV-2E17 started.
- **EV-3E17 and EV-4E17:** they were issued in one response and ran concurrently. Both logs start at 16:49:32Z.
  - EV-4E17 therefore started before EV-3E17's result had been read.
  - Neither check reads the other's output. Both ran on `C+1`, and both met their criteria. So the outcome is the one
    the preregistered order would have produced, but the stop-on-failure gate between them was not exercised.
  - Whether EV-4E17 counts is left to the owner.
- **Cause:** an author error in issuing the tool calls. No log was altered.

Revision 1 (`441b425`) was never executed: its review gate was no, and it consumed no budget.

**Identity.** The following are byte-identical to `38c25e5` and `46b8cee`:
- `isa_encoding.json` `aab12627…` (encoding version 1, `ISA_VERSION` 0.1.0);
- schema 0.2.0 `830dc46b…`;
- the SV and C views.

No simulator or RTL run took place, and there was no remote CI.
