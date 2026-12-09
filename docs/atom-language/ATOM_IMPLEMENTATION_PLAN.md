# ATOM Implementation Plan

**Mission:** MX-ATOM-LANGUAGE-MISSION-001  
**Status:** active draft; based on source audit.

## Existing implementation to preserve

| Component | Existing path | Audit finding |
|---|---|---|
| v0.1 lexer | mx/lexer.py | Narrow Arabic keyword/ASCII identifier scanner; NFC and source bounds |
| v0.1 parser/evaluator | mx/native.py | Exactly seven declarations; SUM_EVEN only |
| v0.1 language entry | mx/atom_language.py | Bismillah admission and source digest wrapper around legacy parser |
| v0.1 IR/semantics | mx/ir.py, mx/semantics.py | Narrow typed operation |
| v0.2 lexer | mx/lexer_v2.py | Unicode-aware scanner; baseline continuation accepted L/N but omitted combining marks |
| v0.2 parser | mx/parser_v2.py | Recursive-descent declarations + Pratt expressions |
| v0.2 AST | mx/ast_v2.py | Immutable dataclass nodes and source spans |
| v0.2 type checker | mx/typecheck_v2.py | Int/Bool signatures, lexical scopes, control-flow checks |
| v0.2 linear IR | mx/ir_v2.py, mx/compiler_v2.py | Small expression/function execution subset |
| v0.2 structured compiler | mx/control_flow_compiler_v2.py | If/else, while, for lowered to CFG |
| v0.2 verifier | mx/control_flow_v2.py | CFG structure, stack type and initialized-local analysis |
| MXBC v2 | mx/bytecode_v2.py | Canonical sectioned encoding/decoding and verification |
| v0.2 VM | mx/runtime_v2.py, mx/runtime_mxbc_v2.py | Bounded execution and checked Int arithmetic |
| CI | .github/workflows/atom-compiler-ci.yml | Full unittest discovery plus compatibility and MXBC contract checks |

## Immediate implementation in this mission

1. Extend v0.2 identifier continuation to include Unicode Mark characters (General Category M) after a valid letter/underscore start.
2. Add Bengali and Arabic identifier tests using vowel signs/harakat.
3. Prove the names survive parse, type check, compile, and runtime execution.
4. Add the six requested language design deliverables.
5. Run focused language tests and the repository ATOM compiler CI on the exact feature-branch commit.
6. Preserve v0.1 files, MXBC v1, MXBC v2 contract, compiler/VM behavior, and all existing concept IDs.

## Next implementation increments

### LEX-02 — Unicode and lexical safety
- explicit Unicode version/provenance;
- reserved word table;
- confusable/mixed-script diagnostics;
- source-span mapping tests;
- comments, whitespace, bidi and control corpus.

### AST-01 — canonical representation
- canonical AST serializer;
- semantic digest excluding source spans and frontend-specific spellings;
- schema/version for AST serialization;
- source map retained separately.

### SEM-01 — semantic core
- explicit name resolution and declaration rules;
- exact Int/Bool semantics;
- definite-return and unreachable-code rules;
- effect/capability annotations before any host I/O is introduced.

### FRONTEND-BN / FRONTEND-AR
- localized token tables and grammar adapters;
- native-script examples and paired conformance fixtures;
- diagnostics in source language;
- semantic equivalence checks against reference frontend.

### TYPE-DATA-01
- String, Byte, List<T>, Array<T>, Record, Enum, Option<T>, Result<T,E>;
- memory/ownership, encoding, equality, iteration and serialization semantics before implementation.

### MODULE-01
- module declarations, imports, visibility, package identity and lockfile;
- deterministic dependency graph;
- no network dependency resolution during compilation by default.

### BACKEND-01
- retain MXBC VM as semantic reference;
- define target triple, ABI, object format, relocation and debug/unwind contracts;
- native backend only after differential equivalence suite exists.

### SELFHOST-01
- ATOM-written lexer/parser/compiler for a declared subset;
- bootstrap and second-generation compilation;
- deterministic artifact comparison and independent clean builds.

## Required test matrix

| Layer | Positive tests | Negative/boundary tests |
|---|---|---|
| Lexer | Latin/Bengali/Arabic identifiers, operators, locations | invalid NFC, mark at start, bidi controls, malformed literals |
| Parser | functions, calls, precedence, if/while/for | missing delimiters, duplicate functions, malformed expressions |
| AST | stable nodes and spans | invalid span/serialization shape |
| Type | Int/Bool, exact calls, scopes | mismatched types, unknown names, bad return |
| Semantic | definite return, lexical scope | unreachable code, scope leak, invalid conditions |
| CFG/IR | structured branches and loops | invalid targets, stack mismatch, uninitialized locals |
| MXBC | canonical encode/decode and execution | digest corruption, bad section, unknown opcode |
| Runtime | expected result and trace | overflow, divide-by-zero, budget/depth exhaustion |
| Compatibility | v0.1 and MXBC v1 unchanged | cross-version artifact rejection |
| Multilingual | same semantic digest across frontends | ambiguous/mixed-script spoofing |

## Change-control constraints

- Work only on the feature branch.
- Do not edit main, production compiler/VM, or frozen MXBC contracts.
- Do not delete or rename existing source, concept IDs, or evidence.
- Do not merge, release, deploy, or promote.
- Specialist review is optional and not a gate for this phase.
