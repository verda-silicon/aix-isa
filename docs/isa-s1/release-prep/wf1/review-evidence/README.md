# E15 (W-F1): accounting of the reviewer's exact-arithmetic cases (review evidence, not qualification evidence)

**Scope of this record.**
- It accounts for the "about 108,000 cases" of `../E15-candidate.md` §5 (revision-1 review, Part A).
- It is **separate from the validation ledger** (`../validation/README.md`, WV-1 to WV-4).
- **These cases are not qualification evidence.** They are not a validation class, are not counted with WV-1 to WV-4
  and establish no implementation's conformance. They are one reviewer's check that the informative §9 bullet's
  analytical claims follow from E5's definition.

## 1. Provenance

| Item | Value |
|---|---|
| Who | the non-author reviewer of the E15 (W-F1) candidate, a separate agent that did not write the candidate. The same reviewer later did the revision-2 delta review (`../E15-candidate.md` §6) |
| On what | candidate revision 1, `isa-s1/wf1-e5-correction` `25d8119`, base main `153e077` |
| When | 2026-12-20, between 08:18:55Z and 08:21:26Z (tool-call times in the review transcript); after the revision-1 commit (08:16:24Z) and before revision 2 (08:25:17Z) |
| Where | the reviewer's scratch directory outside the repository (`…/scratchpad/wf1rev/`). Each script was run once with `python3`. No repository code was imported or run |
| Model | `model.py`: the reviewer's own model of E5's `fixed48`, BF16 values and binary32 RNE, written from the specification text in exact rational and integer arithmetic (`fractions.Fraction`). It is not the reference simulator, not `aix_isa` and not RTL |
| Seeds | fixed in each script (`random.seed`: 12345 in `t1.py`, 3 in `t5.py`, 11 in `t6.py`, 7 in `t2.py`) |

The scripts are copied here byte-identical from the scratch directory. These are their SHA-256 values:

| File | SHA-256 |
|---|---|
| `model.py` | `47e452e9451b99141b903fa1947d2041631ad5530f08ef27ae7bfb67acbb7992` |
| `t1.py` | `54efaa042c6407e84c31b866de63511dd0b27bd2b37ce88854ef503d26d4968b` |
| `t2.py` | `4c42bd7b5d6779d99620af31e77c531b678e944062185f18da6f1e3daf770f03` |
| `t3.py` | `36af464dc1a55d5d3cd69af7ca8220aed7074640b830bf635452f0cdde46f5bb` |
| `t4.py` | `b154731da900850ac53e0ca62a687bbc402b502fec1df9d5a3ef41d1e325202b` |
| `t5.py` | `1d4bc467f6fafa38be2cbd9d0f4fb1009aa822fe7508b41044471a172cdd33ca` |
| `t6.py` | `774ce4e7fe9690c30aa48f50d883f32a6a76e819436c2942b6a98347ee929b7e` |

## 2. The cases, by script

The outputs below are as the reviewer's transcript records them. This record did not re-run anything.

| Script | Cases | What each case checks | Output |
|---|---|---|---|
| `t1.py` | **40,000** random cases: K ∈ {1, 2, 3, 7, 16, 64, 127, 128, random}; exponent maxima from 1 to 254; spreads at the truncation thresholds; zero, subnormal and mixed-zero operands | WB-1 (exact when d_A ≤ 15 and d_B ≤ 18; zero operands), WB-2 (truncation bound on S̃), WB-4 (y infinite exactly when |S̃| ≥ 2^128 − 2^103; rounding error within 2^-24·|S̃| in the normal range and 2^-150 below it) and WB-5 (final result) | `cases 40000 exact-cond 19237 inf 5420 wb5 34580 worst WB2 ratio 0.0193 fails 0` |
| `t5.py` | **20,000** tiny-operand cases (3,664 with S̃ in the subnormal range). Also 20,000 checks of the model's binary32 rounding against the platform's, which are model sanity checks, not `fixed48` cases, and are not counted | WB-2, WB-5, and the subnormal rounding bound 2^-150. Also: the overflow threshold rounds to ±∞ | `thr -> inf … -thr -> -inf`; `rne32 vs struct mismatches 0`; `subnormal S~ cases 3664 max err/2^-150 1.0 fails 0` |
| `t6.py` | **48,300** boundary cases: d_A ∈ {0, 15, 16, 22, 23, 24} × d_B ∈ {0, 9, 10, 18, 19, 26, 27}; four pairs of exponent maxima; K ∈ {2, 128} | WB-1 at each boundary; WB-2 and WB-5 | `48300 fails 0`, with the inexact (d_A, d_B) pairs listed. All are outside d_A ≤ 15 and d_B ≤ 18 |
| **Total** | **108,300** `fixed48` cases, 0 failures | | the record's "about 108,000" |

Constructions that are not counted in the total. They support the §16 row's factors and WB-3, not the bounds:
- `t2.py`: the WB-3 construction (0.87505 of WB-2); 896 uniform constructions; 3,000 random no-truncation cases against
  E1; the factor 1.984375 against E1.
- `t3.py` and `t4.py`: constructions with factors 8.06 and 16.0 against E1.

## 3. What these cases do and do not support

- **They support** the reviewer's finding that WB-1, WB-2, WB-4 and WB-5 hold as worded, together with the
  reviewer's proofs (`../E15-candidate.md` §5). The proofs are the argument; the cases are a check of them.
- **They do not support**:
  - any statement about an implementation, including the RTL's bit-exactness;
  - any statement about the reference simulator;
  - any conformance or qualification claim;
  - any bound relative to E1, which the bullet does not state.
- **Their limits:**
  - They test the reviewer's model of E5, so an error shared by the model and the text would not be found.
  - Finite operands only: the NaN and infinity rules of E5 are excluded, as WB-6 excludes them.
  - No mask and no accumulator step.
  - K ≤ 128.
