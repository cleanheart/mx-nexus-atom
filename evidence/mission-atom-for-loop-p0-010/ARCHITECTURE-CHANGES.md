# MX-ATOM P0-010 — Architecture Changes

## Added language construct

AST node: `ForStatement(initializer, condition, update, body, span)`.

The parser recognizes a dedicated header with two required semicolon delimiters:

```atom
for (let index: Int = 0; index < 5; index = index + 1) {
  ...
}
```

Initializer supports a typed `let` declaration or assignment to an existing local. Update is an assignment. The condition is statically required to be Bool.

## Scope model

- The for statement creates a loop-owned scope.
- An initializer declaration is visible to condition, update and body.
- The body creates its own nested lexical block scope.
- Body locals do not escape the body.
- The loop initializer local is killed on the false-condition exit and is not visible after the for statement.
- A loop may execute zero times; it does not establish definite function return.

## CFG lowering

Normal path:

```text
current block
    |
    v
initializer
    |
    v
condition block --false--> exit / KILL_LOCAL
    |
   true
    v
body block
    |
    v
update block
    |
    +--------------------> condition block
```

A body return terminates its path directly with RETURN. It does not jump to the update block. The update block is only created when the body has a normal completion path, avoiding unreachable CFG blocks.

## Compatibility boundary

The implementation reuses existing CFG and MXBC v2.0 operations, including `JUMP`, `BRANCH`, `LOAD_LOCAL`, `STORE_LOCAL` and the existing verifier-only `KILL_LOCAL` lifetime marker. The existing VM instruction budget remains the termination guard.

No new opcode was introduced. `mx/opcodes_v2.py`, `mx/bytecode_v2.py`, `mx/runtime_mxbc_v2.py`, `mx/control_flow_v2.py`, and the frozen contract test file were not changed. The opcode registry, bytecode implementation and frozen contract test blob SHAs were independently compared against the authorized base and matched exactly.
