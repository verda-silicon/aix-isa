# E17 integration record

**Owner decision (2026-12-20):** E17 accepted and its application authorized. It is applied as v0.1.0-E17 by merging
`isa-s1/e17-candidate` into main `38c25e5`.

## 1. Validation acceptance

- EV-1E17 to EV-4E17 are **accepted within their demonstrated scope** (`validation/README.md`): the export as
  predicted, 173 passed, `check-gen` exit 0, and 48 of 48 identity checks.
- **Explicit owner acceptance of one procedural deviation.** EV-4E17 is accepted although it ran concurrently with
  EV-3E17:
  - both passed independently on the same pinned candidate (`C+1` `487d383`);
  - neither consumes the other's output.

  This is an acceptance of this particular deviation only. **It is not a general relaxation of fail-fast sequencing.**
- The original logs and timing records are kept unchanged. No repeat validation was requested or run.

## 2. Owner dispositions

| # | Disposition |
|---|---|
| EQ-2 | **Approved.** §6.7's addressing and accessed-byte definitions apply to positive, in-bounds partial extents of both `LOAD.2D` and `STORE.2D`. This establishes **addresses and byte footprints only**: no previously unresolved instruction-form legality, no tile-state transition, no valid-region effect and no conversion semantics. The other ISA provisions remain controlling |
| EQ-6 | **Exclusions kept:** `LOAD.2D` `f32` into INP/WGT; `STORE.2D` `bf16` from FP32; and other unstated or mismatched conversion pairings. No rounding semantics are introduced under E17 |
| EQ-1, EQ-3, EQ-4, EQ-5 | **Accepted** as reviewed: no alignment requirement imposed or removed; `f8.t` included; the `STORE.2D` row condition `stride[0] ≥ cols_valid · e`; the listed pair restrictions; positive extents; 2-D VEC scope |
| Outside the established subset | D-4 (accesses beyond `region.shape`), D-5 (block-scaled forms with nonzero `col0`), non-unit column strides, `wide` `STORE.2D`, nonzero offsets and `LOAD.3D` |
| G-4 | **Not retired as a whole.** Step 2 stays gated on Architecture's G4-A1 and G4-A2. `LOAD.3D` is a separate question |

## 3. Application checks (before the merge)

| Check | Result |
|---|---|
| Main is current and an ancestor of the candidate | `origin/main` = `38c25e54dd96…`; it is an ancestor of `6efdd85`, and the reviewed `C` `bafc726` is an ancestor of `6efdd85` |
| Files changed between main and the candidate | the spec, `isa_semantics.json`, `tests/test_s1c_semantics.py`, `tests/test_s1c_spec_consistency.py`, `generated/draft/aix_isa_metadata.json`, and `docs/isa-s1/e17/*` only. No code under `python/aix_isa/*.py`, no Makefile, no encoding, no schema, no SV/C views |
| `C` to the merged tree | documentation, logs, and the EV-1E17 draft export only. **The reviewed and validated semantic tree is merged unchanged** |
| Spec | blob `dd488b85305da7abc9ddc84f44a94c800aa04c18`, SHA-256 `c839f68d399ff1c7fb1aa57916c07fac55361e1880b2d84d9bfad8b188b4e9c8`, as pinned by EV-4E17 |
| Metadata | `isa_semantics.json` blob `e384e931b06084dbd441be8c5407f1d80db2594b`; draft export SHA-256 `eff41f487318a4e036f1422adbd69b8f6bfcb7add97a99ee69786f72c0040b50` |
| Tests | `test_s1c_semantics.py` `a73a6b59…`, `test_s1c_spec_consistency.py` `88c80185…` |
| Unchanged | `isa_encoding.json` `aab12627…` (encoding version 1, `ISA_VERSION` 0.1.0), schema 0.2.0 `830dc46b…`, SV `18662498…`, C header `a72301c1…` |
| XP-6 / CP-3 | kept: the zero-offset cases of `dram.bytes` and `extent` stay unresolved [XP-6, G-4]; the rule is the established described constraint `zero-offset-addressing` |

## 4. Recorded editorial correction (not applied)

**ED17-1.** The informative §16 E17 row reads "`STORE.2D`: `f32` from FP32 elements, `i32` from INT32 elements of a
2-D VEC tile". §6.7 item 1 reads "`f32` from ACC or from a 2-D VEC tile of FP32 elements". §6.7 governs.
- Correction for the next maintenance revision: "`f32` from ACC or from FP32 elements of a 2-D VEC tile".
- On the owner's direction, the validated specification bytes are preserved at application, and the row is not
  changed now.

## 5. After application

The PZ-1 recheck against the applied text and the then-current compiler revision, the retirement disposition, and
the Compiler, RTL and Architecture handoffs are recorded on `isa-s1/implementation`:
- `docs/isa-s1/g4/pz1-retirement-check.md`;
- `docs/isa-s1/owner-handoffs.md`.
