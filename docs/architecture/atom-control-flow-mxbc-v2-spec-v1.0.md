# ATOM Control Flow and MXBC v2 — Normative Design v1.0

Status: DESIGN BASELINE — Mirror only. This document freezes the proposed semantics and binary contract for implementation and review. It does not claim that the parser, compiler, verifier, serializer, or VM already implements them.

## 1. Scope and compatibility

This specification extends the experimental ATOM v0.2 Int/Bool language with structured `if/else` control flow and defines a portable MXBC v2 artifact contract. It does not change ATOM v0.1, MXBC v1, or their decoders/runtimes. Version 1 artifacts must continue to be decoded only by the v1 decoder; v2 must never be guessed from a v1 payload.

Initial v2 language scope:
- `if (Bool) { ... } else { ... }` as a statement.
- Nested conditionals.
- Immutable `let` declarations and expressions already supported by v0.2.
- Explicit `return expression`.
- Int and Bool values only.
- No loops, assignment, break/continue, exceptions, closures, modules, I/O, or dynamic host calls.

A function is accepted only when every reachable path returns exactly one value of its declared result type. Unreachable statements are rejected in v1.0 rather than silently discarded.

## 2. Source grammar

The control-flow extension is:

```ebnf
function       = "fn", identifier, "(", [ parameters ], ")", "->", type, block ;
block          = "{", separators, { statement, separators }, "}" ;
statement      = let_decl | if_stmt | return_stmt ;
if_stmt        = "if", "(", expression, ")", block, "else", block ;
let_decl       = "let", identifier, ":", type, "=", expression ;
return_stmt    = "return", expression ;
```

The condition expression must have type Bool. Both arms are mandatory in v1.0; an omitted else is not implicitly treated as an empty block. This makes definite-return analysis deterministic and avoids hidden fall-through semantics.

A block introduces a lexical scope. A name declared in a block is visible only in that block and its nested blocks. A declaration in one branch is not visible in the other branch or after the conditional. Shadowing an outer name is rejected in v1.0 to keep slot allocation and diagnostics unambiguous.

## 3. Canonical AST contract

Add immutable nodes:
- `Block(statements: tuple[Statement, ...])`
- `IfStatement(condition: Expr, then_block: Block, else_block: Block)`

Function bodies become a Block (or are normalized to one during parsing). Existing Let and Return nodes retain their meaning. Source spans should be attached in a compatible additive manner; absence of spans in legacy nodes must not alter semantics.

The parser must reject malformed delimiters, missing else arms, non-block arms, empty conditions, and tokens after a completed function. Parsing must not execute or type-coerce expressions.

## 4. Static semantics and definite return

1. Type-check the condition as Bool.
2. Type-check each branch in a child lexical scope.
3. Branch-local declarations do not escape their block.
4. A conditional is definitely returning iff both branches are definitely returning.
5. A sequential block is definitely returning once a reachable statement definitely returns.
6. Any statement after a definitely-returning statement is rejected as unreachable.
7. A function is valid only if its body is definitely returning and each return expression matches the declared result type.
8. Function calls are checked against the complete function signature table, including forward references and recursion.
9. Int and Bool are distinct runtime types; Bool must never be accepted as Int.

No implicit conversion is defined.

## 5. CFG construction

Each function lowers to a Control Flow Graph consisting of uniquely identified Basic Blocks. A block contains zero or more non-terminating instructions and exactly one terminator:
- `BRANCH(condition, true_block, false_block)`
- `JUMP(target_block)`
- `RETURN(value)`

A conditional lowers to:
- evaluate condition in the current block;
- terminate current block with BRANCH;
- lower then and else bodies into separate block regions;
- connect any non-returning arm exit to a merge block with JUMP;
- omit the merge block when both arms return.

Nested conditionals create nested CFG regions. Block IDs are deterministic: allocate the complete then-region recursively before allocating the else-region, and allocate any merge block last. This is depth-first source traversal order. No block may have an implicit fall-through edge.

CFG invariants:
- Entry block exists and has no predecessors unless it is the function entry.
- Every referenced target exists.
- Every reachable non-entry block has at least one predecessor.
- Every block has exactly one terminator and no instruction follows it.
- All reachable paths terminate in RETURN for this language subset.
- Unreachable blocks are rejected by validation.
- The CFG is acyclic in v1.0 because loops are not in scope; recursive function calls remain permitted and are bounded by runtime call-depth limits.

## 6. Typed stack-IR contract

