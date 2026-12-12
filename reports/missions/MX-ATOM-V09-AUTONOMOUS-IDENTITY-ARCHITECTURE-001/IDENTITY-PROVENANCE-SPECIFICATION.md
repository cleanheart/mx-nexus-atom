# MX-ATOM v0.9 Stable Identity and Provenance Specification

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be
Branch: mission/atom-v0-9-adversarial-graph-invariants-001

## 1. Identity domains

Three different identifiers must not be conflated:
1. Stable Function Identity: identifies a source-level function declaration across declaration-order changes.
2. AST Function Node Identity: identifies the parsed Function declaration node and derives from Stable Function Identity.
3. MXBC Function ID: zero-based ordinal local to one MXBC v2 artifact, required by frozen v2.0.

The backend symbol is a deterministic textual transport form of Stable Function Identity. It is not the source display name and not the numeric MXBC Function ID.

## 2. Stable Function Identity v1

Canonical JSON object:
- schema = ATOM.FUNCTION.IDENTITY
- version = 1
- module_id = ATOM.MODULE.ROOT.V1 (the language has no module declarations yet)
- qualified_name = source function name normalized to Unicode NFC; case is preserved
- parameter_type_ids = ordered canonical parameter type identifiers

Canonical serialization is UTF-8 JSON, sorted object keys, no insignificant whitespace, no NaN. Identity is ATOM.FN.V1: followed by lowercase SHA-256 hex.

Function body, declaration ordinal, source offset and local variable names are excluded. Return type is not part of the symbol key; full parameter/result ABI signature remains a binding attribute and is checked against decoded Function Records. Current language rejects duplicate names; duplicate canonical keys are rejected. Future overload rules require a versioned identity schema.

AST Function Node ID:
ATOM.AST.FN.V1: + SHA-256(canonical([stable_function_id, "FunctionDeclaration"])).

## 3. Call occurrence and graph identity

Each Call occurrence has occurrence_id, caller_function_id, target_function_id, argument_count, structural_path and source_span.

The occurrence ledger is a multiset. The semantic graph is the set of unique (caller_function_id, target_function_id) pairs. Therefore AST Call Node count, decoded CALL occurrence count and unique graph edge count are separate invariants. SCC uses unique edges; occurrence parity preserves duplicates.

## 4. Backend symbol and MXBC v2.0

Backend symbol grammar:
$atom$fn$v1$<64 lowercase hexadecimal characters>

The digest suffix is the Stable Function Identity digest. v0.9 rewrites only Function declaration names and Call targets to these symbols; local names are not rewritten.

MXBC v2.0 remains unchanged:
- Function IDs remain zero-based source declaration order.
- Function records remain in Function-ID order.
- CALL still carries numeric Function ID and argc.
- Function names remain UTF-8 NFC unique strings.
- No new section, field, opcode, DEBUG payload or header version is introduced.

The backend Function ID is an artifact-local locator. It is not used to derive stable identity. Verification resolves the record by backend symbol, then checks the locator against source declaration order mandated by the frozen contract. A raw Function Record permutation inconsistent with source order is rejected. Recompiling a declaration-order permutation is valid and preserves stable identities while assigning new local IDs.

## 5. Manifest schema v1

Sidecar filename convention: .mxid.json
Schema: ATOM.MXBC.IDENTITY-BINDING
Version: 1

Top-level fields:
- schema, version, identity_schema, identity_version, module_id
- entry_function_id, language
- source_sha256, mxbc_sha256
- functions, call_occurrences, unique_call_edges
- manifest_sha256

Function binding record:
- stable_function_id
- ast_function_node_id
- source_qualified_name
- backend_symbol
- parameter_type_ids
- return_type_id
- source_span
- backend_function_id

Function records are sorted by stable_function_id. backend_function_id is only a checked artifact-local locator. The verifier rejects duplicate/missing/unknown identities, duplicate backend symbols, duplicate/out-of-range backend IDs, wrong source names, wrong ABI, wrong entry, and order violations.

manifest_sha256 is SHA-256 over canonical JSON with manifest_sha256 omitted. Exact source bytes and MXBC bytes are independently hashed and compared with source_sha256 and mxbc_sha256.

## 6. Decoder verification

1. Require canonical JSON, no duplicate JSON keys, exact fields and supported schema/version.
2. Verify manifest digest.
3. Verify source and MXBC SHA-256.
4. Parse/type-check source and recompute stable Function IDs and Call occurrences.
5. Decode and verify MXBC v2.0.
6. Bind decoded Function Records by opaque backend symbol, not source-name list position.
7. Recompute each symbol from source identity and verify ABI.
8. Check each backend_function_id is unique, points to the same decoded symbol and matches source-order ordinal required by v2.0.
9. Verify decoded entry identity.
10. Resolve each numeric CALL target to a decoded record, then to stable identity through verified binding.
11. Compare source and decoded CALL occurrence multisets, argc and unique identity-level graph edges.
12. Fail closed on mismatch.

Numeric source order is used only to enforce frozen serialization rules, not to generate or recover stable identity.

## 7. Integrity versus authenticity

SHA-256 establishes content integrity and exact source/artifact linkage. It is not a signature and does not prove who created the package. An attacker able to replace source, binary and manifest together can create a new internally consistent package. Trusted CI provenance and signed attestations remain separate. M2 Trusted Workflow Anchor and M2 External Attestation remain independently PARTIAL.

## 8. Known boundaries

- Current language has no module/import declarations or overloads.
- Sidecar must be retained with the binary; raw MXBC v2.0 alone cannot recover source display name or complete source provenance.
- v0.9 manifest covers Function declarations and Call occurrences. It does not yet replace the full instruction-by-instruction source map for every non-CALL instruction.
- v0.9 backend names are opaque; tooling must use a verified manifest for source display names.
