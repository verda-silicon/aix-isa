# ISA review package — erratum E8 and the compiler-independent contract

Erratum **E8 is accepted and applied**: the normative text is `spec/aix-isa-v0.1.md`, specification
revision **v0.1.0-E8**. The pre-E8 specification is commit `773075f` (revision v0.1.0). No instruction,
opcode, token edge, encoding or version identifier changed. Acceptance of the contract is not evidence
of implementation conformance.

| Document | Content |
|---|---|
| [`E8-decision-record.md`](E8-decision-record.md) | dispositions D1-D5, amendments made on acceptance, compatibility, open implementation obligations |
| [`E8-owner-handoffs.md`](E8-owner-handoffs.md) | compiler, RTL and simulator handoffs; `UNORDERED_DRAM_ACCESS` requirements; config-C impact-assessment requirements |
| [`E8-dram-memory-ordering-proposed.md`](E8-dram-memory-ordering-proposed.md) | the proposal as reviewed at `dde0d79` (history) |
| [`isa-abstraction-assessment.md`](isa-abstraction-assessment.md) | accepted within its static scope: influence classification, contract inventory, lowering gaps G-1 to G-10 |

Everything here is documentation and static source reading. Nothing in another repository was executed
or written. Pinned revisions: `aix-compiler` `a1e8172` (remediation `03fd05c`, integration `0722bf5`,
M0 `0855df0`); `aix-rtl` `462245c`; `tcta` `701d777`; `aix-sim` `b35d2e6`; `aix-arch` `5d70257`.
