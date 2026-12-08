# MX-ATOM P0-010 — Native Counted For Loop (Discovery & Design Start)

Mission: MX-ATOM-LANGUAGE-ADVANCEMENT-P0-010
Repository: cleanheart/mx-nexus-atom
Branch: mission/atom-for-loop-p0-010
Parent P0-009 reconciled branch HEAD: 1475299cf8048b328f0b171813b6a39441f459f8
P0-009 implementation SHA with final exact-SHA CI: d54db485cdce246b74d668e8741d6459a787d74b

## Why this capability
P0-009 added condition-controlled while loops. The next distinct iteration construct is a counted for loop, allowing initialization, a Bool continuation condition, and an update expression to be represented as one structured language construct. This advances source expressiveness without requiring a new VM opcode.

## Proposed source form (subject to detailed parser/semantic design)
```atom
fn main() -> Int {
  let total: Int = 0
  for (let index: Int = 0; index < 5; index = index + 1) {
    total = total + index
  }
  return total
}
```

Expected semantic behavior: initialize once; test condition before each iteration; execute body when true; execute update after a normally completed body; repeat; exit when false. The loop variable is scoped to the for statement and is not visible after it. A loop may execute zero times and therefore does not establish definite return.

## Discovery findings
- Existing AST has Let, Assign, IfStatement and WhileStatement; no ForStatement.
- Parser uses semicolon separators and Pratt expressions. A dedicated for-header parser is required so the two header semicolons are delimiters rather than statement separators.
- Type checker already supports lexical scopes and exact type checking for assignment. ForStatement needs a loop-owned scope: initializer declaration, Bool condition, update assignment/expression, then body nested within that scope.
- CFG lowerer already emits BRANCH/JUMP and has WhileStatement lowering. Counted for loop can lower to initializer → condition block → BRANCH(body/exit) → update block → condition back-edge. A return in the body must not flow to update.
- Existing MXBC v2.0 and VM should be reused; no new opcode is expected.
- CFG verifier fixed-point analysis already handles cyclic graphs. Reuse it; add focused tests only for new ForStatement invariants.
- Runtime instruction budget remains the termination guard for non-terminating loops.

## Safety and current status
This branch was created from the evidence-reconciled P0-009 branch HEAD. Native ForStatement implementation is added across AST, dedicated parser header, type checker, and CFG lowering. The loop-owned initializer binding is visible to condition, update, and nested body, then killed on the false-condition exit. The body has a nested lexical scope. A normally completed body reaches update; a return path bypasses update. Existing BRANCH/JUMP and MXBC v2.0 instructions are reused.
Do not alter main, Frozen MXBC v2.0, or P0-009 source. No merge, release, deployment, or promotion.