The v2 stack IR uses explicit typed operations:
- `CONST_INT i64`, `CONST_BOOL bool`
- `LOAD_LOCAL slot`, `STORE_LOCAL slot`
- Existing arithmetic and comparison operations
- `CALL function_id, argc`
- Terminators: `BRANCH true_block, false_block`, `JUMP block`, `RETURN`

BRANCH consumes exactly one Bool from the operand stack. JUMP consumes nothing. RETURN consumes exactly one value matching the function result type and requires the remaining stack to be empty.

Local slots have a single declared type and lexical lifetime. A slot may not be read before initialization. Slot reuse is not required in v1.0; deterministic monotonically allocated slots are preferred.

- `KILL_LOCAL slot` ends the lexical lifetime of a local and removes that slot from the verifier's initialized-local set. It has no value-stack effect and is a deterministic no-op in VM execution. It is retained in verified IR and MXBC v2 so the bytecode verifier can enforce exact initialization-state agreement at joins; it is not a host operation.

## 7. Verifier: abstract interpretation and merge rule

The verifier runs before execution and performs a worklist data-flow analysis over reachable blocks.

Abstract state at a program point:
- operand stack: ordered tuple of types (Int or Bool);
- initialized locals: set/bit-vector of slots, each with its declared type.

Transfer functions must validate operand types, stack depth, local indices, initialization, call signatures, and terminator requirements. Every opcode has an exact operand shape; opcodes with no operand must encode operand=None. The verifier rejects malformed instruction and terminator records with a stable validation error rather than leaking host-language attribute/type exceptions. `KILL_LOCAL` must target a valid currently initialized slot and clears its initialized bit; a later read of that slot is rejected.

At a CFG join, incoming states must be exactly compatible:
- operand stack heights must match;
- each stack position must have the same type;
- initialized-local sets must match exactly in v1.0;
- local slot declarations must match the function's local table.

No implicit widening, stack truncation, or intersection of initialized locals is permitted. If predecessor states differ, verification fails with a stable error category identifying the target block and mismatch. This strict rule prevents a value initialized on only one branch from being read after the merge.

Because loops are excluded, the graph is acyclic; the verifier can process blocks in deterministic topological order. The implementation must still detect cycles and reject them rather than hang.

The verifier must also enforce:
- valid function IDs and call arity/types;
- valid branch/jump targets;
- exactly one terminator per block;
- no unknown opcode or malformed operand;
- all reachable blocks verified;
- every reachable path returns;
- bounded code, constant, function, local, block, and stack sizes.

## 8. MXBC v2 binary artifact

The exact canonical wire format, fixed-width records, numeric opcode IDs, section payload layouts, resource limits, and test matrix are frozen in [MXBC v2.0 Canonical Binary Contract v1.0](mxbc-v2-binary-contract-v1.0.md). That document is normative for implementation. This section is an architectural summary.

All multibyte integers are unsigned little-endian. The artifact is canonical and sectioned.

### Header (fixed 24 bytes)
- magic: 4 bytes ASCII `MXBC`
- major: u8 = 2
- minor: u8 = 0
- header_size: u16 = 24
- flags: u32 = 0 in v2.0
- section_count: u16
- reserved: u16 = 0
- total_size: u64, exact complete artifact size

### Section envelope
Each section is:
- section_id: u16
- section_flags: u16 (must be zero in v2.0)
- payload_length: u32
- payload: exactly payload_length bytes

Sections appear once each in strictly increasing section_id order:
1. CONSTANTS
2. TYPES
3. FUNCTIONS
4. CODE
5. DEBUG (optional)
6. INTEGRITY (required, final section)

Unknown sections, duplicate sections, reordered sections, unknown flags, nonzero reserved fields, truncation, trailing bytes, overflowed lengths, and missing required sections are rejected.

### Canonical payload rules
- CONSTANTS: count followed by typed canonical constants; v2.0 supports signed i64 and Bool only. Bool encoding is exactly 0x00 or 0x01.
- TYPES: canonical type table; v2.0 type IDs are fixed: 1=Int, 2=Bool. Unknown IDs rejected.
- FUNCTIONS: count and deterministic function records containing function ID, name bytes (UTF-8 NFC), parameter type IDs, result type ID, local type table, entry block ID, and code-range metadata. Function IDs are assigned in source declaration order.
- CODE: count and fixed-width instruction records. Opcode numbers and operand widths are frozen in the implementation's opcode registry before any v2 artifact is released. Branch targets are block IDs, never raw host pointers. No variable-length or ambiguous operand encodings.
- DEBUG: optional source mapping using UTF-8 byte offsets plus line/Unicode-scalar columns; debug data cannot affect execution.
- INTEGRITY: algorithm ID plus SHA-256 digest over the complete artifact bytes preceding the INTEGRITY section envelope. The digest field is excluded from its own digest calculation.

