# MX-ATOM P0-009 — Native While Loop

Mission: MX-ATOM-LANGUAGE-ADVANCEMENT-P0-009
Branch: mission/atom-while-loop-p0-009
Base SHA: ec734825f61c274a6748fce0337089f6ee049f2d

## Discovery
The parser, AST, type checker and CFG source lowerer had no native while statement. The CFG verifier already supported cyclic CFGs using forward fixed-point propagation of operand-stack shape and definitely-initialized locals; pre-existing tests covered back-edge convergence and rejected loop exits that read uninitialized locals. MXBC v2.0 already provides BRANCH and JUMP, so no new loop opcode is needed.

The VM already has a bounded execution budget: MAX_EXECUTED_INSTRUCTIONS = 1,000,000. It increments the shared counter for each instruction and each terminator, including repeated loop iterations, and raises MXBCV2RuntimeError("Instruction budget exceeded") when max_steps is exceeded. No additional runtime guard was required.

## Implementation
- mx/ast_v2.py: immutable WhileStatement node.
- mx/parser_v2.py: parses while (condition) { body }.
- mx/typecheck_v2.py: requires Bool condition; checks body in nested lexical scope; loop body does not prove function return because the loop may execute zero times.
- mx/control_flow_compiler_v2.py: lowers loop to predecessor JUMP → condition block → BRANCH(body, exit); every non-returning body exit JUMPs back to condition. Loop assignments use existing STORE_LOCAL.
- examples/while_loop_p009.atom: requested sum example.
- tests/test_while_loop_p009.py: six end-to-end tests.

## Verification
- Exact-SHA CI: Run 47989151334; Job 147216902344; SUCCESS; tested SHA 0bffbc801fda992b7e20c6a0a749f73dc1db3d82.
- Full repository suite: 454 tests, OK.
- All six P0-009 tests passed, including requested result 10, zero iteration, nested if/else, Bool type enforcement, and instruction-budget termination.
- Runtime details: TEST-RESULTS.md and RUNTIME-OUTPUTS.md.
- Frozen contract verification: FROZEN-CONTRACT-VERIFICATION.md. Frozen MXBC contract blob SHA c01268d49cda864254cd70cc012f9d88e3df7fac is unchanged.

## Safety
- main remains at 7f2d7894e438123684e755031c279aa95191b69a.
- P0-008 branch remains at ec734825f61c274a6748fce0337089f6ee049f2d.
- Frozen MXBC v2.0 contract unchanged.
- No merge, release, deployment or promotion.
- Draft PR #16 is verification-only and remains unmerged.

## Agent Capacity
Four concurrent independent virtual agents were requested. No agent-spawning/delegation tool was available in this execution environment. Actual independent agents used: 0. No simulated agent identities or self-review counted as independent review.

## Status
IMPLEMENTED + EXACT-SHA CI PASS. Independent review and Project Owner acceptance remain pending.
