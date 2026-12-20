"""E-RR candidate application, revision 3 (erratum E14; revision 2 answered review ERV-1 to ERV-9; revision 3 applies
aix-arch docs/165 (r7, a8524d3b) EHW-1 to EHW-6 to the submitted section 10 span, and their consequential edits): exact edits on main 01f24a3 (v0.1.0-E13). Run once from the root.

Fail closed: every replaced text must occur exactly once and every input must have its expected SHA-256. Writes the
specification, isa_semantics.json (specification_revision only) and the two test files. Imports nothing from aix_isa.
The draft export is NOT regenerated here (that is VB-1 of the separate validation request).
"""
import hashlib
import json

BASE = {
    "spec/aix-isa-v0.1.md": "944d8effbafdcddced1c971f349410af3c8951f6ce8b54ef31cde24461550eb3",
    "python/aix_isa/data/isa_semantics.json": "87ae68f9444651b237015298e60dfba0246aef912990dc2f747672138a6c9ae5",
    "tests/test_s1c_semantics.py": "421bf3d11e3804f8d6f4e62746cd7034aaf8b25b56f3bec397a7cdbed7c9b02d",
    "tests/test_s1c_spec_consistency.py": "08ced84f2742245211faba4412a94408220e3ce4fe7557c97e1a027cb330e99a",
}
DATE = "2026-12-20"  # ERV-6: the UTC date of the application commit; reset (and re-reviewed) if applied later


def read(p):
    b = open(p, "rb").read()
    if BASE[p] is not None:
        assert hashlib.sha256(b).hexdigest() == BASE[p], p
    return b.decode("utf-8")


def rep(text, old, new, what):
    assert text.count(old) == 1, (what, text.count(old))
    return text.replace(old, new)


# ------------------------------------------------------------------ specification
p = "spec/aix-isa-v0.1.md"
s = read(p)
E13_LINE = ("Specification revision: **v0.1.0-E13** (2026-12-19): erratum E13 (ordering of conflicting cross-queue tile "
            "writes; tile access classification for ordering) applied on top of v0.1.0-E12 (§8.2, §8.4). Revision "
            "v0.1.0-E12 is the specification at commit `ec0aca6` and keeps its meaning. E13 changes no instruction, "
            "opcode, field, token edge, fault code or binary encoding.\n")
s = rep(s, E13_LINE, E13_LINE + "\n" +
        f"Specification revision: **v0.1.0-E14** ({DATE}): erratum E14 (fault latching, reset and the core recovery "
        "boundary; formerly E-RR) applied on top of v0.1.0-E13 (§10; new §10.1 to §10.5). Revision v0.1.0-E13 is the "
        "specification at commit `01f24a3` and keeps its meaning. E14 changes no instruction, opcode, field, token "
        "edge, fault code, status-word field or binary encoding.\n", "revision line")

s = rep(s, "Hardware faults stop all queues; the host reads status and resets. The state of DRAM after a fault is "
           "described in §8.6.5.",
        "Hardware faults stop all queues; the host reads status and resets (§10.1 to §10.4, erratum E14). The state of "
        "DRAM after a fault is described in §8.6.5.", "§10 stop sentence")

UNORD = ("`UNORDERED_DRAM_ACCESS` (§8.4) is a simulator and verifier diagnostic identifier, not a fault code: it has no "
         "status-word encoding and is not in the table above.\n")
