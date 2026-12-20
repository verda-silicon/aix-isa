# NF-2: an RTL finding against the E10 SFU guarantee (`VSIGMOID`)

**Status:** recorded by the ISA owner on the owner's direction (WP21 item 3, 2026-12-20). **The E10 guarantee is not
weakened.** No erratum, no specification change and no ISA-side action. Repair, qualification and the evidence
belong to the RTL owner.

## 1. Source (read only, `aix-rtl`)

- `origin/rtl-e8/nf1-rcp-subnormal` `097d5db`, `docs/rtl-e8/nf1/nf1-disposition.md` §3 ("New finding NF-2 (not caused
  by FX-NF1, not fixed)").
- `rtl-e8/closure` `3cad03a`, `docs/rtl-e8/continuation-e14-release.md` (NF-1 section).

## 2. The finding, as the RTL owner reports it

- **Inputs:** BF16 x = −89.0, −89.5, −90.0, −90.5 and −91.0 (`c2b20000` to `c2b60000`).
- **Observed result:** on FINAL and NB-1, `VSIGMOID` returns +0.
- **Error:** the reference values are subnormal, so +0 is 24, 15, 9, 5 and 3 ulp from them.
- **Stated cause:** t = −x·log₂e ≥ 128, so `f_exp2` returns +∞ (`sfu.sv` l. 97). Then w = +∞ and 1/w = +0.
- **Relation to NF-1:** independent of the NF-1 repair (FX-NF1).

## 3. Applicable ISA clauses (main `46b8cee`, §9 *SFU (erratum E10)*; unchanged since `6371210`)

| Clause | Application to these inputs |
|---|---|
| *BF16 input domain* | Each x is a finite BF16 value, so each is in the domain. |
| *`VEXP2` cutoff* | The cutoff "belongs to `VEXP2` only: `VRCP`, `VLOG2` and `VSIGMOID` have no cutoff." The internal exp2 of a `VSIGMOID` implementation is not the `VEXP2` instruction, so its saturation is not a cutoff. |
| *Reference value* | ref(x) = 1/(1+e^(−x)) rounded to BF16 (RNE, binary32 exponent range). It is finite and non-zero for every x listed. |
| *Unit* | \|ref\| < 2⁻¹²⁶, so ulp = 2⁻¹³³. |
| *Guarantee* | \|bf16(y) − ref(x)\| ≤ 2·ulp(ref(x)) applies. y = +0 gives \|ref\|/2⁻¹³³ ulp, which is more than 2 at each listed x. |
| *Not covered* | "`VLOG2` and `VSIGMOID` beyond the guarantee": the guarantee itself is not excluded. |

**Independent arithmetic check by the ISA owner.** This is double-precision arithmetic on the clause above, not RTL
evidence.

| x | ref(x) in units of 2⁻¹³³ | +0 meets the bound? | t = −x·log₂e |
|---|---|---|---|
| −88.5 | 40 | no, but the stated cause does not reach this input (t < 128) | 127.68 |
| −89.0 | 24 | **no** | 128.40 |
| −89.5 | 15 | **no** | 129.12 |
| −90.0 | 9 | **no** | 129.84 |
| −90.5 | 5 | **no** | 130.56 |
| −91.0 | 3 | **no** | 131.29 |
| −91.5 | 2 | yes (2 ulp) | 132.01 |

The magnitudes agree with the RTL record. Between −89 and −91 the BF16 spacing is 0.5, so the five listed inputs are
every BF16 input in the stated cause's range that +0 would fail.

## 4. Disposition

- **Classification:** an observed RTL non-conformance with E10's existing guarantee. It is not an ISA defect, an
  ambiguity or a contradiction.
- **The guarantee stands.** No `VSIGMOID` cutoff, exclusion or tolerance is added. An implementation may not return +0
  for these inputs.
- **Repair, re-test and qualification:** the RTL owner's, under their own allocation. Nothing here claims any RTL
  result, and no RTL configuration other than the one reported is assessed.
- **Not decided here:**
  - RQ-NF1-S (the profile at x_r) stays the RTL and profile owners' question.
  - The three open `fixed48` questions are separate and unchanged (`fixed48-window-ruling.md`): FW-N1 (truncation of
    negative values), FW-N2 (the sign of a zero result) and FW-N3 (the block that sets the exponent window).
- **The accepted E5 ruling is unchanged:**
  - the 48-bit width applies to each per-level accumulator;
  - the combined value may need 57 bits and is not limited to 48 bits;
  - it is an interpretation, not RTL qualification.

Sent to the RTL owner as handoff R-12 (`../owner-handoffs.md`).
