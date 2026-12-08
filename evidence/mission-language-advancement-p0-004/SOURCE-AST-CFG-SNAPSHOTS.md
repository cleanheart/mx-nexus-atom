# P0-004 Source / AST / Typed CFG / Diagnostic Snapshots

Captured from CI run [47973361769](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47973361769), exact SHA `f496c07abe4d2ea2a5b6d1794e4f9dfa53f7be16`. CI stdout contains complete Python repr snapshots for all six ASTs, accepted Typed CFGs and rejected diagnostics. This file records the stable structural form and important source spans.

## Case A — Nested Scope (ACCEPT)

AST shape:
`Function main(flag: Bool) -> Int → If(Name(flag), then Block(If(true, then Block(Let inner=40, Return(inner+2)), else Block(Return(0)))), else Block(Return(1)))`

Selected spans (UTF-8 byte offsets, end exclusive):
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
The unresolved else-arm Name node has span [107,113), line 6 columns 12–18. The parsed AST is preserved in the CI log. Typed CFG is intentionally not produced because semantic checking rejects the unknown name before lowering.

Diagnostic:
`b_scope_escape_invalid.atom:6:12 — Unknown local 'secret' [scope]`

## Case C — Branch Isolation (REJECT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(Let left=10, Return(left)), else Block(Return(left)))`
The unresolved else-arm Name node has span [104,108), line 6 columns 12–16. Typed CFG is intentionally not produced.

Diagnostic:
`c_branch_isolation_invalid.atom:6:12 — Unknown local 'left' [scope]`

## Case D — Independent Branch Locals (ACCEPT)

AST shape:
`Function main(flag: Bool) → If(Name(flag), then Block(Let left=40, Return(left+2)), else Block(Let right=20, Return(right+22)))`

Selected spans:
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

Selected spans:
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
The unresolved parent-block Name has span [141,147), line 8 columns 12–18. The complete parsed AST is in the CI log. Typed CFG is intentionally not produced because source semantic validation rejects the escaped name.

Diagnostic:
`f_nested_escape_invalid.atom:8:12 — Unknown local 'nested' [scope]`

## Scope cleanup and Return behavior

An additional source test compiled two normally completing branch blocks and confirmed exactly two KILL_LOCAL IR instructions before the merge. A separate return-path test confirmed the block terminator is RETURN and no KILL_LOCAL/dead instruction is appended after it.

## Line-ending coverage

AST span mapping tests pass for LF, CRLF and CR input. UTF-8 byte offsets are tested with the NFC non-ASCII identifier `café`.
