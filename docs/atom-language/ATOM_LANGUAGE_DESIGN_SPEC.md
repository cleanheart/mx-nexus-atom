# ATOM Language Design Specification

**Mission:** MX-ATOM-LANGUAGE-MISSION-001  
**Specification ID:** ATOM-LANG-SPEC-001  
**Version:** 0.1-draft  
**Status:** EXPERIMENTAL DESIGN — Mirror/feature branch only  
**Baseline audited:** ATOM v0.1 on main @ 7f2d7894e438123684e755031c279aa95191b69a; additive v0.2 implementation on mission/atom-p0-011-continuous-repair-001 @ b4e582decbdd0ec49750f44e814695a42b47f928

## 1. Purpose and language identity

ATOM is intended to be an independent, general-purpose, statically typed programming language for deterministic software, agent orchestration, automation, and systems that must be inspectable and verifiable.

ATOM is not defined by the language used to bootstrap its first compiler. The current compiler implementation is Python-based bootstrap tooling; Python is an implementation vehicle, not ATOM syntax, semantics, runtime identity, or a required dependency of future ATOM programs. The long-term objective is a self-hosted ATOM compiler and runtime with a documented native execution target.

ATOM source must be human-readable and machine-precise. Natural-language meaning must never be guessed by the compiler. A source program has one explicitly defined parse, type, and execution meaning or it is rejected.

## 2. Design principles

1. **Semantic precision:** every valid construct has one defined meaning.
2. **Explicitness:** types, entry points, module boundaries, effects, and conversions are declared.
3. **Fail closed:** unsupported syntax, types, opcodes, Unicode controls, or artifacts are rejected.
4. **Readable source:** identifiers may use supported Unicode scripts; syntax remains structurally unambiguous.
5. **One semantic core:** language frontends lower into one canonical AST, type system, IR, and runtime.
6. **Determinism:** equal source plus equal compiler version and declared options produce equivalent typed IR and deterministic artifacts.
7. **Compatibility:** v0.1 and MXBC v1 remain isolated; later language versions are additive unless an explicitly approved major-version boundary says otherwise.
8. **Capability safety:** no implicit file, network, process, environment, reflection, or host access.
9. **Resource bounds:** compilation and execution enforce source, nesting, stack, call-depth, and instruction limits.
10. **Evidence:** a digest proves byte identity, not correctness; semantic claims require tests and independent evidence.
11. **Self-hosting:** bootstrap implementation must be replaceable by an ATOM-written compiler without changing the language contract.
12. **Multilingual fairness:** translation of keywords must not change program meaning or silently normalize distinct words into one identifier.

## 3. Language generations and compatibility

### 3.1 ATOM v0.1 — legacy narrow vertical slice

The audited v0.1 source is a seven-line Arabic-labelled declaration form for one bounded SUM_EVEN operation. The legacy scanner accepts ASCII identifiers, decimal integers, a limited Arabic keyword set, and a small operator set. The parser requires the seven declarations in a fixed order. The only supported semantic operation is filtering even integers and summing them. Its bounded input and result are evaluated through a narrow IR and the MXBC v1 path.

This is a real, tested prototype, but it is not a general-purpose language. Its original modules and fixtures remain unchanged.

### 3.2 ATOM v0.2 — additive language-core prototype

The repository contains an additive Unicode-aware lexer, recursive-descent declaration parser, Pratt expression parser, immutable AST, Int/Bool type checker, stack IR, structured CFG compiler/verifier, MXBC v2 codec, and bounded reference VM.

The current v0.2 surface syntax includes functions, typed parameters, local declarations, assignments, returns, arithmetic, comparisons, calls, if/else, while, and counted for loops across the additive modules. The precise executable path depends on the selected compiler: the CFG/MXBC v2 path supports structured control flow; the older linear compiler path supports a smaller subset. The CLI is developed separately and remains an unmerged draft PR.

