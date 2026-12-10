# MX-ATOM v0.6 — Native Semantic Model

Status: EXPERIMENTAL implementation branch; no permanent contract freeze.

## Semantic identity model

The v0.6 prototype separates four identities:

- **Node ID**: deterministic structural path + node kind. It is independent of source spelling and source spans.
- **Binding ID**: deterministic function/scope path + declaration ordinal/kind. A name reference resolves to a Binding ID; spelling is retained only in provenance.
- **Scope ID**: deterministic structural scope path and scope kind. Function, function-body, branch, while-body, for-loop, and for-body scopes are represented separately.
- **Type ID**: namespace-separated SHA-256 identity for the current executable primitive types Int and Bool.

All IDs are experimental v0.6 identifiers, not frozen compatibility contracts.

## Semantic digest and source provenance

The semantic model is serialized as canonical UTF-8 JSON (sorted object keys, compact separators, no NaN) and hashed with SHA-256. It contains canonical node, binding, scope, function-signature, and type identities. Source spelling and source spans are excluded.

A separate provenance digest includes source SHA-256, explicit language mode, node/binding spelling, and original UTF-8 source spans (offsets, line and columns). Thus a spelling or location change can change provenance without changing semantic identity.

## Typed semantic model

The builder resolves every Name to a Binding ID and every Call to a function ID. Function parameter and return types have explicit Type IDs. Let/Assign/Return, If/While/For, arithmetic/comparison, and function-call nodes are represented in typed semantic IR. The existing type checker validates definite return, unreachable statements, type mismatch, and lexical scope. The backend is still the existing v0.5 adapter and existing verified CFG/MXBC v2/VM path.

## Compiler integrity and source provenance

The v0.6 pipeline first runs the shared type checker and semantic builder; invalid programs fail before backend artifact creation. It then compiles with the existing v0.5 backend, decodes the MXBC v2 artifact, and independently lowers the original AST through an instrumented subclass of the existing CFG lowerer.

The original-source CFG is verified and structurally aligned against the decoded artifact CFG: function/type/local layouts, block IDs, instruction counts, opcodes, operands, call target ordinals, and terminators must match. Each emitted CFG instruction and terminator is mapped to a canonical AST Node ID and its original UTF-8 source span. The sidecar records the global MXBC instruction index, function index, block, local instruction index, opcode, Node ID, and source span. A deterministic source-map digest binds the sidecar to the source SHA and artifact digest.

The source map is deliberately a sidecar rather than an embedded MXBC debug section. This preserves byte-identical MXBC artifacts across equivalent Bengali, Arabic, and English source programs while retaining per-source provenance. Consumers must store the source map alongside the corresponding source and artifact.

Tests assert one-to-one mapping coverage for every emitted instruction/terminator and verify that each mapped Node ID exists in the semantic provenance table. This establishes source provenance for the supported Int/Bool AST/CFG/MXBC subset; it is not a formal semantic-preservation proof for arbitrary programs.
## Supported subset

Int, Bool, function signatures, parameter/local bindings, branch and loop scopes, arithmetic/comparison, calls, and verified MXBC v2 execution. String remains unsupported.
