# MX-ATOM-V0.5-CORE-001 — Discovery and Design Record

Status: IMPLEMENTATION IN PROGRESS — Mirror feature branch only.
Base: `3fb40cabbbf7a0618df8e588e2d96dc2053678cf`
Branch: `mission/atom-v0-5-core-001`

## Discovery findings

1. The repository already has an additive v0.4 semantic layer, multilingual parser adapters, a verified CFG compiler, MXBC v2 encoder/decoder, and VM. These are reusable building blocks, not yet a single native semantic contract.
2. `frontends_v03.parse_multilingual` maps the three explicit language modes into the same immutable v0.2 AST classes. Its canonical AST helper alpha-normalizes local and function names and omits source spans.
3. `semantic_core_v04.analyze_native` emits source-specific declaration names and path/index-derived IDs. It is useful for diagnostics but is not sufficient as the cross-language identity contract.
4. MXBC v2 currently has only Int and Bool type IDs. String parsing/inference must not be represented as supported runtime behavior.

## v0.5 semantic model proposal (experimental)

- Grammar owns token boundaries, precedence, syntactic form, explicit language mode, and the exact mapping from localized keywords/types/digits/punctuation to shared AST constructors.
- Semantic rules own name binding, declaration identity, type identity, scope, mutability, function signatures, expression typing, control-flow validity, and the validity of executable lowering.
- Canonical identity is alpha-normalized AST structure plus resolved semantic binding and canonical type identity. Source spelling, comments, whitespace, and source spans are excluded; source locations are retained in a separate diagnostic/source map.
- Ambiguous or mixed language-mode keywords are rejected. The compiler never guesses a language mode.
- Typed CFG is the v0.5 typed executable IR boundary. Existing CFG verification and MXBC v2 encoding remain authoritative; no bytecode contract changes are proposed here.

## Current implementation boundary

`mx/semantic_core_v05.py` is an additive experimental adapter. It performs explicit-mode parsing, type checking, span-free canonicalization, deterministic digests, verified CFG lowering, MXBC encode/decode verification, and VM execution. This first vertical slice is deliberately Int/Bool only.

## Self-hosting path

1. Stabilize semantic identities, canonical serialization, binding and type rules.
2. Specify a minimal ATOM subset capable of expressing data structures, functions, control flow, and byte-level artifact emission.
3. Implement a compiler for that subset in ATOM.
4. Bootstrap with the existing external compiler, then compile the ATOM compiler with itself.
5. Require clean reproducible builds and differential semantic tests before claiming self-hosting.

This record is a design/evidence artifact, not a permanent language contract or owner-approved freeze.
