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

## Integrity boundary and known limitation

The v0.6 prototype preserves source spans on semantic nodes and bindings in a separate provenance table. The current v0.2 CFG and MXBC v2 lowering path does not carry a complete per-instruction semantic-node provenance map; this is a known Gate C limitation and must not be marked fully passed until a verified source-to-CFG/bytecode map exists. No MXBC v2 changes are made.

## Supported subset

Int, Bool, function signatures, parameter/local bindings, branch and loop scopes, arithmetic/comparison, calls, and verified MXBC v2 execution. String remains unsupported.
