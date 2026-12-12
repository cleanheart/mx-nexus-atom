# ATOM Native Compiler & Bytecode Specification v0.1 (Mirror)

Status: IMPLEMENTATION DRAFT — Mirror only. This specification is not yet a stable language standard.
Mission: MX-ATOM-NATIVE-COMPILER-P0-001
Base audited: main @ 10851ece0c7def258e8570d77eb39dc1b571edf4

## 1. Scope and non-goals

This version compiles only the existing, deliberately narrow ATOM v0.1 operation SUM_EVEN. It is a real source-to-bytecode vertical slice, not a general-purpose language. It does not claim loops, functions, modules, strings, files, networking, concurrency, garbage collection, optimization, or native machine-code generation.

The bootstrap compiler is Python for now. The long-term self-hosting target is an ATOM implementation that can compile the same documented subset without changing its meaning. The bootstrap implementation remains replaceable and is not the language definition.

## 2. Pipeline contract

UTF-8 source text -> Lexer (NFC, source offsets, deterministic tokens)
-> Parser (strict ordered declarations; AST/program object)
-> Semantic validation and typed IR
-> Bytecode emitter
-> MXBC v1 artifact
-> isolated deterministic VM
-> result + execution trace

Each stage must reject malformed or unsupported input. No stage may infer a missing declaration or silently coerce types. Optimizations are prohibited until equivalence tests exist.

## 3. Bytecode v1 binary format

All multibyte integers are unsigned big-endian.

| Field | Size | Rule |
|---|---:|---|
| Magic | 4 bytes | ASCII MXBC |
| Major | 1 byte | 1 |
| Minor | 1 byte | 0 |
| Flags | 2 bytes | Must be zero in v1 |
| Payload length | 4 bytes | Must equal 2 |
| Payload | 2 bytes | 0x01 0xFF |
| Payload digest | 32 bytes | SHA-256 of payload |

Total canonical artifact length: 46 bytes.

Opcode 0x01 = SUM_EVEN over the one bounded List<Int> input supplied to the VM.
Opcode 0xFF = HALT/return. It must occur exactly once and as the final opcode.
No operands, jumps, dynamic loading, host calls, imports, filesystem, network, process, reflection, or plugin instructions exist in v1.

The bytecode is canonical: one semantic operation has one valid byte representation. Unknown opcodes, alternate flags, wrong length, invalid version, trailing bytes, missing/extra HALT, or digest mismatch must fail closed.

## 4. Runtime contract

Input must be an exact Python list at the bootstrap boundary, at most 10,000 items. Every item must have exact type int (bool is forbidden) and absolute value <= 10^15. The VM returns the sum and the ordered tuple of even values. Empty input returns zero and an empty tuple.

The VM has no ambient I/O capabilities. The current instruction budget is exactly two decoded instructions. There is no memory allocation controlled by bytecode. Runtime errors are deterministic and typed. This is an isolated deterministic evaluator, not yet a process/OS sandbox.

## 5. Determinism and provenance

Same source and compiler version must produce identical bytes. Artifact digest is SHA-256 over the complete artifact; payload digest is separately stored in the header. A digest proves byte identity, not source truth, authorship, correctness, or scholarly validity.

Compiler output must retain source digest and compiler version in an external build report; those values are not executable bytecode metadata in v1.

## 6. Compatibility and evolution

Major version changes may alter semantics or layout. Minor version changes may add only backward-compatible metadata/instructions; v1 runtime must reject unknown minor versions rather than guess. Opcode assignments are permanent once a version is declared stable. No v1 artifact is stable until independent review and reproducible-build tests pass.

## 7. Native machine-code backend

Deferred. It requires a declared target triple, calling convention, object format, relocation model, ABI contract, register/stack discipline, and semantic-equivalence tests against the VM. It must not be conflated with portable bytecode.

## 8. Self-hosting gate

Self-hosting is not reached by merely running an ATOM program. It requires:
1. An ATOM-written compiler for the declared subset.
2. Bootstrap compiler compiles that ATOM compiler source.
3. The resulting compiler compiles the same source again.
4. Independent clean builds produce byte-identical artifacts or a documented, justified reproducibility exception.
5. Differential test vectors prove bootstrap and self-hosted outputs have equivalent semantics.
6. No unsupported feature is silently accepted.

## 9. Acceptance gates

- Lexer/parser/IR/semantics unit and negative tests.
- Bytecode encode/decode canonicality and corruption tests.
- End-to-end source -> bytecode -> VM tests.
- Determinism and resource-boundary tests.
- Full repository regression suite.
- Independent review.
- Mirror-only evidence report with source hashes, test run ID, logs, artifact digest, and unresolved blockers.

Until all gates pass, status remains EXPERIMENTAL / NOT RELEASED.
