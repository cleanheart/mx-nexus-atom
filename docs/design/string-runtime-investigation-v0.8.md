# ATOM Native String Runtime — Investigation and Conformance Plan

**Status:** Design investigation only. mx/string_model_v07.py is a Python reference model, not a native runtime.

## 1. Existing front-end evidence
- mx/lexer_v2.py already recognizes quoted STRING tokens and decodes only quote, backslash, newline, carriage-return and tab escapes.
- Raw control characters/newlines in literals are rejected. Decoded literal size is capped at 65,536 UTF-8 bytes.
- mx/parser_v2.py builds StringLiteral; mx/ast_v2.py defines the AST node.
- The multilingual adapter performs localized punctuation/digit normalization outside strings; string contents must not be rewritten.
- semantic_core_v06 explicitly rejects StringLiteral. Semantic TYPE_NAMES/TYPE_IDS contain only Int and Bool.
- bytecode_v2 has only Int/Bool type IDs and constant encodings; current v2 type section is fixed to two types.
- runtime_mxbc_v2 has no String representation, allocation API, String operations or String ABI.

Conclusion: lexer/parser groundwork exists. Semantic typing, typed IR/CFG, constant serialization, runtime values and ABI do not.

## 2. Proposed value model — not frozen
Owned immutable value:
- data: pointer/reference to byte buffer
- byte_length: explicit unsigned byte count
- runtime-internal ownership token/allocator identity
- normalization/canonicalization version if it affects semantic identity

Borrowed view:
- retains owner for full borrow lifetime
- start/end byte offsets, read-only
- offsets align to UTF-8 scalar boundaries
- cannot outlive owner; use region/borrow checking or retained owner handle

Mutable builder:
- separate handle from immutable String
- append checks overflow and maximum size before mutation
- freeze creates immutable snapshot; later writes cannot mutate earlier snapshots

Final ownership strategy (reference counting, tracing GC, region/arena, or move semantics) is undecided. Raw pointer ownership transfer is not a stable ABI.

## 3. Unicode and UTF-8 rules requiring decision
Proposed initial rule:
- Valid Unicode scalar sequence encoded as strict UTF-8.
- NFC normalization at String construction boundaries.
- Equality compares canonical normalized bytes; no locale-sensitive comparison or implicit case folding.
- Concatenation joins scalar sequences then normalizes the combined result to NFC; composition can occur across the join boundary.
- Length is explicitly byte_length. Do not conflate bytes, Unicode scalar count and grapheme clusters.
- Embedded U+0000 policy must be explicit; pointer+length can represent it, C-string APIs cannot.
- Invalid UTF-8, unpaired surrogate input, integer overflow and over-limit allocation fail closed.
- Unicode normalization version must be pinned or its semantic identity impact documented.

The V0.7 Python reference model uses NFC and a 65,536-byte limit. It is reference semantics only. Important boundary case: normalize the combined concatenation before applying the final canonical byte limit, while using overflow-safe preflight checks.

## 4. Lexer/parser integration
The lexer currently decodes five escape forms. Before native integration decide:
- whether Unicode scalar escapes are in scope (default no);
- whether literal spelling and decoded bytes are both retained in provenance;
- treatment of raw vs escaped controls;
- source UTF-8 byte offsets for escape diagnostics;
- whether 65,536-byte limit applies to source spelling, decoded bytes, normalized bytes or all three.

Conformance vectors:
1. Empty, ASCII, Bengali, Arabic and mixed-script literals.
2. Each supported escape and each invalid escape.
3. Unterminated literal, raw newline/control, invalid scalar/surrogate and NFC rejection.
4. max-1, max, max+1 decoded UTF-8 byte boundaries.
5. Source spans after multibyte characters and escapes.
6. Multilingual adapter leaves literal contents unchanged.

## 5. Compiler/type-check integration
Future feature branch requirements:
- String is a distinct semantic type; never alias to Int/Bool.
- Define parameter, return, local, assignment and function-call rules.
- Define immutability and explicit builder operations.
- Reject unsupported arithmetic/ordering at compile time.
- Specify String equality and concatenation.
- Version String type identity in semantic digest.
- Typed IR represents ownership/borrow effects if required.
- CFG verifier proves borrowed-view lifetime/owner availability across branches and calls.

Acceptance:
- String arguments/returns/locals accepted only when feature is enabled.
- Int↔String and Bool↔String mismatch rejected.
- String/String equality accepted; mixed equality rejected.
- String concatenation returns String.
- Borrowed view cannot escape owner scope or return without ownership transfer.
- Builder mutation cannot alter immutable snapshots.
- Invalid programs produce no artifact.

## 6. Runtime operations and ABI
Operations to specify, not v2 opcode assignments:
- create/constant load, equality, concatenation, byte length, borrow/slice, builder create/append/freeze, deterministic release/drop or region exit.
ABI proposal:
- read-only borrowed pair (data pointer, byte_length), plus explicit external lifetime/owner contract.
- owning transfer requires allocator/owner token and exactly-once transfer/release.
- no implicit NUL termination.
- pointer not retained beyond borrow lifetime.
- allocation failure becomes defined runtime error; no partially initialized value escapes.

## 7. MXBC v2 compatibility boundary
Current MXBC v2 uses fixed Int/Bool type IDs and constant encodings and a fixed two-type section. String would require type metadata, constant representation and runtime operations; it is not an additive no-op.
Do not add String IDs, opcodes, string-pool sections, operand layouts or alter v2 decoder/encoder/runtime in this prep branch.
Safe sequence:
1. Complete and approve language/runtime specification.
2. Design separately versioned future artifact contract (new major or explicit feature-negotiated format).
3. Preserve v2 golden corpus proving old artifacts remain byte-identical and executable.
4. Implement new codec/VM in separate modules and branch.
5. Differential-test and fuzz malformed artifacts before any promotion.

## 8. Ownership and memory safety conformance matrix
- invalid, overlong, surrogate and out-of-range UTF-8 encodings;
- truncation at every byte boundary;
- valid/invalid code-point slice boundaries;
- view owner lifetime and use-after-owner rejection;
- immutable aliasing and builder snapshot isolation;
- allocation overflow, max-size boundary and injected allocation failure;
- concatenation normalization across composition boundaries;
- embedded NUL/control behavior;
- ABI borrow duration and ownership transfer misuse;
- deterministic equality/digest across pinned Unicode version.

No native runtime or ABI is implemented by this document.
