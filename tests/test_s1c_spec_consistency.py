"""ISA-S1 S1-D3: the hand-written normative tables of the specification agree with the declarative records.

The specification text is never generated or rewritten. Each check parses one table and compares it. A
difference is either a failure or one of the explicitly recorded gaps below, so any new difference is caught.
"""
import os
import re

import pytest

from aix_isa import semantics as M
from aix_isa import source as S

SPEC = open(os.path.join(os.path.dirname(__file__), "..", "spec", "aix-isa-v0.1.md"), encoding="utf-8").read()
ENC = S.load_encoding_source()
SEM = M.load_semantics_source()
SUMMARY = M.access_summary(SEM)
SPS = ENC["scratchpads"]
QUEUES = ENC["queues"]

# Recorded gaps: the summary table claims more than the established per-opcode domains support. No VEC
# instruction has an established operand domain that reads STATE (VGATE acc is open item OD-1).
KNOWN_TABLE_BROADER = {("VEC", "STATE", "read")}


def _section(title_prefix: str) -> str:
    i = SPEC.index(title_prefix)
    j = SPEC.index("\n## ", i + 1)
    return SPEC[i:j]


def _table_rows(text: str, header_start: str):
    lines = text[text.index(header_start):].splitlines()
    rows = []
    for ln in lines[2:]:
        if not ln.startswith("|"):
            break
        rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
    return rows


def _names(cell: str, vocab) -> set:
    cell = re.sub(r"`[^`]*`", "", cell)
    cell = re.sub(r"\([^)]*\)", "", cell)
    return {w for w in re.findall(r"[A-Z]+", cell) if w in vocab}


def test_opcode_table_of_section_12():
    rows = _table_rows(_section("## 12."), "| opcode | # |")
    seen = {}
    for r in rows:
        names = re.findall(r"`([^`]+)`", r[0])
        nums = [int(x) for x in re.findall(r"\d+", r[1])]
        assert len(names) == len(nums), r
        seen.update(zip(names, nums))
    assert seen == {o["op"]: i for i, o in enumerate(ENC["opcodes"])}


def test_token_edges_of_section_8_1():
    rows = _table_rows(_section("## 8."), "| Edge | Meaning |")
    edges = set()
    for r in rows:
        for a, b in re.findall(r"([A-Z]+) → ([A-Z]+)", r[0]):
            edges.add((a, b))
    assert edges == {tuple(e) for e in ENC["edges"]}


def test_code_lists_of_section_12():
    sec = _section("## 12.")
    dt = re.search(r"`u8 dtype` \(([^)]*)\)", sec).group(1)
    assert [n for n, _ in sorted(re.findall(r"`([^`]+)` (\d+)", dt), key=lambda x: int(x[1]))] == ENC["dtypes"]
    q = re.search(r"\[127:125\] queue \(([^)]*)\)", sec).group(1)
    assert [n for n, _ in sorted(re.findall(r"([A-Z]+) (\d+)", q), key=lambda x: int(x[1]))] == QUEUES
    t = re.search(r"`\[15:12\]` scratchpad \(([^)]*)\)", sec).group(1)
    assert [n for n, _ in sorted(re.findall(r"([A-Z]+) (\d+)", t), key=lambda x: int(x[1]))] == SPS


def _compare(table: set):
    derived = {(q, sp, k) for q, v in SUMMARY.items() for k, key in (("read", "reads"), ("write", "writes")) for sp in v[key]}
    contradictions = derived - table             # an established domain the summary table denies
    broader = table - derived                    # the table claims more than established domains support
    return contradictions, broader


def test_queue_table_of_section_1_against_the_derived_summary():
    rows = _table_rows(_section("## 1."), "| Queue | Executes |")
    table = set()
    for r in rows:
        q = r[0]
        table |= {(q, sp, "read") for sp in _names(r[2], SPS)}
        table |= {(q, sp, "write") for sp in _names(r[3], SPS)}
    contradictions, broader = _compare(table)
    assert contradictions == set()
    assert broader == KNOWN_TABLE_BROADER


def test_scratchpad_table_of_section_2_2_against_the_derived_summary():
    rows = _table_rows(_section("## 2."), "| Name | Element type |")
    table = set()
    for r in rows:
        sp = r[0]
        table |= {(q, sp, "write") for q in _names(r[4], QUEUES)}
        table |= {(q, sp, "read") for q in _names(r[5], QUEUES)}
    contradictions, broader = _compare(table)
    assert contradictions == set()
    assert broader == KNOWN_TABLE_BROADER


def test_qualifier_destinations_of_section_4():
    rows = _table_rows(_section("## 4."), "| Qualifier | DRAM layout |")
    table = {re.search(r"`([^`]+)`", r[0]).group(1): _names(r[3], SPS) for r in rows}
    meta = {k: set(v["scratchpads"]) for k, v in SEM["qualifier_destinations"]["load"].items()}
    assert table == meta