S10 = """
### 10.1 Scope (erratum E14)

§10.2 to §10.4 apply to every hardware fault code of §10, `TOKEN_LEAK` and `TOKEN_TIMEOUT` included. They do not apply to the simulator-only codes (`UNTOKENED_READ`, `UNTOKENED_WRITE`, `VALID_MISMATCH`, `ACC_NOT_CONVERTED`), to `UNORDERED_DRAM_ACCESS` or any other checker diagnostic, or to the verdicts of a debug checker.

### 10.2 Fault latching and recovery (erratum E14)

1. *Latched status.* After a hardware fault, the status word that identifies it remains readable and unchanged until reset. If several faults become visible in the same cycle, one of them is reported; which one is implementation-defined but deterministic for a given implementation and configuration.
2. *Latched stop.* From the fault until reset, the core stays stopped: no instruction is fetched or dispatched (§8.6.1), no control instruction (§1) is executed, no work instruction issues, no `PUSH` publishes its token or retires, no `POP` consumes a token or retires, and no `FINISH` succeeds. Nothing but reset ends this state: not the passage of time, not any change of an internal counter (its expiry, clearing, reload or wrap), not the completion of an instruction issued before the fault, not `start`, and not a read of the status word. An instruction issued before the fault may complete or be abandoned (§10.4); that is not issue and does not end the stop. How an implementation holds the stop is not specified.
3. *Reset is the only recovery.* v0.1 defines no other recovery or acknowledge operation. A program is not resumed after a fault. It may be started again from its beginning after reset.
4. *`start` after a fault.* A `start` after a hardware fault and before reset has no effect: no fetch, dispatch, front-end execution, issue, publication, consumption or retirement occurs, and the status word is unchanged.

### 10.3 Core state after reset (erratum E14)

When reset has completed:
- (a) the control state is initial: the front end, the queues and the units hold no instruction and no pending work, and the status word reports no fault and no completion;
- (b) every queue and every token FIFO is empty; no token, queue entry or completion from before reset is observable;
- (c) every tile's valid region is empty, and no tile is `P-ready`;
- (d) scratchpad element values, the descriptor table and the registers `R0` to `R15` are unspecified: neither guaranteed preserved nor guaranteed cleared. This is not a confidentiality property;
- (e) reset does not change DRAM: stores that completed before the fault remain, bytes an incomplete store may have modified remain unspecified (§8.6.5), and nothing is rolled back.

### 10.4 Recovery boundary (erratum E14)

The completion of reset is the recovery boundary of the core. An instruction issued before a fault may complete or be abandoned; which is implementation-defined. No instruction issues after the fault (§10.2). After the recovery boundary, no effect of any instruction issued before it, including internal activity of an instruction that had completed, is observable in the core's architectural state: tiles and their attributes, tokens, queues, completions, registers and the status word, or in any result a later instruction computes from that state. The recovery boundary is a property of the core only. It does not state that DRAM writes the earlier program issued have completed or will never be performed (§10.5).

### 10.5 Outside the ISA (erratum E14)

§10 states the core's architectural state only. It does not establish, and an implementation's conformance to §10 does not imply:
- **memory-write quiescence:** that every DRAM write of a faulted program has completed, or will never be performed, before a later program's first DRAM access;
- **system resource release:** the release, reauthorization or scrubbing of any DRAM buffer, translation mapping, DMA channel share or other core's resource, or the meaning of a faulted program's output buffers;
- **host and system coherence:** any ordering or visibility with respect to the host, other cores or the system (§8.6.6);
- **reinitialization:** the host's writing of the stream, the descriptor table and the registers a program uses before `start`.

These are obligations of the system and host outside ISA v0.1. A later program on the same core observes an earlier program's stores only as §8.6.6 states, which requires a successful `FINISH`.
"""
# Revision 3: aix-arch docs/165 section 2.2, EHW-1 to EHW-6, applied in order to the submitted span, exactly as written.
EHW = [
    ("no instruction is fetched or dispatched (",
     "the front end starts no fetch, no instruction is dispatched ("),
    ("and no `FINISH` succeeds. Nothing but reset",
     "and no `FINISH` succeeds. A *fetch* is the front end's read of a word of the instruction stream; it starts when "
     "the front end requests that word. A fetch started before the fault may return its word or be abandoned; a word "
     "so returned is not dispatched or executed. Nothing but reset"),
    ("not the completion of an instruction issued before the fault, not `start`",
     "not the completion of an instruction issued before the fault, not the return of a fetch started before the fault, "
     "not `start`"),
    ("has no effect: no fetch, dispatch, front-end execution, issue, publication, consumption or retirement occurs, and "
     "the status word is unchanged.",
     "has no effect: no fetch is started; no dispatch, front-end execution, issue, publication, consumption or "
     "retirement occurs; and the status word is unchanged."),
    ("No instruction issues after the fault (",
     "No fetch starts and no instruction issues after the fault ("),
    ("including internal activity of an instruction that had completed, is observable",
     "including internal activity of an instruction that had completed, and no word returned by a fetch started before "
     "it, is observable"),
]
for k, (old, new) in enumerate(EHW, 1):
    S10 = rep(S10, old, new, f"EHW-{k}")
