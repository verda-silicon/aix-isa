# S1-c: authorization of the read-only non-author review (SRV-1 to SRV-9)

> **Later:** SRV-1 to SRV-9 completed and SRV-10 run once (authorized in the next round): `../s1c-review/README.md`. The review does not pass; S1-c is not accepted.

**Status. Authorized by the ISA owner in this round.** The review itself has not taken place; **no S1-c acceptance**
until its written review record is submitted. S1-d and S1-e are not started.

| Item | Authorization |
|---|---|
| Steps | **SRV-1 to SRV-9** of `../closure/s1c-dispositions-and-review-plan.md` §3, read only |
| Not authorized | SRV-10 (reproduction by execution). The validation run of this round (`application-record.md` §4) was of the errata application candidate, not an S1-c review step, and does not substitute for SRV-10 |
| Reviewer | someone who wrote none of S1-b, S1-c, the closure records or this application. The author answers in writing and does not edit artifacts during the review |
| Basis | **E9 only**: the specification at main `6783f6a` (v0.1.0-E9). **Not** the applied errata E10 to E13 and not any proposal |
| Artifacts | the E9-pinned originals, by the SHA-256 of `../s1c-review-package.md` §2. Re-verified unchanged at `d82792a`: `isa_encoding.json` `1db05dbf…96c3`, `generated/draft/aix_isa_metadata.json` `e1866…190a`, `aix_isa_pkg.sv` `31bbb21…f7b0`, `aix_isa.h` `d11e6bb…28fc` |
| Output | a written review record: SRV-1 to SRV-9 results, every discrepancy (minor ones included), and a verdict on each of SC-1 to SC-10 |

**Why E9 and not E13.** The draft metadata declares `specification_revision: "v0.1.0-E9"` and describes E9. Reviewing
it against the applied errata would test a synchronization that has deliberately not been made (see
`application-record.md` §5). The E10 to E13 metadata follow-up goes through the S1-c route only after S1-c acceptance.

**Unchanged:** decisions S1-D7, S1-D8, S1-D10, S1-D11 stay separate. No metadata migration, codec or decoder change.