@pytest.mark.parametrize("op", ["VNEG", "VFILL"])
def test_e9_rows_for_vneg_and_vfill_exist_in_section_5_3(op):
    assert f"| `{op} " in _section("### 5.3")


def test_vfill_is_specified_by_e12_in_both_places():                            # TC-3 (migration, MG-E12-1, MG-E12-2)
    s53 = _section("### 5.3")
    assert "| `VFILL dst, imm, rows_valid, cols_valid` (E12) |" in s53 and "**`VFILL` (erratum E12).**" in s53
    rec = SEM["instructions"]["VFILL"]
    assert rec["completeness"] == "partial" and "E12" in rec["basis"]


def test_specification_revision_matches_the_specification():                    # SCR-29 (RVF-29, SC-5)
    revs = re.findall(r"^Specification revision: \*\*(v[0-9]+\.[0-9]+\.[0-9]+-E[0-9]+)\*\*", SPEC, re.M)
    assert revs and revs[-1] == SEM["specification_revision"]


def test_e14_fault_latching_is_stated_in_section_10():                           # E14 (E-RR; G-1b, RRH-1)
    s10 = _section("## 10.")
    for h in ("### 10.1 Scope (erratum E14)", "### 10.2 Fault latching and recovery (erratum E14)",
              "### 10.3 Core state after reset (erratum E14)", "### 10.4 Recovery boundary (erratum E14)",
              "### 10.5 Outside the ISA (erratum E14)"):
        assert h in s10, h
    assert "`TOKEN_LEAK` and `TOKEN_TIMEOUT` included" in s10
    assert "remains readable and unchanged until reset" in s10                                  # item 1
    assert ("the front end starts no fetch, no instruction is dispatched (§8.6.1), no control instruction (§1) is "
            "executed, no work instruction issues, no `PUSH` publishes its token or retires, no `POP` consumes a token "
            "or retires, and no `FINISH` succeeds") in s10                                          # item 2 (G-1b; EHW-1)
    assert ("A *fetch* is the front end's read of a word of the instruction stream; it starts when the front end "
            "requests that word. A fetch started before the fault may return its word or be abandoned; a word so "
            "returned is not dispatched or executed.") in s10                                       # EHW-2
    assert "not the return of a fetch started before the fault, not `start`" in s10                # EHW-3
    assert "Nothing but reset ends this state" in s10
    assert "not any change of an internal counter (its expiry, clearing, reload or wrap)" in s10 and "not `start`" in s10
    assert "may complete or be abandoned (§10.4); that is not issue and does not end the stop" in s10
    assert "How an implementation holds the stop is not specified." in s10
    assert ("has no effect: no fetch is started; no dispatch, front-end execution, issue, publication, consumption or "
            "retirement occurs; and the status word is unchanged.") in s10                          # item 4 (EHW-4)
    assert "No fetch starts and no instruction issues after the fault (§10.2)." in s10             # EHW-5
    assert ("including internal activity of an instruction that had completed, and no word returned by a fetch "
            "started before it, is observable in the core's architectural state") in s10           # EHW-6
    assert "The recovery boundary is a property of the core only." in s10
    assert "§10 states the core's architectural state only" in s10 and "memory-write quiescence" in s10  # RSH-S1..S4


def test_e15_fixed48_accuracy_is_informative_and_e5_is_kept():                     # E15 (W-F1)
    import hashlib
    e5 = [l for l in SPEC.split("\n") if l.startswith("| E5 |")]
    assert len(e5) == 1 and hashlib.sha256(e5[0].encode("utf-8")).hexdigest() == (
        "607b7aa58e373f35f938a4911e634d04dddf93ea9b3d469357a41b95f9aca01e")             # E5 record unchanged
    s9 = _section("## 9.")
    assert "- *`fixed48` accuracy (informative; erratum E15).* This bullet states no requirement and changes no result" in s9
    assert "It supersedes the accuracy sentence of E5" in s9
    for term in ("S be the exact dot product", "S̃ be the pre-conversion `fixed48` sum",
                 "y = RNE₃₂(S̃) be the final rounded binary32 result", "E1's `f32` result."):
        assert term in s9, term
    assert "In general |S̃ − S| ≤ (2^-15 + 2^-18) · A* · B*. This bounds S̃, not y." in s9
    assert "|y − S̃| ≤ 2^-150 when |S̃| < 2^-126 (subnormal range)" in s9
    assert "If |S̃| ≥ 2^128 − 2^103, y is ±∞ (E5) and no bound applies." in s9
    assert "No bound of the `fixed48` result relative to E1's binary32 sequential sums is stated." in s9
    assert "Both sources are in tcta at commit `701d777`" in s9                         # WRV-1
    assert "reports errors measured against E1's sequential binary32 sums" in s9
    assert "which does not compute these figures" in s9
    assert "Against the float64 product of the BF16 operands it asserts" in s9           # WRV-2
    assert "Against E1's sequential sums it asserts a maximum error no larger than E1's" in s9
    assert "These figures hold for those data only." in s9
    assert "This specification does not establish that claim." in s9
    assert "has no traceable content" not in SPEC
    assert "bounded by `2^-23 · 128" not in s9                                         # the superseded statement
    assert SPEC.count("bounded by `2^-23 · 128 · max|A row| · max|B col|` in general") == 2   # E5 record + E15 quote
    assert "| E15 | " in SPEC and "It is **superseded**." in SPEC


