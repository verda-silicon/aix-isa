# S1-b follow-up (opened by the owner's CRV-9 decision)

**Status. Open; nothing implemented or authorized.** Opened in `../s1c-review/corrective-acceptance-record.md` §3.
Kept separate from S1-D7 (decoder acceptance of malformed streams) and from the E9-to-E13 metadata migration.

| # | Item | Source | Location | Status |
|---|---|---|---|---|
| SBF-1 | `source.py` structural validation does not cover every structural member the docstring promises: layout members checked for presence only; `extension.opcode`, `absent_u64`, non-string `kind`, `clauses`, `description`, `isa_version` unchecked; no width checks (queues 3 bits, scratchpads 4, qualifier tables 7, `incr_fields` 6, dtypes 8); `flag` fields not checked against `flags` | `s1c-review/review-record.md` RVF-12; corrective review CRV-9 | `python/aix_isa/source.py:81-133` | open |
| SBF-2 | Negative-corpus assertions check only the exception type; `other:error` matches any exception class named `error` | RVF-14 | `tests/test_s1b_baseline.py:62-77` | open |

**Constraints for a later round.** The encoding, the codec, `isa_encoding.json` and the generated SV/C views must stay
byte-identical; tests may only be strengthened; the work needs its own preregistration, non-author review and
budget. The CRV-9 note that `read_export` already maps the exception types to `MetadataError` (corrective
`semantics.py`) is not affected.
