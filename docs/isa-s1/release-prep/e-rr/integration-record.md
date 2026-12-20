# E14 integration record, G-1b ruling and RTL handoff

## 1. Applied revision

| Item | Value |
|---|---|
| main merge commit | **`153e077c3fd6d09b8ca04a445e635d618ac13de7`** (`--no-ff`; parents `01f24a3`, `c8478c2`; tree identical to `c8478c2`); pushed with `[skip ci]`, no CI run triggered |
| Semantic revision | **v0.1.0-E14** (erratum E14, formerly E-RR; date 2026-12-20 UTC). v0.1.0-E13 is the specification at `01f24a3` and keeps its meaning |
| Encoding identity (separate from the semantic revision) | encoding version **1** and `ISA_VERSION` **0.1.0**, both unchanged. `isa_encoding.json` blob `aab12627119ce745aa66f7ab26a3ad73fcae8af9` (SHA-256 `1db05dbf…96c3`); `aix_isa_pkg.sv` `18662498…`; `aix_isa.h` `a72301c1…` (byte-identical to `01f24a3`, VR-4) |
| Spec | `spec/aix-isa-v0.1.md` blob **`1fc3bf85bdb09ba93573551a9a4029c2652ef221`**, SHA-256 `bccfc180758e70341f7dfb870f0e036afed97564cd112a7c710538d87d3db8c9` |
| H-4 span (§10.1 to §10.5) | 4808 bytes, SHA-256 **`f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987`**: the `aix-arch` r7 (`a8524d3b`, `docs/165` EHR-7) text, with EHW-1 to EHW-6 applied exactly |
| H-4 authority | the **project owner's conditional authorization based on r7**. Its conditions (a) to (c) were met by the non-author delta review (gate yes; `review-record.md`). **No Architecture commit confirming H-4 exists. This record does not claim one.** EHR-7's "later round" procedure was superseded by the owner |
| Metadata | `isa_semantics.json` changes only `specification_revision` → v0.1.0-E14 (H-5); blob `b5cf1136…`, SHA-256 `8502cdc5…`. Draft export SHA-256 `c8032681…2be53`. No metadata semantic claim was added |
| Validation | `validation/`: VR-1 to VR-4, each run once, all met (candidate `f059882`, VR-1 commit `e963469`) |
| Candidate chain | `9c1462f` (rev 1) → `a568909` (rev 2) → `96345d0` (rev 2a) → `ba9f7dd` → `42ea399` (H-4 not met at r6) → `2fd94b8` (rev 3) → `f059882` (`C`) → `e963469` (`C+1`) → `c8478c2` (`C+2`) → main `153e077` |

## 2. G-1b ruling (ISA owner; final)

> **G-1b is disposed by E14 §10.2 item 2, item 4 and §10.4 at v0.1.0-E14.**
>
> From a hardware fault until reset, the **architectural** stopped/fault state persists:
> - the status word stays readable and unchanged (item 1);
> - the front end **starts no fetch**;
> - no instruction is **dispatched**;
> - no control instruction is **executed**;
> - no work instruction **issues**;
> - no `PUSH` **publishes** or **retires**;
> - no `POP` **consumes** or **retires**;
> - no `FINISH` **succeeds**.
>
> **Nothing but reset ends this state:**
> - not the passage of time;
> - not any change of an internal counter (its expiry, clearing, reload or wrap);
> - not the completion of pre-fault work;
> - not the return of a pre-fault fetch;
> - not `start`;
> - not a status read.
>
> A `start` before reset has no effect (item 4).
>
> **Permitted draining is separate:**
> - an instruction issued before the fault may complete or be abandoned;
> - a fetch started before the fault may return its word or be abandoned;
> - a returned word is not dispatched or executed;
> - none of these ends the stop.
>
> After reset (§10.4), no effect of pre-boundary work is observable in core-local architectural state, and no word
> returned by a fetch started before the boundary is observable either.
>
> **How an implementation holds the stop is not specified.** No internal RTL signal (`halt`, a timeout counter, H-C)
> is normative. A persistent halt is an RTL design obligation (FL-1), not an ISA criterion.
>
> The core-local recovery boundary is unchanged. RSH-S1 to RSH-S4 stay system obligations outside the ISA (§10.5)
> and are not discharged.

## 3. RTL handoff (to the RTL owner; `aix-rtl` is not modified)

| # | Item |
|---|---|
| RH-1 | **Pin:** `aix-isa` main `153e077`, spec blob `1fc3bf85…`, §10.1 to §10.5 span SHA-256 `f8949df2…4987`, revision v0.1.0-E14 |
| RH-2 | **G-1b:** answered by §2 above. FL1-R preconditions PC-1 and PC-2 (`aix-rtl` `49e35c74` `fl1-static-review.md` §1) are, on the ISA side, the application of E14 and the G-1b disposition. Both now exist at RH-1. Whether the FL1-R gate opens is the RTL owner's decision |
| RH-3 | **New in revision 3** (`docs/165` EHR-4, EHR-8): a fetch response that returns after the fault must not be dispatched or executed (item 2), and must not be observable after reset (§10.4). The RTL's static Fc review (FX-N) does not discuss this case. It is the RTL owner's question (H-7) |
| RH-4 | **Not established:** no RTL conformance or non-conformance is claimed. SR-4 to SR-6 remain the RTL owner's predicted non-conformances. Conformance of the reset and fault implementation (FL-1, RVM-4, RVM-6) is a separate RTL qualification |
| RH-5 | Encoding and generated views are unchanged; the RTL needs no re-generation for E14 |

## 4. Not changed

- **Grants:** PA-1 to PA-3 and PZ-1 keep their own gates. PA-5 was already superseded by E10. No lapse rule names
  E-RR (H-8).
- **Still separate:** E-S1D9, CRV-9 (S1-b follow-up), S1-d and S1-e.
- **New errata** start at E15. ERV-R3-2 (the wording of the §16 row) is left for a later editorial erratum, if
  wanted.