The lexer can tokenize string literals, but String is not yet a generally supported function parameter, local, or return type in the core type checker/VM. Collections, modules, exceptions, I/O, concurrency, and native machine-code generation are not complete language features.

### 3.3 Version rule

A language feature is not considered implemented merely because a token or AST node exists. It must pass lexer, parser, semantic/type, compiler/IR, artifact, runtime, negative, resource-boundary, and compatibility tests appropriate to that feature.

## 4. Character set, source encoding, and identifiers

### 4.1 Source encoding

- Source files are UTF-8.
- Source text must be valid Unicode scalar text and normalized to NFC at the language boundary.
- The compiler preserves the original source bytes for hashing and diagnostics; it must not silently rewrite the user's file.
- Line endings LF and CRLF are accepted by the v0.2 lexer. Their source spans must be deterministic.
- NUL, unpaired surrogate data, bidi formatting controls, and other disallowed control/format characters are rejected in executable source.
- The v0.2 scanner currently rejects Unicode categories C and Z except ordinary source whitespace. A future language profile must document any narrowly allowed join controls rather than enabling them globally.

### 4.2 Identifier profile

The proposed ATOM identifier profile is:
- Start: underscore or a Unicode Letter (General Category L).
- Continue: underscore or Unicode Letter, Mark, or Number (categories L, M, N).
- Identifiers are NFC-normalized for validation; original spelling is retained for diagnostics.
- An identifier may contain Bengali vowel signs, Arabic combining marks, and other combining marks only after a valid starting character.
- A combining mark cannot begin an identifier.
- The parser recognizes ASCII keywords contextually; a complete reserved-identifier rejection table is a known hardening item.
- Confusable characters from different scripts are not merged. A future linter should warn or reject suspicious mixed-script identifiers under a configurable policy.

This profile is an ATOM language decision, not a claim that visual similarity implies character identity. The implementation must record its Unicode database version in compiler provenance; a Unicode database upgrade requires conformance tests.

## 5. Keywords and operators

The current reference frontend uses these keywords:

- Declarations/functions: fn, let, return
- Control flow: if, else, while, for
- Boolean literals: true, false

The current operator set includes:
- Arithmetic: +, -, *, /, %
- Equality: ==, !=
- Ordering: <, <=, >, >=
- Assignment: =
- Function/type punctuation: ->, :, comma, parentheses, braces, semicolon

Operator precedence, from low to high:
1. Equality and ordering comparisons.
2. Addition and subtraction.
3. Multiplication, division, and remainder.
4. Unary plus and minus.

Binary operators are left-associative in the current parser. Chained comparisons that would create a Bool-to-Int mismatch are rejected by type checking. Logical operators, bitwise operators, ranges, pipeline operators, and user-defined operators are not part of the current executable subset.

## 6. Variables and constants

- A parameter is a function-local binding initialized by the call.
- let name: Type = expression declares a local binding.
- Assignment uses name = expression and must preserve the declared type.
- A local is visible only within its lexical block and nested blocks.
- A declaration in a child block does not escape into a parent or sibling branch.
- Shadowing an existing name in the same visible scope is rejected in the current checker.
- A variable declared by a for initializer is scoped to that loop.
- const is reserved for a future immutable binding feature; it is not currently implemented.
- There is no implicit initialization, implicit conversion, or implicit global variable.

## 7. Data types and type system

### 7.1 Implemented core types

- Int: signed 64-bit integer at the v0.2 VM boundary; overflow traps deterministically.
- Bool: exactly true or false; Bool is not an Int and cannot be used as one.

The current checker recognizes Int and Bool as built-in declaration/signature types. The lexer/parser recognize string literal tokens, and the checker has partial String expression reasoning, but String is not a complete end-to-end core type. It must remain experimental until storage, ABI, bytecode, runtime, and resource semantics are specified and tested.

### 7.2 Future type families

