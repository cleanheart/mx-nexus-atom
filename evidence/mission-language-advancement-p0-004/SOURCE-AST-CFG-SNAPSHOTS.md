# P0-004 Source / AST / Typed CFG / Diagnostic Snapshots

These summaries are taken from the successful CI run's emitted AST_SNAPSHOT, TYPED_CFG_SNAPSHOT and DIAGNOSTIC_SNAPSHOT records. Source files are the checked-in `examples/p004_case_*.atom` files.

## Case A — Nested Scope (ACCEPT)

AST shape:
`Function main(flag: Bool) -> Int → If(Name(flag), then Block(If(true, then Block(Let inner=40, Return(inner+2)), else Block(Return(0)))), else Block(Return(1)))`

Selected exact spans (UTF-8 byte offsets, end exclusive):
- parameter flag: [7,18), line 1 columns 8–19
- condition flag: [35,39), line 2 columns 7–11
- Let inner: [65,84), line 4 columns 7–26
- Name inner in return: [98,103), line 5 columns 14–19
- nested If: [47,141), line 3 column 5 through line 8 column 6

Typed CFG:
```
CFGProgram(v=2, entry=main)
Function main(params=(Bool), result=Int, locals=(Bool, Int), entry=0)
B0: LOAD_LOCAL 0; BRANCH (1,4)
B1: CONST_BOOL true; BRANCH (2,3)
B2: CONST_INT 40; STORE_LOCAL 1; LOAD_LOCAL 1; CONST_INT 2; ADD; RETURN
B3: CONST_INT 0; RETURN
B4: CONST_INT 1; RETURN
```
Runtime: flag=true → 42; flag=false → 1.

## Case B — Local Scope Escape (REJECT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(Let secret=7, Return(secret)), else Block(Return(secret)))`

The else-arm Name node is parsed, but source semantic analysis rejects it because `secret` belongs only to the then-arm environment. Typed CFG is intentionally not produced after semantic rejection.

Diagnostic emitted by CI:
`b_scope_escape_invalid.atom:6:12 — Unknown local 'secret' [scope]`

## Case C — Branch Isolation (REJECT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(Let left=10, Return(left)), else Block(Return(left)))`

The else-arm cannot resolve the declaration owned by the then-arm. Typed CFG is intentionally not produced.

Diagnostic:
`c_branch_isolation_invalid.atom:6:12 — Unknown local 'left' [scope]`

## Case D — Independent Branch Locals (ACCEPT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(Let left=40, Return(left+2)), else Block(Let right=20, Return(right+22)))`

Selected exact spans:
- Let left: [47,65), line 3 columns 5–23
- Name left: [77,81), line 4 columns 12–16
- Let right: [101,120), line 6 columns 5–24
- Name right: [132,137), line 7 columns 12–17

Typed CFG:
```
CFGProgram(v=2, entry=main)
Function main(params=(Bool), result=Int, locals=(Bool, Int, Int), entry=0)
B0: LOAD_LOCAL 0; BRANCH (1,2)
B1: CONST_INT 40; STORE_LOCAL 1; LOAD_LOCAL 1; CONST_INT 2; ADD; RETURN
B2: CONST_INT 20; STORE_LOCAL 2; LOAD_LOCAL 2; CONST_INT 22; ADD; RETURN
```
Runtime: either branch → 42.

## Case E — Nested Branch Lifetime (ACCEPT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(If(true, then Block(Let nested=42, Return(nested)), else Block(Return(0)))), else Block(Return(1)))`

Selected exact spans:
- Let nested: [65,85), line 4 columns 7–27
- Name nested: [99,105), line 5 columns 14–20

Typed CFG:
```
CFGProgram(v=2, entry=main)
Function main(params=(Bool), result=Int, locals=(Bool, Int), entry=0)
B0: LOAD_LOCAL 0; BRANCH (1,4)
B1: CONST_BOOL true; BRANCH (2,3)
B2: CONST_INT 42; STORE_LOCAL 1; LOAD_LOCAL 1; RETURN
B3: CONST_INT 0; RETURN
B4: CONST_INT 1; RETURN
```
Runtime: flag=true → 42; flag=false → 1.

## Case F — Invalid Nested Escape (REJECT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(If(true, then Block(Let nested=42), else Block(Let other=0)), Return(nested)), else Block(Return(1)))`

The nested then-arm declaration is not visible after the nested If in its parent block. Typed CFG is intentionally not produced.

Diagnostic:
`f_nested_escape_invalid.atom:8:12 — Unknown local 'nested' [scope]`

## Scope cleanup and Return behavior

An additional source test compiled two normally completing branch blocks and confirmed exactly two KILL_LOCAL IR instructions before the merge. A separate return-path test confirmed the block terminator is RETURN and no KILL_LOCAL/dead instruction is appended after it.