s = rep(s, UNORD, UNORD + S10, "§10.1-§10.5 insertion")
_a = s.index("### 10.1 Scope (erratum E14)")
_span = s[_a:s.index("\n---", _a)].encode("utf-8")
assert len(_span) == 4808 and hashlib.sha256(_span).hexdigest() == (
    "f8949df24849c92f9e2aa0ec881b84877f5f20aa93382925cd9cb38f25214987"), ("EHR-7 span", len(_span))

s = rep(s, "E13 defines v0.1.0-E13. New errata start at E14.",
        "E13 defines v0.1.0-E13, E14 defines v0.1.0-E14. New errata start at E15.", "numbering note")

i = s.index("| E13 | 2026-12-19 |")
j = s.index("\n", i)
ROW = (f"| E14 | {DATE} | semantic clarification of the host protocol (§10; new §10.1 to §10.5). No instruction, "
       "opcode, field, token edge, fault code, status-word field or encoding change | Formerly E-RR. For every hardware "
       "fault code (`TOKEN_TIMEOUT` and `TOKEN_LEAK` included), the status word and the stop are latched until reset: "
       "from the fault the front end starts no fetch, no instruction is dispatched, no control instruction is executed, "
       "no work instruction issues, no `PUSH` publishes or `POP` consumes a token, no `PUSH`/`POP` retires and no "
       "`FINISH` succeeds, and nothing else (time, any change of an internal counter, completion of pre-fault work, the "
       "return of a pre-fault fetch, `start`, status reads) ends the stop; a fetch is the front end's read of a stream "
       "word and starts at its request; a fetch started before the fault may return its word or be abandoned, and the "
       "word is not dispatched or executed; work issued before the fault may complete or be abandoned; how the stop is held is not "
       "specified. If several faults are visible at once, one is reported by a deterministic implementation-defined "
       "choice. `start` after a fault has no effect. Reset is the only recovery; a program is restarted, never "
       "resumed. After reset the core's control state is initial, queues and token FIFOs are empty, every valid "
       "region is empty and no tile is `P-ready`; scratchpad data, descriptors and registers are unspecified; DRAM is "
       "unchanged and nothing is rolled back. Pre-reset work may complete or be abandoned, but none of its effects is "
       "observable in core-local architectural state after reset, nor is any word returned by a pre-reset fetch. Memory-write quiescence, system resource release, "
       "host coherence and reinitialization remain outside the ISA. Raised by the RTL owner (SR-4, SR-5, R-2, R-4); "
       "architecture decisions `aix-arch` docs/150, docs/153, docs/157 ERN-6, docs/161 RRH-1 to RRH-4, docs/165 EHR-1 to EHR-9 (EHW-1 to EHW-6 applied). Decision "
       "record: `docs/isa-s1/application/reset-erratum-reconciled.md`; candidate record "
       "`docs/isa-s1/release-prep/E-RR-candidate.md`. |")
s = s[:j + 1] + ROW + "\n" + s[j + 1:]
open(p, "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ metadata: the revision only (H-5)
p = "python/aix_isa/data/isa_semantics.json"
sem = json.loads(read(p))
assert sem["specification_revision"] == "v0.1.0-E13"
sem["specification_revision"] = "v0.1.0-E14"
open(p, "w", encoding="utf-8").write(json.dumps(sem, indent=1, ensure_ascii=False) + "\n")

# ------------------------------------------------------------------ tests
p = "tests/test_s1c_semantics.py"
t = read(p)
t = rep(t, '    assert doc["specification_revision"] == "v0.1.0-E13"                           # TC-1 (migration, MG-V-1)',
        '    assert doc["specification_revision"] == "v0.1.0-E14"                           # E14 (E-RR): revision only', "TC-1")
open(p, "w", encoding="utf-8").write(t)

p = "tests/test_s1c_spec_consistency.py"
t = read(p).rstrip("\n") + '''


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
'''
open(p, "w", encoding="utf-8").write(t)
print("applied")
