# Errata application record: E10 to E13 (application candidate v0.1.0-E13)

> **Later:** accepted as submitted, not a clean validated release, not to be merged yet; option 2 selected (`acceptance-record.md`; `../migration/E9-to-E13-metadata-migration-plan.md`).

**Status. Applied on `isa-s1/implementation` for application acceptance; not merged.** Main stays at `6783f6a`
(v0.1.0-E9). No binary encoding version, ISA encoding, `ISA_VERSION`, generated file, metadata, schema, codec or
decoder change. No remote CI. Inputs read only: `aix-arch` `555ac006` (`docs/151`), `7aa94583` (`docs/153`);
`aix-compiler` `a127fbd5`; `aix-rtl` `93887d27`.

## 1. Numbering in actual application order

| Applied | Commit | Content | Former label | Decision record |
|---|---|---|---|---|
| **E10** | `6371210` | SFU accuracy measurement (A2, R1), M-8 cutoff (exactly +0, outside the guarantee, no `VRCP` cutoff), §9.1 special values, N1, Z1; NaN payload unspecified | E10 (proposed) | `../closure/E10-final-wording.md` |
| **E11** | `fd9dd86` | `MMA` with no output columns (K-3 revision 2) | "E-K3"; first drafted as "E12" (`../fa-clarification/proposed-E12-mma-empty-product.md`) | `../k3-mma-n0-clarification.md` §9 |
| **E12** | `ec0aca6` | bounded `VFILL` | "E-VF" (AT-7) | `../closure/vfill-final-wording.md` |
| **E13** | `d82792a` | cross-queue tile write ordering (B-1) and tile access classification (C10-Q1) | "E-TW" | `../closure/tile-write-ordering-clarification.md`; `checker-acceptance-b1-c10q1.md` |

Each commit adds a "Specification revision: v0.1.0-EN" line naming the previous revision's commit, a §16 row, and
updates the §16 sentence "New errata start at …" (now E14).

**Not applied, final or reconciled wording ready:**
- the S1-D9 tile-state package, formerly "proposed E11" (`S1D9-final-wording.md`, label E-S1D9);
- the reset erratum (`reset-erratum-reconciled.md`, label E-RR).

Each takes the next free number when applied. The label "E11" in older records means the S1-D9 package where they
predate this record; "E12" in `proposed-E12-mma-empty-product.md` means the first K-3 draft.

## 2. E10-R1 deferred, and cross-references

| Place | Treatment |
|---|---|
| §5.3 SFU row | the v0.1.0-E9 fused sentence is kept verbatim ("`VEXP2` optionally fuses `VSUB` (`VEXP2 t, vec` computes `exp2(t − vec[r])`) and `VROWSUM` (`VEXP2.SUM t, vec, dst`)"), plus "the rounding of the fused subtraction and the values the fused row sum adds are not specified beyond this sentence (E10 defers them)". "accuracy ≤ 2 ulp BF16 after convert" is replaced by the reference to §9 and §9.1 |
| §9 *SFU input* | the fused input is "the difference `t − vec[r]` as the implementation forms it; v0.1 does not specify the rounding of that difference". The cutoff applies to every SFU input, as in E9 |
| §16 E10 row | states the deferral |
| `../closure/E10-final-wording.md` §3 "Fused" paragraphs | **not applied** (E10-R1); kept as the record for a later decision |
| S1-D9 package §6.6 | `VEXP2.SUM` keeps its destination domain and layout only; its values stay as E10 leaves them (`S1D9-final-wording.md` F-3) |
| PA-4 | **declined**, unchanged |

**Profile requirements, unchanged:** NC-7 (VEC rounding), NC-8 (`VCVT` rounding), the association of `VROWSUM` /
`VEXP2.SUM` additions beyond E1, and SFU behaviour on arbitrary binary32 inputs. The applied §9 *Not covered* item says
so.

## 3. Owner directions on wording, and where they landed

