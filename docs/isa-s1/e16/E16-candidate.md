# E16 candidate (E-S1D9, the S1-D9 tile-state package): record and preregistration

**Status: candidate revision 1.** Awaiting its non-author static review. Not validated, not merged.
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
| M-1 | **17 destination facts** → `established`, `clear`, basis §6.3, E16, `applies_when` ACC (the `VFILL` precedent, E12). These are 16 operand facts (§1 of `consumer-applicability.md`) and the `VCVT dst` case `dst ∈ ACC`. The `VCVT dst` case `inplace = true` → `set` is unchanged |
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
- The `VCVT dst` case `inplace = true` → `set` holds for any `inplace = true`, including the OQ-2 form `dst ≠ src`. It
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
| PA-1 | `VROWMAX`/`VROWSUM` `dst` 2-D VEC, row r at `(r, 0)`, region `(64, 1)`; `vec` of `VSUB`/`VMUL`/`VADD`/`VMAX`/`VSCALE_ACC` a per-row vector read at `(r, 0)`; an in-place per-row operand of `VSUB`/`VMUL`/`VADD`/`VMAX`/`VEXP2`/`VRCP` operated at `(r, 0)` | §6.6 bullets 1, 2 (full `src` → per-row vector of T_M = 64 rows) and 4; §2.1 definitions (`(M, 1)`; `vec[r]` is `(r, 0)`); §2.1 item 1 (valid region `(64, 1)` kept), with §5.3's elementwise semantics ("row-broadcast elementwise"; `VMAX` "for each element"; SFU "each element of the valid region", E10) | **retire** (fully covered) |
| PA-2 (a), (b) | full-tile closure of `VMUL`, `VSUB`, `VADD`, `VMAX`, `VEXP2`, `VRCP`, `VSCALE_ACC` (`wide = 0`) and in-place `VCVT`; `VCOPY` copies the region | §2.1 items 1 and 2 (a superset of the list), same condition ("full or per-row vectors") | **retire** |
| PA-2 (c) | `MMA.T` (`a` in INP, non-accumulating) and `MMA` (`a` in ACC `P-ready`, non-accumulating or accumulating onto a full `acc`) leave `acc` full | §2.1 item 4 (`row0 = 0`, `wide = 0`, `a` and `b` full, `acc` full if accumulating; `MMA.T` with T_K = T_N) | **retire** |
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
