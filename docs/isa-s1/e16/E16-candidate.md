# E16 candidate (E-S1D9, the S1-D9 tile-state package): record and preregistration

**Status: candidate revision 2b (§8), awaiting its non-author delta review.** Revision 1 stopped at EV-2 (`validation/README.md`; that failure and its full log are kept, and revision 1's EV-3 and EV-4 stay non-counting). Revision 2 (§7) failed its delta review before any execution (ERV16-R2-1). Not integrated. No grant retired yet.
- **Acceptance unit.** E-S1D9, separate from E15 (W-F1, applied at main `d9b7f86`).
- **Branch.** `isa-s1/e16-candidate`, from main `d9b7f86` (v0.1.0-E15).
- **Number.** **E16**, the next free number.
- **Earlier lane.** The stopped `isa-s1/e15-candidate` lane (`7c01aad`) is kept as the record. Its correspondence
  record is carried here byte-identical at `docs/isa-s1/e15/clause-metadata-correspondence.md`.

## 1. Authorization (project owner, 2026-12-20; summarized)

**Route SB-0 approved.** That is the reviewed CP-3 mechanism with the XP-1/XP-2 precedents, schema 0.2.0 unchanged,
implementing correspondence §8:
- close TS-1 at the specification level;
- XP-3 and XP-4 as representation limitations, not unresolved ISA semantics;
- the established general rules and described constraints retained;
- 17 destination facts stated accurately;
- 16 read facts machine-unresolved under XP-3, and 3 `MMA` accumulator facts under XP-4;
- the N = 0 exception preserved;
- source/destination aliasing and the `VCVT` in-place case accounted for.

**Further conditions:**
- No unresolved field may imply set, clear, unchanged, not-applicable or permission to optimize.
- The export must distinguish established text from incomplete machine coverage.
- A consumer applicability record is required.

**Procedure:**
- Prepare on the E15 base, preserving the E14-controlled text and the W-F1 correction.
- A non-author static review, then one execution each of the four validation classes.
- If all pass, a conditional merge.
- Retire grants only after an individual coverage check. PZ-1 stays unless G-4 is resolved.
- No expansion of partial-tile, zero-extent, addressing, `wide` or `row0` semantics.

## 2. Inputs (pinned in `apply_e16.py`)

| Input | Pin |
|---|---|
| Wording | `docs/isa-s1/application/S1D9-final-wording.md`, blob `5b1c0296…` (= its blob at the accepted pin `a5ba351c`). **The text is read from that file by the script, not retyped** |
| ES-1 to ES-3 | `isa-s1/followups-after-e14` `docs/isa-s1/followups/e-s1d9-proposal-after-e14.md` §2 |
| Correspondence | `docs/isa-s1/e15/clause-metadata-correspondence.md` §3, §7 and §8 (route SB-0), blob as at `7c01aad` |
| Spec | `a6819d91…27cb` (main `d9b7f86`) |
| Metadata | `isa_semantics.json` `312d60a2…` |
| Schema | `metadata.schema.json` `b8b841a5…` (0.2.0; read only, not changed) |
| Tests | `test_s1c_semantics.py` `e71d1500…`, `test_s1c_spec_consistency.py` `b6fb7bcb…` |
| Committed export | `21f222c4…b98e` |

## 3. Exact change (`apply_e16.py`, run once on those inputs)

| File | After |
|---|---|
| `spec/aix-isa-v0.1.md` | blob `8511158d3c6287a45750115bd073a7ae82b695f3`, SHA-256 `43f139fdb079c9c7fc4e2f3ebd03e17192f58dbc88c6b0bac80335f5945ce445` |
| `python/aix_isa/data/isa_semantics.json` | blob `ff02a2bb788b33e3af82e971aefd4aa5171ecd26`, SHA-256 `286504739c0a8b77b35c28614cb0b8864dc612d9b3a2ecd1ec6295c91d9ad4be` |
| `tests/test_s1c_semantics.py` | blob `2edc8666309d0780086374fda6dc58dc6368d044` |
| `tests/test_s1c_spec_consistency.py` | blob `d4f54e56bcb8c87f7283245f770d63464011f20f` |
| encoding, codec, SV/C views, schema, `semantics.py` | **unchanged** |

### 3.1 Specification

| Edit | Where | Content |
|---|---|---|
| S-1 | header | revision line v0.1.0-E16 after E15's |
| S-2 | §2.1 | wording §1.1 (full tile; per-row vector) and §1.4 (valid regions for full tiles and per-row vectors), after the §2.1 paragraph |
| S-3 | §5.4 | wording §1.5 (`MMA.T`), after "Accumulation is FP32. …" and before E11's paragraph |
| S-4 | §6.3 | wording §1.3 (`P-ready` transitions, rules 1 to 7, A-K1, reliance paragraph), at the end of §6.3 |
| S-5 | new §6.6 | wording §1.2, after §6.5 |
| ES-1 | §6.3 rule 4 | "After the fault and until reset, the `P-ready` attribute of every tile is not specified, as the contents are not (§8.6.5); after reset, §10.3 (c) applies." |
| ES-2 | §6.3 rule 7 | "… except that after reset no tile is `P-ready` (§10.3 (c), E14)." |
| ES-3 | §16 row | "… and not specified after a fault until reset (§10.3 (c))." |
| **ES-4 (new; for review)** | §5.3 `VNEG` row | "…, which v0.1 does not yet specify (open item TS-1)." becomes "… (§6.3, erratum E16)." |
| S-6 | §16 | the numbering note ("E16 defines v0.1.0-E16. New errata start at E17.") and the E16 row: wording §4 with ES-3, the former label, the ES-4 note and the record pointers |

**ES-4** is a consequential citation edit outside the accepted wording.
- Without it, §5.3 would still say that the `P-ready` effect of `VNEG` "v0.1 does not yet specify (open item TS-1)",
  while §6.3 rule 2 now specifies it and TS-1 is closed.
- It changes no semantics. `VNEG` is an in-place VEC operation, which rule 2 covers.
- The reviewer is asked to confirm this.

**Formatting choices (no content change):**
- The wording's soft-wrapped blockquote lines are joined with one space.
- `(erratum E-S1D9)` becomes `(erratum E16)`.
- The wording's bold title `**6.6 Per-row results …**` becomes the heading `### 6.6 Per-row results (erratum E16)`.
- The wording's unquoted remark after §1.4 ("An `MMA` with N = 0 has no full `b` …") is commentary and is not spec
  text.

**Asserted byte-identical by the script:**
- the E14 span §10.1–§10.5 (`f8949df2…4987`);
- the E5 row (`607b7aa5…a01e`);
- the E15 §9 bullet line.

### 3.2 Metadata (route SB-0)

| # | Change |
|---|---|
| M-1 | **17 destination facts** → `established`, `clear`, basis §6.3, E16, `applies_when` ACC (the `VFILL` precedent, E12). These are 16 operand facts (§1 of `consumer-applicability.md`) and the `VCVT dst` case `dst ∈ ACC`. The `VCVT dst` case `inplace = true` → `set` is unchanged *(The `inplace = true` case: superseded by §7.3, R2-2.)* |
| M-2 | **16 read facts** → `unresolved`, open XP-3, no value, with the representation-limit note. `VCVT src` gains the case `inplace = true` → `unresolved` [OQ-2, XP-3] (EBV-5) |
| M-3 | **3 accumulator facts** (`MMA`, `MMA.T`, `MMA.MASKED` `acc`) → `unresolved`, open XP-4, no value, with the note. A new described constraint `acc-p-ready` on each (basis §5.4, §6.3, E11, E16). `n-zero-zero-work` is **byte-identical** |
| M-4 | `full-tile-closure` (described) on `VSUB`, `VMUL`, `VADD`, `VMAX`, `VEXP2`, `VEXP2.SUM`, `VRCP`, `VLOG2`, `VSIGMOID`, `VSCALE_ACC` (`wide = 0`), `MMA` (`row0 = 0`, `wide = 0`) and `MMA.T` (T_K = T_N). Also `inplace-full-tile-closure` on `VCVT` and `copy-valid-region` on `VCOPY`. The `valid_region` facts stay `unresolved` TS-2 / TS-3: no atom refers to a valid region |
| M-5 | `MMA.T` `transposed-index` (described; §5.4, E16) |
| M-6 | §6.6: `per-row-result` (described) on `VROWMAX`, `VROWSUM` and `VEXP2.SUM`, and `dst-distinct` on `VEXP2.SUM`. `vec-per-row` (described) on the `vec` of `VSUB`, `VMUL`, `VADD`, `VMAX`, `VSCALE_ACC` and `VEXP2`, with the operand's `present_when` as its `when`. The `dst` of `VROWMAX` and `VROWSUM`: `kind-2d` → `established` (§6.6, E16) |
| M-7 | **OD-3 closed:** `VEXP2.SUM dst` domain → `established` VEC, `kind-2d` established, `p_ready` → `not-applicable` |
| M-8 | Open items: **TS-1 and OD-3 removed** (closed; the precedent is M-8 at E10). **XP-3, XP-4 added**, titled "Not expressible: …", with the representation-limit note. TS-2, TS-3 and TS-4 notes narrowed by an appended sentence |
| M-9 | General rules **GR-11** (rule 3; the aliasing case: a tile named as both source and destination is not named only as a source, so rule 1 or 2 governs, and no such form becomes legal), **GR-12** (rules 4 and 5; ES-1) and **GR-13** (rule 7; ES-2; the reliance paragraph) |
| M-10 | Consumer rule **(4)** in `description`: "Not expressible" items are schema limits; facts citing them fail closed |
| M-11 | Each touched record's `open` list: TS-1 is replaced in place by the XP items it now cites. Items no longer cited (OD-3; TS-4 on `VROWMAX`/`VROWSUM`) are dropped. Record-level declarations are kept (`SEND` M-5). `specification_revision` → v0.1.0-E16 |

**Decisions not to extend (for review):**
- The `vec` `kind-2d` requirements stay `unresolved` TS-4, because §6.6 says that row tiles in these roles are not
  specified.
- `VEXP2.SUM vec` gets no `vec-per-row`, because §6.6 names `VEXP2` and not `VEXP2.SUM` for the `vec` rule. The fused
  form is named only in §2.1 item 1.
- `VNEG` gets no closure constraint: its valid region is already `established` `preserve` (E9).
- `MMA.MASKED` gets no closure constraint: masks are open.
- Record-level `basis` lists are unchanged; each new fact carries its own basis.
- Instruction extents are unchanged. TS-2 still covers the written extent, as
  `test_no_extent_is_established_beyond_its_clause` asserts.

**Pre-existing, not changed:**
- *(Superseded by §7.3, R2-2: the case is now CP-3.)* The `VCVT dst` case `inplace = true` → `set` holds for any `inplace = true`, including the OQ-2 form `dst ≠ src`. It
  predates E16 (S1-c).

### 3.3 Tests (static count 167 + 3 = **170**)

- `test_s1c_semantics.py`:
  - the envelope assertion → v0.1.0-E16;
  - new `test_e16_p_ready_destinations_reads_and_accumulators`;
  - new `test_e16_closes_ts1_and_od3_and_marks_representation_limits`.
- `test_s1c_spec_consistency.py`: new `test_e16_tile_state_is_stated_and_e14_e15_are_kept`, which covers the E14 span
  hash, the E15 bullet, ES-1 to ES-4 and the §16 row.
- No existing assertion is removed or weakened.

### 3.4 How the candidate was produced (disclosure)

- **Self-checks.** `apply_e16.py` includes its own structural checks, written independently and importing nothing from
  `aix_isa`:
  - a JSON-Schema-subset validation against the unchanged schema;
  - status/basis/open consistency, declared open items and completeness;
  - the 16/3/16+1 counts;
  - no value on any XP fact.
- **Dry runs.** It was dry-run three times on a scratch copy outside the repository. Two runs stopped on the script's
  own assertions, which were then corrected: a label count, and the `SEND` M-5 record-level item. The third ran
  clean. It was then run once in the worktree.
- **Nothing else ran.** No test, export or `make` target was run. Those are EV-1 to EV-4.
- **Predicted export.** The script predicts EV-1's export by data substitution: the committed export, with
  `semantics`, its source hash and the revision replaced, serialized as `semantics.serialize`. It does not run
  `aix_isa`.

## 4. Provisional grants: individual coverage check (proposed; for review)

| Grant | Statement (pinned) | E16 text covering it | Proposed disposition at merge |
|---|---|---|---|
| PA-1 | `VROWMAX`/`VROWSUM` `dst` 2-D VEC, row r at `(r, 0)`, region `(64, 1)`; `vec` of `VSUB`/`VMUL`/`VADD`/`VMAX`/`VSCALE_ACC` a per-row vector read at `(r, 0)`; an in-place per-row operand of `VSUB`/`VMUL`/`VADD`/`VMAX`/`VEXP2`/`VRCP` operated at `(r, 0)` | §6.6 bullets 1, 2 (full `src` → per-row vector of T_M = 64 rows) and 4; §2.1 definitions (`(M, 1)`; `vec[r]` is `(r, 0)`); §2.1 item 1 (valid region `(64, 1)` kept), with §5.3's elementwise semantics ("row-broadcast elementwise"; `VMAX` "for each element"; SFU "each element of the valid region", E10) | **retire at merge**, on the owner-confirmed reading PA1-I (§7.4), after the clause-by-clause recheck in §7.4. Revision 1 proposed *partial* (ERV16-2); that is superseded by PA1-I |
| PA-2 (a), (b) | full-tile closure of `VMUL`, `VSUB`, `VADD`, `VMAX`, `VEXP2`, `VRCP`, `VSCALE_ACC` (`wide = 0`) and in-place `VCVT`; `VCOPY` copies the region | §2.1 items 1 and 2 (a superset of the list), same condition ("full or per-row vectors") | **retire** |
| PA-2 (c) | `MMA.T` (`a` in INP, non-accumulating) and `MMA` (`a` in ACC `P-ready`, non-accumulating or accumulating onto a full `acc`) leave `acc` full | §2.1 item 4 (`row0 = 0`, `wide = 0`, `a` and `b` full, `acc` full if accumulating; `MMA.T` with T_K = T_N). The basis for the non-accumulating case is item 4's own parenthetical "(and `acc` full if `accumulate = 1`)", read as the controlling condition on `acc` over the preamble's "the operands named" (ERV16-5; for example the first `MMA.T` into an `acc` left empty by reset, §10.3 (c)) | **retire** |
| PA-3 | `MMA.T` T_K = T_N = 128, non-accumulating, full: acc[i, j] = Σ_k a[i, k]·b[j, k] | §5.4 `MMA.T` (erratum E16) | **retire** |
| PZ-1 | zero `row0`/`col0` of `LOAD.2D`/`STORE.2D` | none (G-4 is untouched) | **stays provisional** |
| PA-4 | fused forms | none | **still declined** |
| PA-5 | `VMAX`/`VROWMAX` | E10 §5.3 | superseded by E10 (unchanged) |

The compiler must still re-pin to the merged text (DR-5).

## 5. Validation (preregistered; each run once, after the non-author review)

**Commit chain.**
1. `C` is the commit that records the review.
2. EV-1 runs on `C` with a clean tree, and its output is committed as `C+1` (the draft only).
3. EV-2 to EV-4 run on `C+1`.
4. Logs are written outside the repository, then committed at `C+2`.
5. All runs are in `bash`, with literal paths.

| # | Class | Command (exact) | Expected | Stop if |
|---|---|---|---|---|
| EV-1 | metadata export and exact delta | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0. Only `generated/draft/aix_isa_metadata.json` changes (old SHA-256 `21f222c4…b98e`). **Its new SHA-256 is exactly `ee319432a89c4c17cb4f7349bb45ef017bc87ddc1fe565b0414155079bffdb21`**, the export predicted by `apply_e16.py`. That fixes the delta exactly: `semantics` equals the reviewed source, the source hash is `28650473…`, the revision is E16, and `derived` and `encoding` are unchanged | any other change or hash |
| EV-2 | full repository tests | `make test` | exit 0; last line `^170 passed in [0-9.]+s$`; no other result class | anything else |
| EV-3 | generated views | `make check-gen` | exit 0 | non-zero |
| EV-4 | encoding and artifact identity | `bash docs/isa-s1/e16/ev4.sh <C, literal>` | 48 PASS, `EV-4: PASS`, exit 0. It checks: the four inputs pinned at `C` and HEAD; the encoding, SV and C views and the **schema** byte-identical to `d9b7f86` and `aaa21e95` | any FAIL |

**Stop rule:**
- The first deviation stops the E16 lane.
- There is no retry and no repair.
- The evidence is kept.

**Integration condition:**
- All four checks met.
- The review found no unexpected semantic change.
- Main has not moved from `d9b7f86`.
- Then a `--no-ff` merge with `[skip ci]`, and handoffs to the compiler and RTL owners with the grant dispositions.

**Date:** `DATE = "2026-12-20"`. A later UTC date at application would change the spec blob and need a delta review
first.

## 6. Non-author static review of revision 1 (`3960180`): gate no, documentation only; resolved in `C`

The review was static. No test, export, `make`, `aix_isa`, `apply_e16.py` or `ev4.sh` was run.
- It independently joined all 26 accepted-wording paragraphs against the spec: exact.
- It independently re-implemented the schema and cross-check rules: 0 errors.
- It recomputed the EV-1 export hash independently: `ee319432…db21`, matching §5.
- It checked the EV-4 pins and the 48-check count, and the 170 static test count.

| ID | Severity | Finding | Disposition in `C` |
|---|---|---|---|
| ERV16-1 | significant | The pre-existing `VCVT dst` case `inplace = true` → `set` also matches the OQ-2 form (`dst ≠ src`). E16 rule 1 sets only for `dst = src`; rule 2 would clear if that form is legal | **documented:** `consumer-applicability.md` §1 and CA-6 limit reliance on the `set` case to `dst = src`. The data is not changed: schema 0.2.0 has no tile-identity atom, and making the case unresolved would remove the only established `set` fact. **Recorded as a pre-existing S1-c limitation, submitted for owner acknowledgement** |
| ERV16-2 | significant | PA-1 clause (v) is not covered for `VSUB`/`VMUL`/`VADD`/`VMAX`; the metadata keeps their written extent TS-2 | **§4 changed to partial**; that residue stays provisional pending an owner ruling |
| ERV16-3 | minor | The TS-3 note's narrowing sentence omits T_K = T_N for `MMA.T` (the `MMA.T` constraint states it) | **known, not fixed** (fixing needs a metadata revision 2 and a re-review). Consumers: read the TS-3 note with the `full-tile-closure` constraint of each record |
| ERV16-4 | minor | `full-tile-closure` of `MMA`/`MMA.T` says "(n-zero-zero-work applies)" without E11's condition | **known, not fixed** (same reason). Read it as "governed by E11 where E11 applies"; `n-zero-zero-work` itself states the condition |
| ERV16-5 | minor | PA-2 (c) non-accumulating case relies on item 4's parenthetical | **§4 cites it** |
| ERV16-6 | minor | The kind cell of the §16 E16 row omits §5.3 (ES-4) | known; the revision line and the row's last cell state it |
| ERV16-7 | info | ES-1 was completed grammatically ("… applies.") | none |
| ERV16-8 | info | ES-4 is consequential and necessary to close TS-1 at the specification level; it adds no semantics | **kept. ES-4 lies outside the accepted wording, so it is submitted for owner acknowledgement.** The reviewer found no semantic change, so it does not trigger the stop rule |
| ERV16-9, ERV16-10 | info | the TS-2 note's wording; XP facts use status `unresolved` per the CP-3 precedent, and this is disclosed | none |
| ERV16-11 | info | the new tests check fragments; EV-1's exact hash and EV-4's pins cover byte identity | none |

**Review verdicts:**
- Spec text: met. No new partial-tile, zero-extent, addressing, `wide` or `row0` semantics, except the minors
  ERV16-3 and ERV16-4.
- E14, E15 and E5: unchanged.
- SB-0 partition: 16 + 1 `clear`, 16 XP-3, 3 XP-4. Aliasing is sound, and no XP fact holds a value.
- Schema and cross-check: met. The EV-1 predictor is sound, and `ev4.sh` is correct.
- Grants: PA-1 partial; PA-2 (a), (b), (c) and PA-3 retire; PZ-1 stays.

**Gate.** The reviewer's condition was that items 1 to 4 be made in `C`. Items 1 to 3 are made. Item 4 asked that
the owner's acknowledgement of ES-4 be *recorded*. No such acknowledgement exists, so `C` records ES-4 as reviewed,
found non-semantic, and submitted to the owner. ERV16-1 is treated the same way.

No spec, metadata or test blob changed between `3960180` and `C`. The EV-1 hash, the EV-4 pins and the 170 count stay
valid. **This commit is the reviewed candidate `C` for EV-1 to EV-4.**

## 7. Revision 2 (owner direction, 2026-12-20)

**Base.** `a660469`, the stopped revision 1 with its ledger. **Script.** `apply_e16_r2.py`, run once on the revision-1
outputs. Its input hashes are asserted, and it imports nothing from `aix_isa`.
- **Dry run.** It was dry-run once on a scratch copy outside the repository, then run once in the worktree.
- **Nothing executed.** No test, export or `make` target was run.

| File | Revision 1 | Revision 2 |
|---|---|---|
| `spec/aix-isa-v0.1.md` | `8511158d…` | **unchanged** (asserted) |
| `isa_semantics.json` | `ff02a2bb…` | blob `c17cb213daa8604c6ea65efbfdc7e931e094af19`, SHA-256 `13fffcb080acf752a0abce45397e0aa9b7f7cfd32a5aa82b76df81f497ca90e5` |
| `tests/test_s1c_semantics.py` | `2edc8666…` | blob `dacc2112e862473a8117a4b33bdca078e57e4ebe`, SHA-256 `30eb7861…ddcf1` |
| `tests/test_s1c_spec_consistency.py` | `d4f54e56…` | **unchanged** (asserted) |
| schema, encoding, views | — | unchanged |

### 7.1 ES-4: owner approval (recorded)

> Owner, 2026-12-20: "Approve the consequential editorial update in the VNEG row of section 5.3. Replacing the
> obsolete TS-1 reference with section 6.3 is necessary and introduces no new semantics."

ERV16-8 is closed. The spec text is unchanged from revision 1.

### 7.2 R2-1: the EV-2 test correction (owner-approved), checked before execution

The selection `if "E16" in c["basis"]` becomes `if "E16" in c.get("basis", [])` (the owner-approved line). Two new assertions, **beyond the approved line and accepted by the delta review (ERV16-R2-6) as strengthening only**, are added
before it:
- the constraints without a basis are **exactly** `LOOP` `static-count-zero` (unresolved), `LOOP` `step-zero`
  (unresolved), `SETBASE` `immediate-width` (contradictory) and `VCVT` `inplace-same-tile` (unresolved);
- every `established` constraint has a non-empty basis.

| Owner condition | Check (static) |
|---|---|
| Absence of basis accepted only where the schema permits it | Schema 0.2.0 `constraint.required` is `id, kind, status, fault`; `basis` is optional. The cross-check (`semantics.py`) requires a non-empty basis for every `established` node. The four basis-less constraints are unresolved or contradictory, each with an open item. The new assertion pins exactly these four, so a fifth would fail the test |
| Established facts still satisfy their basis requirements | the new `all(c["basis"] … if c["status"] == "established")` asserts it for constraints. `cross_check` (run at load by every test) still enforces it for every node |
| The intended assertion is not weakened | The intended selection is the constraints whose basis contains E16. A constraint without a basis cannot be one, so `.get(…, [])` selects the same set. The exact list of 29 E16 constraints (28 from revision 1 + `inplace-p-ready`, R2-2) and their kind, checkability, fault and status are still asserted. The test is **strengthened** by the two new assertions |
| The four older constraints keep their status | the data is unchanged for them (`apply_e16_r2.py` asserts the four with their statuses); the new assertion pins the statuses |

### 7.3 R2-2: the `VCVT` in-place case (ERV16-1; owner item 3)

**Owner acceptance (recorded).**
- The established `P-ready = set` effect may be relied on only for a legal ACC in-place conversion with `dst = src`.
- The OQ-2 form, with `dst ≠ src`, stays unsupported. No legality ruling is made for it.
- The consumer record must fail closed for unknown or unequal identities.
- The `inplace` flag alone must not be presented as sufficient.

**Finding: the existing mechanism could not prevent that reading.**
- Revision 1 kept the S1-c case `inplace = true` → `established` `set`.
- Consumer rule (1) lets any consumer rely on an established fact. A machine consumer would therefore read the flag
  alone as sufficient, whatever the prose record says.
- So, as the owner directed, the case is moved to the **CP-3 route**:

| # | Change |
|---|---|
| R2-2a | `VCVT dst` `p_ready` case `inplace = true` → `{"status": "unresolved", "open": ["XP-5", "OQ-2"]}`, with **no value**. A fact-level note says the flag alone does not establish the effect and that the case asserts nothing. The `dst ∈ ACC` → `clear` case and the `not-applicable` default are unchanged |
| R2-2b | New open item **XP-5**, "Not expressible: the P-ready effect of VCVT with the in-place qualifier (set only when dst = src)". It cites §6.3 and E16 and carries the representation-limit note |
| R2-2c | New described constraint **`inplace-p-ready`** (established; §6.3, E16): "Where dst = src, VCVT t, t, bf16.inplace sets the P-ready attribute of t at its completion …; nothing is stated for the in-place qualifier with dst ≠ src (OQ-2) …" |
| R2-2d | `VCVT` `open`: XP-5 is added |
| R2-2e | `consumer-applicability.md`: the in-place row → XP-5, **not reliable from the data**. CA-6 → **fail closed**: conclude `set` only after one's own verified proof that `dst` and `src` are the same tile in a legal ACC in-place conversion. Otherwise conclude nothing |
| R2-2f | Tests: two existing assertions pinned the old `set` case: `test_tile_state_effects_are_separate_from_data_effects` (S1-c) and the revision-1 E16 test. Each now pins the new case exactly, and the first also asserts that `inplace-p-ready` is established. **This deliberately changes an existing assertion, at the owner's direction (CP-3 for this case).** It is equally exact, not weaker |

**Unchanged:**
- GR-4, the established prose of §6.3 ("marks the tile P-ready"), which is not a per-field fact.
- The `VCVT src` inplace case [OQ-2, XP-3].
- `inplace-same-tile` (OQ-2).

**Static test count:** still **170**. No test was added or removed.

### 7.4 PA-1: the owner-confirmed reading (PA1-I) and the clause-by-clause recheck

> **PA1-I** (owner, 2026-12-20). For an otherwise legal `VSUB`, `VMUL`, `VADD` or `VMAX` whose in-place operand is an
> established 2-D VEC per-row vector with valid region `(M, 1)`, the row-broadcast elementwise operation applies at
> element `(r, 0)` for each valid row, using its legal per-row source or immediate operand. The valid region remains
> `(M, 1)`. This reading covers the existing bounded PA-1 per-row workload, subject to its original operand and shape
> restrictions. It does not establish general partial tiles, additional aliasing permissions, unspecified rounding
> rules or arbitrary written extents.

| PA-1 clause (pinned text) | Applied clauses | Covered |
|---|---|---|
| (i) the `dst` of `VROWMAX` and `VROWSUM` is a 2-D VEC tile | §6.6 bullet 1 | yes |
| (ii) the value for row r, r < 64, is written at `(r, 0)` | §6.6 bullet 2: for each row r of `src`'s valid region. `s` is a full `[64, 128]` ACC tile (T_M = 64) | yes |
| (iii) the resulting valid region is `(64, 1)` | §6.6 bullet 2: full `src` → a per-row vector of T_M rows; §2.1: a per-row vector of M rows has valid region `(M, 1)` | yes |
| (iv) the `vec` of `VSUB`, `VMUL`, `VADD`, `VMAX` and `VSCALE_ACC` is such a per-row vector, read at `(r, 0)` | §6.6 bullet 4 (a per-row vector with at least as many rows as the in-place operand's valid region); §2.1: "Element `(r, 0)` holds the value for row r" and "`vec[r]` denotes element `(r, 0)`"; §5.3 "row-broadcast", `vec[r]` (`VMAX`, `VSCALE_ACC`) | yes |
| (v) an in-place per-row operand of `VSUB`/`VMUL`/`VADD`/`VMAX`: the operation applies at `(r, 0)`, r < 64 | **PA1-I**, on §2.1 (definitions; item 1, valid region kept) and §5.3 ("row-broadcast elementwise"; `VMAX` E10 "for each element") | yes, by PA1-I |
| (v) the same for `VEXP2` and `VRCP` | §5.3 (E10): "applied to each element of the valid region of `t`", together with §2.1 item 1 | yes |

**No residual gap was found.**
- PA1-I is used only for clause (v) of the four ops.
- Rounding of the VEC operations is not part of PA-1, and stays profile-level.

**Disposition at merge:**
- PA-1 **retires**.
- PA-2 (a), (b) and (c) (on item 4's parenthetical, ERV16-5) and PA-3 **retire** after their individual checks (§4).
- PA-4 is still declined. PA-5 stays superseded by E10. PZ-1 stays provisional (G-4).

### 7.5 Revision-2 validation (preregistered; one execution each, after the delta review)

**Chain.**
1. `C2` is the commit that records the delta review.
2. EV-1R runs on `C2`, and its output is committed as `C2+1` (the draft only).
3. EV-2R to EV-4R run on `C2+1`.
4. The logs are written outside the repository, then committed at `C2+2` next to revision 1's logs, which are kept.

**Execution rule (owner item 5):**
- Each check is a **separate** invocation, with its exit status captured explicitly.
- The next check is launched only after the previous one is read and its criterion met. There is no unconditional
  sequence.
- On a failure the evidence is kept and no dependent check is launched.

| # | Command (exact, `bash`) | Expected | Stop if |
|---|---|---|---|
| EV-1R | `PYTHONPATH=python python3 -m aix_isa export-metadata` | exit 0. Only `generated/draft/aix_isa_metadata.json` changes, from `ee319432…db21` to **`2ee756c709d5a5380dfc197bc10241355c3e5350e1b2bbde3a2c0f293a1eb1b5`** (predicted by `apply_e16_r2.py`; `derived` and `encoding` unchanged) | anything else |
| EV-2R | `make test` | exit 0; last line `^170 passed in [0-9.]+s$`; no other result class | anything else |
| EV-3R | `make check-gen` | exit 0 | non-zero |
| EV-4R | `bash docs/isa-s1/e16/ev4r.sh <C2, literal>` | 48 PASS, `EV-4R: PASS`, exit 0. Its pins are the revision-2 blobs (semantics `c17cb213`, test `dacc2112`; spec and consistency test as revision 1); encoding, views and schema are as at `d9b7f86` and `aaa21e95` | any FAIL |

**Integration condition:**
- All four checks met.
- The delta review found no unexpected semantic change.
- Main is still `d9b7f86`.
- Then a `--no-ff` merge with `[skip ci]`, and the compiler and RTL handoffs at once.

## 8. Revision 2b: answers the revision-2 delta review before any execution

### 8.1 Revision-2 delta review (non-author, static; on `fd177fd`): gate no

The reviewer confirmed:
- R2-1 meets all four owner conditions.
- The data move of R2-2 to CP-3 is faithful and minimal: no `default: "set"` remains.
- `apply_e16_r2.py` reproduces both files byte for byte.
- The EV-1R hash `2ee756c7…` was recomputed independently.
- The `ev4r.sh` pins and count are correct.
- The PA-1 recheck and PA1-I are met, with no residual gap.
- No other change was made, and revision 1's ledger and logs are preserved.

| ID | Severity | Finding | Revision 2b |
|---|---|---|---|
| ERV16-R2-1 | **blocking** | XP-5's note lacked the exact sentence "Representation limit of schema 0.2.0, not an open question of the specification." that the widened XP loop of the E16 test checks. **EV-2R would have failed again** | **fixed in the data:** the sentence is kept exactly, and the `dst = src` qualifier follows as a separate sentence. The test is unchanged on that point |
| ERV16-R2-2 | significant | GR-4 (established) still read "VCVT in place … marks the tile P-ready", without `dst = src` | **narrowed** to the clause §6.3 names: "VCVT t, t, bf16.inplace (dst = src, the form §6.3 names) … Nothing is stated for the in-place qualifier with dst ≠ src (OQ-2) …" The basis stays §6.3 |
| ERV16-R2-3 | significant | CA-6 stated a hypothetical effect ("rule 2 would clear") for the unsupported OQ-2 form | **removed**; CA-6 now says nothing is stated or concluded for that form |
| ERV16-R2-4 | minor | XP-5's title implied a result for `dst ≠ src` | **reworded**: "(rule 1 names dst = src only; the dst ≠ src form is OQ-2)" |
| ERV16-R2-5 | minor | `consumer-applicability.md` omissions | **fixed**: `inplace-p-ready` and GR-4 in §2; XP-5 in the schema-limit paragraph; §1 qualified for OQ-2 |
| ERV16-R2-6 | minor | the two extra assertions were labelled owner-approved; `c["basis"]` could raise | **relabelled** (§7.2); the test now uses `c.get("basis")` (same strength) |
| ERV16-R2-7 | minor | §3 had no forward pointer to R2-2 | **added** |

### 8.2 Exact change (`apply_e16_r2b.py`, run once on the `fd177fd` outputs)

| File | Revision 2b |
|---|---|
| `spec/aix-isa-v0.1.md` | **unchanged** (`8511158d…`, asserted) |
| `isa_semantics.json` | blob `34324811554ba977326f122b44f7af3f4f08685c`, SHA-256 `4b1e1ebd074a742f73c3ccefe6bf90364f8382bd17d916034a903264d6d9948e`. Changes: XP-5 note and title; GR-4 statement |
| `tests/test_s1c_semantics.py` | blob `869986aec2e372fa1d90dfdbfb7e699159852c57`, SHA-256 `3700fd2d…3112`. Change: one line, `c["basis"]` → `c.get("basis")` |
| `tests/test_s1c_spec_consistency.py` | **unchanged** (`d4f54e56…`, asserted) |
| `ev4r.sh` | the semantics and test pins updated to the 2b blobs |

**New static step (R2b-5).**
- **What it checks.** Before writing anything, the script evaluates a data-only replica of every assertion of the two
  E16 semantics tests and of the changed S1-c assertion, against the produced JSON and the predicted export. This
  closes the defect class of ERV16-R2-1, string literals checked against the data. It also checks that no
  `"default": "set"` remains, that no XP node holds a value, and that every established node has a basis.
- **Runs.** It was dry-run once on a scratch copy outside the repository, then run once in the worktree.
- **Nothing else ran.** No test, export or `make` target.
- **What it is not.** It is an author check, not evidence.

**Static test count:** still **170**.

### 8.3 Preregistration (replaces §7.5's expected values; rules unchanged)

The chain, the execution rule and the stop rule of §7.5 apply unchanged:
- separate invocations, with explicit exit handling;
- no dependent check is launched after a failure.

| # | Expected |
|---|---|
| EV-1R | exit 0. Only the draft export changes, from `ee319432…db21` to **`d4cb82d4d4b131f448924b7a2368e7fb1b60bd031b4152033a13ff1b70228b8f`** |
| EV-2R | exit 0; last line `^170 passed in [0-9.]+s$` |
| EV-3R | `make check-gen` exit 0 |
| EV-4R | `bash docs/isa-s1/e16/ev4r.sh <C2, literal>`: 48 PASS, `EV-4R: PASS`, exit 0 (pins: semantics `34324811`, test `869986ae`) |

### 8.4 Revision-2b delta review (non-author, static; on `3bd837a`): gate yes

The reviewer re-implemented every assertion of the affected tests from the test text, against the 2b data, and found
that all pass. Its other results:
- **Expected count:** 170.
- **The diff:** limited to the XP-5 note and title, GR-4 and one test line.
- **GR-4:** restates §6.3 and states nothing for `dst ≠ src`.
- **No established `set`:** none remains.
- **EV-1R hash:** `d4cb82d4…8b8f`, recomputed independently.
- **`ev4r.sh`:** the pins match.
- **Reproduction:** the apply script reproduces both files byte for byte.
- **Revision-1 evidence:** preserved, with an empty diff under `validation/`.

| ID | Severity | Finding | Disposition |
|---|---|---|---|
| ERV16-R2b-1 | info | the §7 file table and §7.5's expected values are superseded only by §8.3 | **noted here:** §7's revision-2 blobs and expected values (`c17cb213`, `dacc2112`, `2ee756c7`) are superseded by §8.2 and §8.3 |
| ERV16-R2b-2 | info | the two extra R2-1 assertions were accepted by the reviewer, not approved by the owner | worded so in §7.2 |

**This commit is `C2`, the reviewed candidate for EV-1R to EV-4R.**
