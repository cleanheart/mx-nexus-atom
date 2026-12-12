# PR #6 Independent Review — Parser, Type Checker, CFG & Control Flow

Mission: MX-ATOM-REVIEW-002  
PR: https://github.com/cleanheart/mx-nexus-atom/pull/6  
Head: `43ad786df8682c336a7b9d71ba06aa4abb09c095`  
Base branch: `mirror/atom-native-compiler-p0-001` at `6dc78dc372448e7f066db1bc4099116107f04f50`  
Changed files: 9; additions: 381; deletions: 48. Open, Unmerged.

## Scope inspected
`mx/parser_v2.py`, `mx/typecheck_v2.py`, `mx/control_flow_compiler_v2.py`, `mx/control_flow_v2.py`, structured-control-flow specification and tests.

## Findings

### PR6-F01 — Verifier input-shape validation is incomplete in this revision
- Severity: HIGH
- Status: VERIFIED
- Location: `mx/control_flow_v2.py`, `verify_cfg`, lines 143–221 (PR #6 revision).
- Specification: `atom-control-flow-mxbc-v2-spec-v1.0.md`, §7, requires malformed instruction/terminator records to produce stable validation errors rather than host-language attribute/type exceptions.
- Test gap: PR #6 tests cover missing targets, cycles, unreachable blocks, stack/local join mismatch and initialization; they do not cover forged wrong-class function/block/instruction records.
- Assessment: this revision validates the top-level CFG version and many semantic invariants but accesses nested function/block/instruction attributes before comprehensively validating their exact runtime types. Malformed forged objects can therefore escape the intended stable CFGValidationError path.
- Correction: use the structural checks later added in PR #7 and add negative tests for wrong function, block, instruction, operand container and malformed terminator shapes.

### PR6-F02 — Control-flow parser and lowering are a coherent experimental subset
- Severity: LOW
- Status: VERIFIED
- Location: `mx/parser_v2.py`, `statement`, lines 105–130; `_definitely_returns`, lines 180–189; `mx/control_flow_compiler_v2.py`, lines 85–167; `mx/typecheck_v2.py`, lines 41–73.
- Specification: `atom-control-flow-mxbc-v2-spec-v1.0.md`, §§2–7.
- Tests: `tests/test_control_flow_compiler_v2.py`, 19 tests; `tests/test_control_flow_v2.py`, 14 tests in the exact-head CI job.
- Assessment: if/else, nested blocks, Bool conditions, lexical branch scopes, return-path analysis and deterministic CFG lowering are implemented. Type checking and CFG verification are separate gates. No loops are supported, consistent with the stated v1.0 scope.

### PR6-F03 — This PR is not independently integrable
- Severity: HIGH
- Status: VERIFIED
- Location: PR metadata and branch graph; PR #6 base is PR #5 head.
- Evidence: compare `mirror/atom-native-compiler-p0-001...mirror/atom-ifelse-cfg-ir-p0-003` reports 16 commits ahead, 0 behind. PR #6’s diff is incremental over PR #5, not a standalone patch against Main.
- Assessment: PR #6 needs PR #5’s AST, lexer, parser core, type checker, IR and runtime modules. Merging PR #6 alone into Main or an unrelated branch would omit those prerequisites.

## CI and exact SHA
Run [47333516085](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47333516085), Push event, Success. Job log records exact tested SHA `43ad786df8682c336a7b9d71ba06aa4abb09c095`; full suite 318 tests plus language 17, execution 9, bytecode 13, structured control-flow 19, and v0.1 compatibility 14 tests. This is exact-head evidence for PR #6.

## Decision
**BLOCKED**

PR #6 depends on blocked PR #5 and its own verifier revision is superseded by PR #7’s structural hardening. Integrate only as part of the ordered PR #5 → #6 → #7 stack after PR #5’s typed-IR gate is corrected and the combined stack is re-tested.