Potential future types, each requiring a separate proposal and tests:
- String: immutable UTF-8 value with explicit length and encoding semantics.
- Byte: unsigned 8-bit value.
- List<T> / Array<T>: bounded homogeneous sequences.
- Option<T> / Result<T,E>: explicit absence and recoverable error values.
- Record / Enum: nominal, versioned data structures.
- Function types: explicit parameter/result signatures.
- Capability types: typed authority for permitted host operations.

No pointer, arbitrary object, dynamic type, or implicit numeric widening is currently defined.

## 8. Expressions and statements

Expressions currently include:
- Integer and Boolean literals.
- Names and function calls.
- Parenthesized expressions.
- Unary + and -.
- Arithmetic and comparison/equality expressions.

Statements currently include:
- let declaration.
- Assignment.
- return.
- if/else with mandatory else.
- while.
- counted for with initializer, Bool condition, and update assignment.

The current parser permits newline and semicolon separators; it is not yet a fully frozen statement-termination standard. A later grammar revision should decide whether a separator is mandatory between adjacent simple statements and introduce a compatibility test before changing behavior.

## 9. Functions and modules

- Top-level functions have a name, typed parameters, explicit result type, and block body.
- Function calls are statically resolved against the program's function signature table.
- Forward calls and recursive calls are represented in the IR; runtime call-depth limits bound recursion.
- Every accepted function must return a correctly typed value on every reachable path.
- A function must not fall through with an implicit value.
- Modules, visibility, imports, package identity, dependency locking, and cyclic-import rules are not implemented yet.

Future module design must include explicit import paths, namespace collision rules, version pinning, deterministic dependency resolution, and no implicit network fetching during compilation.

## 10. Conditions and loops

- if condition must be Bool and both then/else blocks are explicit.
- while condition must be Bool; the body may execute zero or more times.
- for has an initializer, Bool condition, update assignment, and block body.
- break, continue, labelled loops, iterators, generators, and async loops are not currently defined.
- CFG lowering uses explicit blocks and terminators; no implicit fall-through is allowed.
- Execution budgets apply across loop iterations and nested function calls.

## 11. Data structures

No general-purpose user-defined collection or record type is currently implemented in the v0.2 core. The v0.1 List<Int> is a bounded host input contract for the legacy SUM_EVEN evaluator, not proof that ATOM has a native collection type.

Design order:
1. bounded immutable List<T>;
2. fixed-size Array<T>;
3. Record and Enum;
4. Option<T> and Result<T,E>;
5. maps only after deterministic key equality/hash semantics are specified.

All collection semantics must define ownership, mutability, iteration order, bounds, memory limits, and serialization.

## 12. Error handling

Compile-time diagnostics have categories such as lexical, syntax, semantic, type, scope, and control-flow. They carry source spans and human-readable messages.

Runtime errors/traps include type mismatch at the boundary, integer overflow, division by zero, instruction-budget exhaustion, call-depth exhaustion, invalid bytecode, and uninitialized local access.

A future Result<T,E> model is preferred for recoverable application errors. Exceptions, unwinding, destructors, and panic recovery are not currently part of the language. Compiler diagnostics must not be treated as executable values or verification certificates.

## 13. Memory and execution model

The current reference VM uses:
- per-call local slots;
- a bounded operand stack;
- explicit function calls and returns;
- checked signed 64-bit arithmetic;
- an instruction budget shared across nested calls;
- a maximum call depth;
- verified CFG/MXBC before bytecode execution.

The VM has no general heap object model, garbage collector, pointer arithmetic, dynamic library loader, host callback, file/network/process capability, or concurrent scheduler.

Future memory design should begin with value semantics and explicit ownership rules. Borrowing, region allocation, reference counting, or tracing GC must not be selected until use cases and safety invariants are documented. Native backends must preserve the reference VM's observable semantics.

## 14. Semantic rules

