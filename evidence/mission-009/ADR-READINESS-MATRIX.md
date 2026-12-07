# MXBC v2 — ADR Readiness Matrix (Mission 009)

This is a readiness assessment, not a finalized ADR or approval to merge PR #11.

| Contract area | Classification | Evidence / required action |
|---|---|---|
| Magic bytes `MXBC`, major/minor exact-match, no v1 fallback | A — Implemented and Verified | Decoder checks magic and exactly version 2.0; v1 fixture rejection exists. |
| 24-byte header, header flags/reserved/total-size checks | A — Implemented and Verified | Decoder checks header size, flags, reserved field and exact total length. |
| Section envelopes, ordering, duplicate/unknown/missing IDs, bounds, trailing bytes | A — Implemented and Verified | Decoder validates increasing IDs, required sections, lengths and exact end offset. |
| 16-byte instruction record, opcode registry, zero flags/reserved/unused operands | A — Implemented and Verified | Decoder checks opcode membership and unused operands; adversarial mutation tests added. |
| Function/block code-range contiguity and block IDs | A — Implemented and Verified | Decoder and CFG verifier validate ranges and block descriptors. |
| Branch targets, terminators, CFG reachability, acyclicity | A — Implemented and Verified | CFG verifier rejects missing targets, malformed terminators, unreachable blocks and cycles. |
| Typed stack, locals, calls, returns and joins | A — Implemented and Verified | Shared typed transfer core; decoder runs CFG semantic verification. |
| Runtime stack, call-depth and instruction budgets | A — Implemented and Verified | Canonical opcode constants are used by CFG and MXBC runtime; local defense tests bypass static verification in controlled cases. |
| SHA-256 integrity computation/check | B — Implemented but Needs Stronger Evidence | Integrity check and mutation rejection exist; complete field-layout and per-region test matrix must be reconciled with the document. |
| Resource-limit matrix for every declared cap | B — Implemented but Needs Stronger Evidence | Several boundaries are tested; every cap-at-limit and one-over case still needs a dedicated test. |
| DEBUG record bounds/order/references | B — Implemented but Needs Stronger Evidence | Basic round-trip, duplicate and function-range checks exist; source span semantics need alignment. |
| Canonical encoding and constant sort order | C — Design Decision / Correction Required | Encoder sorts raw little-endian Int bytes; frozen document specifies ascending signed numeric value. Negative-value ordering needs a normative test and compatible correction. |
| CONSTANTS record layout | C — Contract Mismatch | Document: 16-byte record (type + 7 reserved + 8 value). Code: 12-byte record (`<B3x` + 8 value). Owner must choose canonical layout/version. |
| TYPES table layout | C — Contract Mismatch | Document describes two 2-byte records after u16 count (6 bytes total). Code emits count plus two type bytes (4 bytes total). |
| FUNCTION record layout | C — Contract Mismatch | Document specifies u16 parameter_count and no explicit code_start/code_count fields. Code uses u8 parameter_count, reserved u16, and extra code_start/code_count fields. |
| DEBUG record layout | C — Contract Mismatch | Document specifies 24-byte records with source_start/source_end and 32-bit line/column. Code uses 16-byte `<IIIHH` records and omits source_end. |
| INTEGRITY payload field layout | C — Contract Mismatch | Document specifies u16 algorithm_id + u16 digest_length + 32-byte digest. Code uses `<I32s` (u32 algorithm + 32-byte digest), although both payloads total 36 bytes. |
| KILL_LOCAL execution semantics | C — Owner Decision Required | Document says VM execution is a deterministic no-op; verifier and current runtimes clear the local initialized/value state and reject killing an uninitialized slot. Define one normative behavior. |
| Integrity authenticity / provenance | B — Design Clarification | SHA-256 detects changes relative to the embedded digest but is not a signature/authentication mechanism. Decide whether signed provenance is ever required; do not imply SHA-256 authenticates producer identity. |

## ADR gate

Do not finalize PR #11's Binary Contract ADR until the owner explicitly selects the canonical wire layouts for CONSTANTS, TYPES, FUNCTIONS, DEBUG and INTEGRITY, resolves KILL_LOCAL semantics, and approves the signed/unsigned artifact provenance policy. Any wire-incompatible correction must use an explicit contract revision/version policy rather than silently changing MXBC v2.0.
