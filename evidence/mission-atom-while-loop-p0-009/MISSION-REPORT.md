# MX-ATOM P0-009 — Native While Loop

Mission: MX-ATOM-LANGUAGE-ADVANCEMENT-P0-009
Branch: mission/atom-while-loop-p0-009
Required base: ec734825f61c274a6748fce0337089f6ee049f2d

## Discovery
- Source AST/parser/type checker/lowerer did not expose a source-level while statement.
- The CFG verifier already supports cyclic control flow through predecessor-state fixed-point propagation and validates back-edge joins. Existing tests cover convergence and uninitialized locals at loop exits.
- MXBC v2.0 already has BRANCH and JUMP; no loop opcode is required.
- VM instruction budget already exists: MAX_EXECUTED_INSTRUCTIONS = 1,000,000. Every ordinary instruction and every block terminator increments the shared execution counter, including loop back-edges. Exceeding the configured max_steps raises MXBCV2RuntimeError("Instruction budget exceeded").
- Therefore this mission is a source-language and CFG-lowering addition; do not modify the frozen MXBC wire contract or VM.

## Implementation
- Added immutable WhileStatement AST node.
- Parser recognizes while (Bool-expression) { ... }.
- Semantic analysis requires Bool condition and checks the body in a nested lexical scope. A while loop is not treated as definitely returning because it may execute zero times.
- CFG lowering creates a condition block, body block, and exit block. The predecessor jumps to the condition; BRANCH selects body/exit; each non-returning body exit JUMPs to the condition, forming a back-edge.
- Existing STORE_LOCAL performs loop-local reassignment. Existing verifier fixed-point logic validates initialized locals over back-edges.
- Example: examples/while_loop_p009.atom
- Tests: tests/test_while_loop_p009.py (6 dedicated tests).

## Execution and CI
Exact-SHA CI and raw execution outputs must be appended after the final branch commit. Do not infer PASS from source creation.

## Compatibility and safety
No opcode, Type ID, MXBC header, section, operand layout, encoder/decoder, verifier, VM, or frozen contract file is intentionally changed.
No merge, release, deployment, or promotion.