1. Parsing does not execute code.
2. Name resolution is lexical and deterministic.
3. Every variable has one declared type.
4. No implicit Int/Bool conversion exists.
5. Arithmetic operands must be Int.
6. Equality operands must have the same supported type.
7. Ordering comparisons require Int operands.
8. A condition must be Bool.
9. A call must match the exact declared parameter count and types.
10. A return expression must match the declared function result type.
11. A function must return on every reachable path.
12. Unreachable statements are rejected.
13. A block owns its local scope.
14. Integer overflow and division by zero trap; they do not wrap or silently coerce.
15. The verifier must validate IR and bytecode before execution.
16. A cryptographic digest establishes byte identity only, not semantic correctness.
17. Unsupported features fail closed.

## 15. Multilingual input strategy

ATOM will have one semantic core and multiple syntax frontends:
- Reference frontend: English/internal syntax, used as the initial grammar oracle.
- Bangla frontend: Bengali keywords and diagnostics.
- Arabic frontend: Arabic keywords and diagnostics, with right-to-left display support.
- Mixed frontend: explicitly specified token-level mixing, not automatic natural-language interpretation.

Each file must declare its language mode explicitly in a future source header or compiler option. The parser must never guess a mode from the first word. Each frontend maps its own reserved words and syntax into the same canonical token/AST representation. Identifiers preserve their original script and spelling.

Equivalent programs in different frontends must produce equivalent canonical AST/typed IR and identical observable behavior. Equivalence is tested with paired fixtures and digest comparison after source-span metadata is excluded from the semantic digest.

Bidi display is a presentation concern; source token order is logical Unicode order. Bidi override/isolate controls are rejected in executable source. Arabic diacritics and Bengali dependent vowel signs are identifier continuation marks, not identifier starts.

The compiler must not translate arbitrary prose into code. Human-language assistance may propose code, but only the formal parser and type checker decide whether it is a valid ATOM program.

## 16. Compiler and runtime architecture

Reference pipeline:

UTF-8 source
→ Unicode/NFC validation and source map
→ explicit frontend selection
→ lexer
→ parser
→ immutable canonical AST
→ name resolution and type checker
→ typed control-flow IR
→ CFG and abstract-state verifier
→ canonical MXBC encoder
→ integrity-checked decoder/verifier
→ bounded reference VM
→ result, diagnostics, trace, and build evidence

The existing bootstrap compiler is Python-based. That is not the language definition and does not make ATOM a Python wrapper. The future native/self-hosted plan is:
1. implement a minimal ATOM-written compiler in the current bootstrap toolchain;
2. compile that compiler with the bootstrap;
3. compile it again with the produced compiler;
4. compare deterministic outputs and differential test vectors;
5. establish a separately specified native backend/ABI;
6. retain MXBC VM as a reference implementation until native equivalence is proven.

The first planned native target is x86-64 Linux; AArch64 Linux is second. Neither native backend is claimed to exist.

## 17. Implementation status and acceptance

Implemented or present in the audited repository:
- v0.1 Arabic-labelled narrow scanner/parser/evaluator and MXBC v1 slice.
- v0.2 Unicode-aware scanner, parser, immutable AST, Int/Bool type checker, stack IR/runtime, structured CFG compiler/verifier, MXBC v2 codec and VM.
- additive compatibility tests and CI workflow.

Partially implemented / experimental:
- String literal scanning and partial expression handling.
- Unicode identifiers without complete combining-mark support at the audited baseline.
- language-neutral core syntax only; localized Bangla/Arabic keyword frontends absent.
- separate CLI work in a Draft PR.

Not implemented:
- complete Bangla/Arabic/Mixed grammar adapters;
- native code generation;
- self-hosted ATOM compiler;
- complete String/collection/module/error/effect systems;
- package manager and stable language standard.

A feature becomes ACCEPTED only when source fixtures, positive and negative tests, type/semantic tests, runtime tests, resource limits, compatibility tests, exact-commit CI, and evidence report all pass. This draft itself does not freeze a public language standard.
