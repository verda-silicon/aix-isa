# ISA review package — memory ordering and compiler-independent contract

Branch `review/e8-dram-memory-ordering`, from `main` `773075f`. **For review. Nothing here is accepted.**
The normative specification (`spec/`), the data model and encoder (`python/`), the generated views and
the version numbers are unchanged. Documentation and static source reading only: nothing was executed,
built or installed, and no other repository was written.

| Document | Content | Urgency |
|---|---|---|
| [`E8-dram-memory-ordering-proposed.md`](E8-dram-memory-ordering-proposed.md) | the DRAM ordering gap; proposed erratum E8; implementation correspondence; compatibility; conformance tests; decisions D1–D5 | immediate correctness item |
| [`isa-abstraction-assessment.md`](isa-abstraction-assessment.md) | TCTA/TileLang influence classification; machine-independent contract inventory for the compiler M0 assessment; native-MLIR lowering gaps G-1 to G-10; follow-up priorities | longer term; does not gate E8 |

Pinned revisions: `aix-isa` `773075f`; `aix-compiler` `a1e8172` (remediation `03fd05c`, integration
`0722bf5`, M0 `0855df0`); `aix-rtl` `462245c`; `tcta` `701d777`; `aix-sim` `b35d2e6`; `aix-arch`
`5d70257`.

Next step is the owners' review of E8. The specification is to be edited, and this branch merged, only
after that review.
