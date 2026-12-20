# E-RR candidate (erratum E14), revision 3: aix-arch docs/165 EHW-1 to EHW-6

Status: candidate revision 3, waiting for its non-author delta review. Not validated, not applied, not merged.
It supersedes the pins of `../E-RR-candidate.md` §2.2, §3 and §4. Everything else in that record stands unless
this file says otherwise.

## 1. Basis and authority

| Item | Pin |
|---|---|
| Architecture H-4 response | `aix-arch` `a8524d3b` (`arch/contract-coordination-r7`), `docs/165` §2: EHR-1 to EHR-9, exact replacement wording EHW-1 to EHW-6 |
| Submitted span | `a568909`, spec blob `2c75ee48`, 4411 bytes, SHA-256 `74e38003…c520` (verified by EHR-1; H-4 not confirmed on it, EHR-5) |
| Approved replacement span | the submitted span with EHW-1 to EHW-6 applied and nothing else: **4808 bytes, SHA-256 `f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987`** (EHR-7) |
| Earlier gate record | `h4-confirmation-request.md` (`42ea399`): H-4 not met at r6. That record stays as it is |

### 1.1 Project-owner H-4 authorization (recorded as given; not an Architecture confirmation)

The project owner directed the following on 2026-12-20, quoted with one elision:

> As project owner, I conditionally authorize H-4 closure on this exact replacement text once: the span hash
> matches; the non-author delta review confirms that precisely the prescribed changes were made; no other
> H-4-controlled normative text changed. … This supersedes the procedural requirement to wait for another
> Architecture round under EHR-7. If the hash differs or the review identifies a semantic discrepancy, stop.

- **What closes H-4.** The project owner's conditional authorization, based on Architecture r7 (`docs/165` EHR-7
  and EHW-1 to EHW-6). **No later Architecture commit confirming H-4 exists. None is cited and none is implied.**
  EHR-7's own procedure (confirmation "in a later round") is superseded by the owner, not fulfilled.
- **Conditions:**
  - **(a)** the span hash matches;
  - **(b)** the non-author delta review confirms that exactly EHW-1 to EHW-6 were made;
  - **(c)** no other H-4-controlled text (10.1, 10.2 items 1 to 4, 10.4) changed.
  
  §3 below shows (a). (b) and (c) are the delta review's (`review-record.md`, revision 3 delta).

## 2. Differences (W-table continuation; all inside H-4's set, all prescribed)

| # | Place | Revision 2 (`a568909`) | Revision 3 | Source |
|---|---|---|---|---|
| W-9 | 10.2 item 2, first sentence | "no instruction is fetched or dispatched (" | "the front end starts no fetch, no instruction is dispatched (" | EHW-1 |
| W-10 | 10.2 item 2, after the first sentence | — | "A *fetch* is the front end's read of a word of the instruction stream; it starts when the front end requests that word. A fetch started before the fault may return its word or be abandoned; a word so returned is not dispatched or executed." | EHW-2 |
| W-11 | 10.2 item 2, end-of-stop list | "…issued before the fault, not `start`" | "…issued before the fault, not the return of a fetch started before the fault, not `start`" | EHW-3 |
| W-12 | 10.2 item 4 | "no fetch, dispatch, front-end execution, issue, publication, consumption or retirement occurs, and the status word is unchanged." | "no fetch is started; no dispatch, front-end execution, issue, publication, consumption or retirement occurs; and the status word is unchanged." | EHW-4 |
| W-13 | 10.4 | "No instruction issues after the fault (" | "No fetch starts and no instruction issues after the fault (" | EHW-5 |
| W-14 | 10.4 boundary | "…an instruction that had completed, is observable" | "…an instruction that had completed, and no word returned by a fetch started before it, is observable" | EHW-6 |

ERV-R2-4 is resolved by W-9: "(§8.6.1)" now follows "dispatched" only, and fetch is defined in item 2 (EHR-3).
10.1, 10.2 items 1 and 3, 10.3 and 10.5 are unchanged.

**Consequential edits outside H-4's set** (EHR-6: ISA owner's):
- **§16 E14 row.**
  - It follows W-9: "the front end starts no fetch, no instruction is dispatched".
  - It adds the fetch definition, the return of a pre-fault fetch to the list of things that do not end the stop, and
    "nor is any word returned by a pre-reset fetch" to the after-reset sentence.
  - It cites `docs/165` EHR-1 to EHR-9.
- **`test_e14_fault_latching_is_stated_in_section_10`:**
  - the item 2 assertion follows W-9, on the full first sentence;
  - the item 4 assertion follows W-12, on the full sentence;
  - new assertions for W-10 (the full definition and return sentences), W-11, W-13 and W-14.
  
  No assertion is removed or shortened. It now has 16 non-heading strings in 15 `assert` statements, against 12 strings in 11 statements before (ERV-R3-4).
- **`vr4.sh`.** The spec and consistency-test pins are re-pinned (§3). The semantics and envelope-test pins are
  unchanged. There are still 39 PASS lines.
- **Unchanged:**
  - `isa_semantics.json` (only `specification_revision`, as before; H-5);
  - `test_s1c_semantics.py`;
  - encoding, codec and the SV/C views;
  - the test count, 166;
  - the VR-1 expected delta.

## 3. Pins (revision 3, by `apply_e_rr.py` revision 3 run once on the `01f24a3` inputs)

| Item | Value |
|---|---|
| §10.1 to §10.5 span | heading once; **4808 bytes, SHA-256 `f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987`**, which matches EHR-7. It is asserted inside the apply script and recomputed separately |
| `spec/aix-isa-v0.1.md` | blob `1fc3bf85bdb09ba93573551a9a4029c2652ef221`, SHA-256 `bccfc180758e70341f7dfb870f0e036afed97564cd112a7c710538d87d3db8c9` |
| `python/aix_isa/data/isa_semantics.json` | blob `b5cf11362c0115301cb334978224ae710aba3d40`, SHA-256 `8502cdc56299949eddc06b1c0e0752e7c8f74cf67438e12011f4a4b3a6f7baf1` (unchanged) |
| `tests/test_s1c_semantics.py` | blob `ed098d40d7896e6e6c26c1bef96e75f5a65d2aff` (unchanged) |
| `tests/test_s1c_spec_consistency.py` | blob `b12c6cdacbe7e3d41dabf5a26dd29cdaf82e5731`, SHA-256 `249e94420574564124218233aa1088c961e11075dcd220200e1de5e941ada555` |

The author ran a static replica, which is not evidence. All 16 string assertions of the new test occur in the §10 text.

## 4. Date and number (static)

- **`DATE = "2026-12-20"`.** The UTC date when revision 3 was generated (2026-12-20T07:5xZ) matches it. If the
  application commit falls on a later UTC date, the §16 row and the revision line change. That changes the spec blob,
  so it needs a delta review before execution. The span SHA excludes those lines.
- **E14** is the next free number: main `01f24a3` reads "New errata start at E14", and E-S1D9 is not applied.

## 5. Validation (VR-1 to VR-4, exactly as `../E-RR-candidate.md` §6)

The reviewed candidate `C` is the commit that records the revision 3 delta review. It is written literally in the
VR-4 command. The validation logs are written outside the repository during the runs and committed afterwards, at
`C+2`.
