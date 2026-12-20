# Open findings register after the E13 migration (MRV-4 to MRV-9, MRV-R1, MRV-R2)

**Status. Recorded; no data or test change in this release.** Each item needs its own authorized round.
**Accepted metadata semantics are not broadened by this register.**

| # | Severity | Finding | Disposition in this release | For a later round |
|---|---|---|---|---|
| MRV-4 | minor | four undeclared clause-backed wording departures | declared as MEX-D8, MEX-D9 (preregistration A1) | none |
| MRV-5 | minor | the `n-zero-zero-work` condition reads "established by other facts of this record" instead of E11's "established by the other provisions of this specification" (MEX-D10). Narrower, fail-closed; not met from the metadata alone while `acc` `p_ready` is TS-1 | **kept as integrated.** The restored E11 wording is preserved here as the target text: *"Conditional (E11): where the same instruction with N ≥ 1 output columns is legal and its semantics are established by the other provisions of this specification, N = 0 … is legal zero work …"* | apply the restored wording in its own reviewed metadata change. Restoring it widens the condition to E11's own, which is clause-backed; it is not done silently |
| MRV-6 | minor | TN-2's atom half is implied by the schema and `cross_check`; **TN-3's identifier allowlist admits alphanumeric tokens** ("accuracy A2", "within x128 of", "bound E2", "error of R1" pass) | recorded limitation; the tests are not weakened | replace the allowlist with an explicit token list |
| MRV-7 | minor | `outside-domain` does not list the zero-extent forms (carried by the AT-7 cases) | recorded | add the zero-extent forms to the statement |
| MRV-8 | minor | MMA-family `acc` `effect` has no N = 0 note | recorded; consistent with MQ-5 | S1-D11 |
| MRV-9 | editorial | `VEXP2.SUM` numerics "accuracy … §9.1"; "P-ready" without "for acc in ACC"; GR-1's E11 sentence unconditional | recorded | editorial round |
| MRV-R1 | minor | VB-4-R `mktemp` unchecked | addressed in the run command (`ls -d` logged) | none |
| MRV-R2 | minor | VB-4-R exit status not in the log | addressed (`echo "exit $?" >> log`) | none |

Also open, unchanged: SBF-1 and SBF-2 (CRV-9, a separate S1-b follow-up); SRQ-1 (CRV-13, `../../application/srq-1-set-immediate.md` §6).