def test_e16_tile_state_is_stated_and_e14_e15_are_kept():                       # E16 (E-S1D9; ES-1 to ES-4)
    import hashlib
    a = SPEC.index("### 10.1 Scope (erratum E14)")
    assert hashlib.sha256(SPEC[a:SPEC.index("\n---", a)].encode("utf-8")).hexdigest() == (
        "f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987")             # E14 span unchanged (H-4)
    assert "- *`fixed48` accuracy (informative; erratum E15).*" in _section("## 9.")      # E15 kept
    s2 = _section("## 2.")
    assert "*Full tile; per-row vector (erratum E16).*" in s2
    assert "*Valid regions for full tiles and per-row vectors (erratum E16).* These rules hold where the operands named " \
        "are full or are per-row vectors. Other valid regions remain unspecified (TS-2)." in s2
    s5 = _section("## 5.")
    assert "*`MMA.T` (erratum E16).* When T_K = T_N, `MMA.T acc, a, b, accumulate` computes" in s5
    assert "that of any VEC write into ACC (§6.3, erratum E16). |" in s5 and "TS-1" not in s5      # ES-4
    s6 = _section("## 6.")
    assert "*P-ready transitions (erratum E16).*" in s6 and "### 6.6 Per-row results (erratum E16)" in s6
    assert "**Exception (A-K1).** An instruction to which the paragraph" in s6
    assert "After the fault and until reset, the `P-ready` attribute of every tile is not specified, as the contents " \
        "are not (§8.6.5); after reset, §10.3 (c) applies." in s6                                     # ES-1
    assert "except that after reset no tile is `P-ready` (§10.3 (c), E14)." in s6                    # ES-2
    assert "**What a conformant program can rely on.**" in s6
    assert "and not specified after a fault until reset (§10.3 (c))." in SPEC                       # ES-3
    assert "| E16 | " in SPEC and "New errata start at E18." in SPEC and SPEC.count("E-S1D9") == 2   # E17: numbering


def test_e17_zero_offset_addressing_is_stated_and_bounded():                     # E17 (G-4 step 1; ES17-1 to ES17-4)
    s6 = _section("## 6.")
    assert "### 6.7 `LOAD.2D` and `STORE.2D` with zero offsets (erratum E17)" in s6
    assert "`address(i, j) = base + i · stride[0] + j · e`" in s6
    for frag in ("It is a defined subset, not a partition", "`region.stride[1] = e`;",
                 "1 ≤ `rows_valid` ≤ `region.shape[0]` and 1 ≤ `cols_valid` ≤ `region.shape[1]`;",
                 "for `STORE.2D`: `wide = 0` and `region.stride[0] ≥ cols_valid · e`.",
                 "for `STORE.2D`, `f32` from ACC or from a 2-D VEC tile of FP32 elements, and `i32` from a 2-D VEC tile",
                 "a qualifier and tile-operand pair not listed in item 1, whose conversion this section does not address",
                 "This section adds no requirement and removes none",
                 "**Accessed bytes (§8.6.4).** The accessed bytes of an instance in the subset are exactly the union",
                 "(a block-scaled form with a nonzero `col0` stays unspecified)",
                 "(an access beyond `region.shape` stays unspecified, §8.6.4)",
                 "it adds no fault, grants no permission and supplies no footprint", "`LOAD.3D`;",
                 "must not claim ISA-defined addressing, a sound footprint or ISA conformance"):
        assert frag in s6, frag
    s5 = _section("## 5.")
    assert "Erratum E17 states the addressing of a defined zero-offset subset of `LOAD.2D` (§6.7); it states nothing " \
        "for `LOAD.3D`." in s5
    assert "except for the defined zero-offset subset of §6.7 (erratum E17)." in s5
    assert "Erratum E17 defines the accessed bytes of a zero-offset subset of `LOAD.2D` and `STORE.2D` (§6.7)" in \
        _section("## 8.")
    assert "| E17 | 2026-12-20 |" in SPEC and "E17 defines v0.1.0-E17. New errata start at E18." in SPEC
    assert "Specification revision: **v0.1.0-E17** (2026-12-20)" in SPEC
