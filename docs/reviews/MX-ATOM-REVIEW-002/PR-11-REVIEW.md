# PR #11 Independent Review — MXBC v2 Encoder, Decoder, Verifier & VM

Mission: MX-ATOM-REVIEW-002  
PR: https://github.com/cleanheart/mx-nexus-atom/pull/11  
Head: `78fb811c0437664657c4175ff5d4f3663bfdc6de`  
Base: `mirror/atom-cfg-ir-review-hardening-p0-004` at `6d24b9fdfab4b90d3791e00be0555d8dad72c78d`  
Changed files: 6; additions: 977; deletions: 9. Open, Unmerged.

## Scope inspected
`mx/bytecode_v2.py` (425 lines), `mx/runtime_mxbc_v2.py` (148 lines), `mx/opcodes_v2.py`, `mx/control_flow_v2.py` delta, PR #11 binary contract, parent CFG/MXBC design spec, and `tests/test_mxbc_v2_roundtrip.py`.

## Findings

### PR11-F01 — PR #11 binary format conflicts with the existing Main frozen contract
- Severity: CRITICAL
- Status: VERIFIED
- Location: Main `docs/architecture/mxbc-v2-binary-contract-v1.0.md` (blob `c01268d49cda864254cd70cc012f9d88e3df7fac`), versus PR #11 `docs/architecture/mxbc-v2-binary-contract-v1.0.md` (blob `b4b17deb4b117779618c1a7a75c89f56b7e2d05e`).
- Specification: Main document is explicitly `FROZEN DESIGN CONTRACT — Mirror only`; PR #11 creates a different document at the same path from a branch whose ancestry does not contain the Main version.
- Exact conflicts:
  - CONSTANTS record: Main 16 bytes (type + 7 reserved + 8 value); PR #11 12 bytes (type + 3 reserved + 8 value).
  - TYPES: Main two 2-byte records; PR #11 two 1-byte IDs.
  - FUNCTIONS: different record field order and parameter-count width/layout.
  - DEBUG: Main 24-byte record with start/end byte offsets and u32 line/column; PR #11 16-byte record with one byte offset and u16 line/column.
  - INTEGRITY: Main algorithm_id u16 + digest_length u16 + digest; PR #11 algorithm_id u32 + digest.
  - Constant sorting differs: Main specifies signed numeric Int ordering; PR #11 implementation sorts canonical raw bytes.
- Assessment: these are incompatible wire formats both labeled MXBC v2.0 / contract v1.0. PR #11’s encoder/decoder are internally aligned to the new candidate but do not implement the already-existing Main frozen contract. The PR branch also adds a file at a path that already exists on Main, creating a path-level integration conflict when targeting Main.
- Required decision: preserve the existing frozen layout, or explicitly supersede it through a new contract version and owner decision. Do not silently replace v1.0 with another incompatible v1.0. Then update code, fixtures, and compatibility tests to the chosen normative contract.

### PR11-F02 — Decoder accepts an empty DEBUG section that its encoder does not emit
- Severity: MEDIUM
- Status: VERIFIED
- Location: `mx/bytecode_v2.py`, `encode_mxbc_v2`, lines 158–196; `decode_mxbc_v2`, lines 394–412.
- Specification: existing Main contract §6 says Debug absence is canonical and an empty DEBUG section must not be emitted; PR #11 encoder omits DEBUG when there are no records, but decoder accepts a DEBUG payload containing only count=0.
- Test gap: no test constructs an otherwise valid artifact with an empty DEBUG section and asserts rejection or byte-identical decode/re-encode.
- Assessment: this accepted artifact would be re-encoded without DEBUG, violating canonical decode/encode byte identity. This finding is also downstream of the F01 contract conflict.

### PR11-F03 — Resource-boundary and differential acceptance matrix is incomplete
- Severity: MEDIUM
- Status: NOT_VERIFIED
- Location: `mx/bytecode_v2.py`, `encode_mxbc_v2`, lines 66–198; `tests/test_mxbc_v2_roundtrip.py`, lines 20–260.
- Specification: PR #11 binary contract §§11 and 13 requires each resource limit at-limit/one-beyond and differential agreement for values, traps and instruction-budget behavior.
- Test evidence: 24 focused MXBC v2 tests pass, but tests explicitly cover stack, call-depth, instruction-budget and i64 overflow only; no full at-limit/one-beyond matrix for artifact bytes, functions, constants, blocks, locals, parameters and DEBUG records, and no broad branch/argument/trap differential suite.
- Assessment: absence of a test is not proof of an implementation defect. Those acceptance properties remain NOT VERIFIED.

### PR11-F04 — Debug iterable is materialized before its maximum is enforced
- Severity: MEDIUM
- Status: VERIFIED
- Location: `mx/bytecode_v2.py`, `encode_mxbc_v2`, lines 158–160.
- Specification: PR #11 contract §11 says resource limits are checked before allocation and DEBUG records are bounded.
- Assessment: `debug_records = tuple(debug_records)` consumes the entire iterable before checking `len(debug_records) > MAX_DEBUG_RECORDS`. A very large or non-terminating iterable can consume unbounded memory/time before the declared limit is enforced. Bound iteration and reject immediately after the maximum.

## Positive implementation observations
- Decoder rejects non-bytes, wrong magic/version, malformed header, bad section order/flags, truncation, trailing bytes, digest mismatch, malformed constants/types/functions/code, unknown opcodes and invalid CFG semantics.
- Decoder passes reconstructed CFG through `verify_cfg`; VM calls decoder/verifier before execution.
- Runtime uses checked i64 arithmetic, truncation-toward-zero division, shared instruction budget and bounded call depth.
- Opcode registry contains only language-level operations; no filesystem, network, process, environment, dynamic import, eval or host callback opcode exists.
- No native-code execution is present in this VM; it is a language-level deterministic evaluator, not an OS sandbox.

## CI and exact SHA
Run [47697177877](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47697177877): Success; 362/362 full repository tests and 24/24 focused MXBC v2 tests passed. However the job log records tested `GITHUB_SHA` as `104ccc1008da6e7f919cbd7d20d9c48c129141a7`, not current PR head `78fb811c0437664657c4175ff5d4f3663bfdc6de`. This run is merge-ref evidence, not exact-head evidence under the owner’s rule. No exact-head Push run was found for this `mission/*` branch.

## Decision
**BLOCKED**

CRITICAL F01 prevents merge. F02 and F04 require correction; F03 requires additional tests. Exact-head CI is also missing. No merge or release is approved.
