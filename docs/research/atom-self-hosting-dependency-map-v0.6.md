# ATOM Self-hosting Foundation — v0.6 Dependency Map

Status: staged bootstrap research; Python bootstrap remains authoritative.

## Capability dependencies

1. Deterministic source ingestion and Unicode lexer.
2. Parser and canonical AST data model.
3. Type identity, function signatures, bindings, and lexical scopes.
4. Expression and statement semantic analysis.
5. Control-flow graph construction and verification.
6. Typed IR serialization and deterministic digest.
7. Byte-level artifact emission and integrity checks.
8. Runtime invocation, diagnostics, and source maps.
9. Build orchestration, filesystem access, module loading, and reproducible bootstrap workflow.

## Current ATOM capability assessment

| Capability | Current evidence | Self-hosting status |
|---|---|---|
| Functions and typed parameters | v0.2 parser/type checker/VM | available in subset |
| Int/Bool expressions and comparisons | compiler and runtime tests | available |
| If/else and loops | verified CFG compiler | available in subset |
| Function calls | MXBC v2 runtime | available |
| Strings and source/file I/O | no native String runtime or I/O contract | blocker |
| Arrays/collections and structured records | no stable general-purpose native collection model | blocker |
| Byte buffers and binary emission | no source-level byte/array APIs | blocker |
| Modules/imports/build system | not yet implemented as native ATOM semantics | blocker |
| Rich diagnostics/source maps | external Python compiler infrastructure | partial |
| Compiler bootstrap/reproducible self-build | not implemented | blocker |

## Executable prototype

examples/self_hosting_v06/operator_type_checker.atom implements a small operator-result type checker in ATOM itself. It maps operator/type codes to an inferred result type and rejects invalid combinations. The v0.6 compiler compiles it to verified MXBC v2 and the existing VM executes it with several argument combinations.

This is a real self-hosted semantic-analysis component prototype, not a self-hosted compiler. It demonstrates that a bounded compiler component can be authored and executed in ATOM, while source parsing, artifact emission, I/O, and build orchestration remain external.