| Direction | Applied text |
|---|---|
| E13: recovery of defined state after unordered writes must not imply a partial later write specifies unwritten elements | §8.2 obligation 5, second paragraph: "A later write that both conflicting writes happen-before specifies only what that write itself specifies … Every element it does not write stays unspecified" (changed from the `145a809` wording "unspecified until a later write that every earlier write happens-before") |
| E13: classification separate from data and metadata effects; no permission for every zero-extent `LOAD` | §8.2 *Tile accesses for ordering*, last paragraph |
| E11: no expansion to masked, wide, `row0`, M = 0, partial tiles | §5.4 E11 item 1 and the "Not decided by E11" line |
| E12: `P-ready` clearing coordinated with the S1-D9 package and the K-3 exception | E12 states its clearing itself; the S1-D9 package rule 2 lists `VFILL`; A-K1 does not apply to `VFILL` |
| §2.1 exception for E11 | §2.1 last sentence now refers to §5.4 E11 |

## 4. Validation (one authorized run each, no retries)

Run on the candidate at `d82792a` with `docs/isa-s1/application/` uncommitted. Logs: `validation/make-test.log`,
`validation/make-check-gen.log`.

| Command | Result |
|---|---|
| `make test` | **exit 2: 141 passed, 1 failed.** Failed: `tests/test_s1c_spec_consistency.py::test_vfill_is_marked_encoded_undocumented_in_both_places` (`assert "encoded-undocumented" in _section("### 5.3")`) |
| `make check-gen` | **exit 0**: `generated/aix_isa_pkg.sv` and `generated/aix_isa.h` equal the generator output |

**Byte identity.** `git diff main -- generated/aix_isa_pkg.sv generated/aix_isa.h` is empty. Since `145a809` nothing
under `generated/`, `python/` or `tests/` changed. SHA-256 at `d82792a`: `isa_encoding.json`
`1db05dbf75b283a7b9b4d0ae13ea4ea85b3b7b9ca32b1aaedf6dff5d84b096c3`, `aix_isa_pkg.sv`
`31bbb21bc5d92f0f4ee615a430961f3b3fb7a1915820a66bb8b6fa4551f9e7b0`, `aix_isa.h`
`d11e6bb7d1e6a627d7b9011c195126b64387e48b48b28a67728c843a211328fc`, `generated/draft/aix_isa_metadata.json`
`e186642cfb56f49146ba2b7a864317d5fe48a18e22d61e4ea6de196a5133190a`, all equal to the S1-c package. `ISA_VERSION`
stays "0.1.0"; the encoding version is unchanged.

## 5. Discrepancy identified (stop condition): spec and draft metadata synchronization

| Fact | Detail |
|---|---|
| What fails | the test asserts that `VFILL` is "encoded-undocumented" **both** in spec §5.3 and in the metadata (`SEM["instructions"]["VFILL"]["completeness"]`). E12 specifies `VFILL`, so §5.3 no longer says so; the metadata, pinned to v0.1.0-E9, still does |
| Predicted | yes, statically, before the run. The run confirms it |
| Why it is not fixed here | each fix expands the release: (a) changing `isa_semantics.json` and regenerating `generated/draft/aix_isa_metadata.json` is a metadata migration and a generated change, both excluded; (b) re-pinning the metadata's `specification_revision` to E13 is the same; (c) editing the test weakens an encoding/spec consistency test, which is excluded ("do not weaken existing encoding tests"); (d) re-inserting "encoded-undocumented" into §5.3 only to satisfy the test would misstate the applied text |
| Nature | the test compares the **current** spec with metadata that describes **E9**. After any erratum that changes a fact the metadata records, the two diverge by design until the S1-c route updates the metadata |
| Other latent instances | none caught by the existing tests. The metadata also still records `p_ready` and `MMA` N facts as at E9 (TS-1, TS-3, no N = 0 case) and `VROWMAX`/`VMAX` without N1/Z1; none of these is asserted against the spec text by a test |
| Owner decision needed | one of: (1) accept the candidate with this test failing, recorded, until the S1-c route re-pins the metadata; (2) authorize a separate metadata synchronization change (E9 → E13) after S1-c acceptance, with its own validation; (3) authorize a test change that pins the assertion to the E9 spec text (for example by reading the spec at `6783f6a`), reviewed as a test change. No option is taken here |

## 6. What is not done

No main merge; no metadata migration; no codec, decoder or generated change; no remote CI; no second test run. S1-d,
S1-e not started. No RTL conformance claimed.