The encoder emits one canonical byte representation for a given verified IR and metadata. The decoder validates envelope, lengths, canonical encodings, and digest. The bytecode verifier then validates semantic structure before the VM executes anything. A valid digest is integrity evidence, not proof that the program is safe or semantically valid.

## 9. VM execution semantics

- VM executes only verified MXBC v2.
- BRANCH pops a Bool; true selects the true target, false selects the false target.
- JUMP sets the current block to its target.
- RETURN exits the current function with exactly one correctly typed value.
- Instruction budget is shared across nested calls.
- Call-depth limit is enforced before entering a callee.
- Signed Int is checked 64-bit; overflow traps deterministically.
- Division truncates toward zero; division by zero traps.
- Remainder is dividend minus (truncated quotient × divisor).
- No file, network, process, environment, reflection, dynamic import, eval, or host callback opcodes exist.
- Runtime traps have stable categories; host-language exception text is not part of the language contract.

## 10. Resource and security limits

The first implementation must define configurable hard maxima for artifact bytes, functions, constants, blocks per function, instructions, locals, parameters, operand-stack depth, call depth, and total executed instructions. Defaults must be conservative and tests must prove rejection at and beyond each limit. All length arithmetic must be bounds-checked before allocation or slicing.

The VM is a deterministic language-level sandbox, not an OS process sandbox. It must not be described as protection against arbitrary native-code execution because native code generation is not part of MXBC v2.

## 11. Compatibility and version policy

- v1 decoder accepts only major=1 and its exact legacy format.
- v2 decoder accepts only major=2 and this sectioned format.
- No decoder fallback, version guessing, or reinterpretation.
- Minor versions may add only explicitly backward-compatible optional sections/opcodes under a documented feature negotiation rule. Major version changes are required for incompatible semantic or binary changes.
- v0.1 source/IR/MXBC v1 tests remain mandatory regression gates.

## 12. Required verification matrix

| ID | Area | Positive tests | Negative / boundary tests |
|---|---|---|---|
| AST-IF | Parser/AST | if, if/else, nested branches | missing else, malformed braces, trailing tokens |
| TYP-IF | Type checker | Bool conditions, both arms return | Int condition, mismatched return, branch scope leak |
| CFG-01 | CFG | stable block IDs, nested CFG | missing target, duplicate ID, fall-through |
| CFG-02 | Return analysis | both arms return | one arm falls through, unreachable statements |
| VER-01 | Stack verifier | equal stack/local states at join | stack height/type/init-state mismatch |
| VER-02 | Structural verifier | valid terminators and calls | unknown opcode, bad target, duplicate terminator |
| BC2-01 | Encoder | canonical repeated output | unsupported IR, noncanonical constants |
| BC2-02 | Decoder | valid sectioned artifact | truncation, trailing bytes, bad order, duplicate/missing section |
| BC2-03 | Integrity | correct digest | altered header/section/digest |
| VM2-01 | Branch execution | true/false and nested paths | wrong condition type, invalid target |
| VM2-02 | Runtime safety | bounded calls and instructions | budget/depth/stack/resource exhaustion |
| COMPAT-01 | v1 regression | legacy v1 fixtures unchanged | v1/v2 cross-decode rejected |
| DET-01 | Determinism | identical source yields identical artifact | nondeterministic IDs/order/metadata |
| DIFF-01 | Differential | IR VM and MXBC VM agree | any value, trap, or trace semantic mismatch |

Every result must record test ID, exact commit SHA, CI run/job, input fixture, expected/actual result, and artifact digest where relevant. Authored tests without execution evidence are NOT VERIFIED.

## 13. Implementation gates

1. Implement AST/parser and type/definite-return analysis.
2. Implement CFG lowering and structural validation.
3. Implement typed stack verifier and adversarial join tests.
4. Freeze numeric opcode registry and fixed-width instruction layout.
5. Implement v2 encoder/decoder and integrity validation.
6. Implement verified-bytecode VM branch execution.
7. Run full v0.1 regression plus v0.2 parser/IR/VM and v2 artifact suites.
8. Obtain independent review before marking the spec stable or merging.

No native backend, self-hosting compiler, four-language adapter, loop support, or production release is implied by this specification.
