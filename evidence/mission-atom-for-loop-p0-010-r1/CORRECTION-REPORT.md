# MX-ATOM P0-010-R1 — Correction Report

Mission: MX-ATOM-LANGUAGE-ADVANCEMENT-P0-010-R1  
Parent Branch: mission/atom-for-loop-p0-010  
Parent HEAD: fe2ff2b285c65aa246f59383cb1ba308aeb30e40  
Follow-up Branch: mission/atom-for-loop-p0-010-r1  
Exact source/test commit validated by CI: a3f2ca382c31e10b2793b927e277d8729c82476f

## F-01 — Correct initializer source span

In mx/parser_v2.py, capture `initializer_start = self.current.start` immediately after consuming the opening parenthesis and before parsing either initializer form. Use this offset as the start for the initializer AST span, for both Let and Assign initializers. The end remains the end of the parsed initializer expression.

The type checker continues to report the same duplicate-declaration and unknown-local errors, but their spans now point to the initializer's first token rather than the `for` keyword.

Regression tests:
- test_duplicate_for_initializer_diagnostic_points_to_let_token
- test_unknown_for_initializer_assignment_diagnostic_points_to_target

Both assert UTF-8 byte offset, line/column and formatted diagnostic output.

## F-02 — Infinite counted-for instruction budget

Added `test_infinite_counted_for_stops_at_instruction_budget`. It compiles an always-true counted loop to CFG, verifies CFG, encodes MXBC v2.0, then executes with `max_steps=40`. The test asserts `MXBCV2RuntimeError: Instruction budget exceeded`.

No VM code or runtime behavior was changed. This proves the existing budget mechanism terminates a counted-for CFG cycle.

## Scope

Only two source/test files changed:
- mx/parser_v2.py
- tests/test_for_loop_p010.py

No compiler AST, typechecker, CFG lowering, verifier, opcode registry, bytecode encoder/decoder, VM runtime, or frozen contract changes.

## CI correction history

- Run #229 / 47996711365: failed; two new test assertions referenced nonexistent `SourceSpan.start` instead of `start_offset`.
- Run #230 / 47996797955: same test assertion issue remained; failed with two errors. The infinite-for budget test itself passed.
- Corrected tests to assert `SourceSpan.start_offset`.
- Run #231 / 47996965928: SUCCESS against exact SHA `a3f2ca382c31e10b2793b927e277d8729c82476f`. Full suite 474/474 and focused suite 20/20 passed.

The failed runs were test-harness assertion mistakes, not a compiler/runtime failure. They are retained in the history, not hidden.

## Status

F-01: CORRECTED + TESTED  
F-02: REGRESSION TEST ADDED + TESTED  
Technical Correction: PASS  
Independent Review: PENDING  
Project Owner Acceptance: PENDING
