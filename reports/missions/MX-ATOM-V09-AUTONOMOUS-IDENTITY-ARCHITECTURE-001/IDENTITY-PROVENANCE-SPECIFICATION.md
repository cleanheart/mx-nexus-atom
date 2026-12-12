# MX-ATOM v0.9 Stable Identity and Provenance Specification

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation snapshot SHA: c830944361066c5048ea856b7dfb733843e60581
Branch: mission/atom-v0-9-adversarial-graph-invariants-001

## 1. Identity domains

Three different identifiers must not be conflated:

1. Stable Function Identity: identifies a source-level function declaration across declaration-order changes.
2. AST Function Node Identity: identifies the parsed Function declaration node and is derived from the stable Function Identity.
3. MXBC Function ID: zero-based ordinal local to one MXBC v2 artifact, required by the frozen v2.0 contract.

The backend symbol is a deterministic textual transport form of the Stable Function Identity. It is not the source display name and is not the numeric MXBC Function ID.

## 2. Stable Function Identity v1

Canonical JSON object:
- schema = ATOM.FUNCTION.IDENTITY
- version = 1
- module_id = ATOM.MODULE.ROOT.V1
- qualified_name = source function name normalized to Unicode NFC; case is preserved
- parameter_type_ids = ordered canonical type identifiers

Canonical serialization is UTF-8 JSON, sorted object keys, no insignificant whitespace, no NaN. Identity is ATOM.FN.V1: followed by lowercase SHA-256 hex.

Function body, declaration ordinal, source offset, local variable names, return type and call edges are excluded from declaration identity. Return type and parameter types are still checked as ABI attributes in provenance. The current language has one global function namespace and no module declarations or overloads. The root module ID is a deliberate explicit placeholder, not a claim that module resolution exists.

AST Function Node ID:
ATOM.AST.FN.V1: + SHA-256(canonical([stable_function_id, "FunctionDeclaration"])).

## 3. Call occurrence and graph identity

Each Call occurrence has:
- occurrence_id derived from caller stable ID, Call kind and function-local structural path
- caller_function_id
- target_function_id
- argument_count
- structural_path
- source_span

The call occurrence ledger is a multiset. A directed semantic graph is the set of unique (caller_function_id, target_function_id) pairs. Therefore:
- AST Call Node count = occurrence ledger cardinality.
- Decoded CALL occurrence count = decoded instruction occurrence cardinality.
- Unique graph edge count = deduplicated caller/target pair count.

SCC membership uses only unique edges. Duplicate calls must never create new SCC edges, but must remain present in occurrence parity.

## 4. Backend symbol and MXBC v2

Backend symbol grammar:
$atom$fn$v1$<64 lowercase hexadecimal characters>

The digest suffix is the Stable Function Identity digest. The v0.9 backend rewrites only Function declaration names and Call targets to these symbols. Local variable names are not rewritten by this mechanism.

MXBC v2.0 remains unchanged:
- Function IDs remain zero-based source declaration order.
- Function records remain in Function-ID order.
- CALL still carries numeric Function ID and argc.
- Function names remain UTF-8 NFC unique strings.
- No new section, field, opcode, DEBUG payload or header version is introduced.

The backend Function ID is an artifact-local locator. It is not used to derive the Stable Function Identity. During verification, the locator is resolved by backend symbol, then checked against the source declaration order required by the frozen contract. A raw Function Record permutation inconsistent with source order is rejected. Recompiling source with a different declaration order is valid and preserves Stable Function IDs while assigning new artifact-local Function IDs.

## 5. Manifest schema v1

Sidecar filename convention: .mxid.json
Schema: ATOM.MXBC.IDENTITY-BINDING
Version: 1

Top-level fields:
- schema
- version
- identity_schema
- identity_version
- module_id
- entry_function_id
- language
- source_sha256
- mxbc_sha256
- functions
- call_occurrences
- unique_call_edges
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

Function records are sorted by stable_function_id. backend_function_id is a checked artifact-local locator. The verifier rejects duplicate/missing/unknown identity, duplicate backend symbols, duplicate/out-of-range backend IDs, wrong source names, wrong ABI signatures, wrong entry identity, and order violations.

manifest_sha256 is SHA-256 over canonical JSON with manifest_sha256 omitted. The exact source bytes and MXBC bytes are independently hashed and compared with source_sha256 and mxbc_sha256.

## 6. Decoder verification algorithm

Given exact source bytes, exact MXBC bytes and manifest:
1. Require canonical UTF-8 JSON, no duplicate JSON keys, exact top-level and function-record fields, supported schema/version and valid types.
2. Recompute the manifest digest.
3. Verify source and MXBC SHA-256 values.
4. Parse/type-check source and independently recompute stable Function IDs and Call occurrences.
5. Decode and verify MXBC v2.0.
6. Bind decoded Function records by their opaque backend symbols, not by source-name list position.
7. Recompute each symbol from its source Stable Function Identity and verify the full ABI signature.
8. Check each backend_function_id is unique, points to the same decoded symbol and matches the source-order ordinal mandated by v2.0.
9. Verify decoded entry identity.
10. Resolve every numeric CALL target to a decoded Function record, then to Stable Function Identity through the verified symbol binding.
11. Compare source and decoded CALL occurrence multisets, argc and unique identity-level graph edges.
12. Fail closed on every mismatch.

The verifier uses numeric source order only to enforce the frozen MXBC v2.0 serialization rule. It does not use source order to generate, recover or compare stable identities.

## 7. Integrity versus authenticity

SHA-256 establishes content integrity and exact source/artifact linkage. It is not a signature and does not prove who created the package. An attacker able to replace source, binary and manifest together can create a new internally consistent package. Trusted CI provenance, signed attestations and signer identity remain separate security controls. M2 Trusted Workflow Anchor and M2 External Attestation remain independently PARTIAL.

## 8. Known boundaries

- The current language has no module/import declarations or overloads; true cross-module namespace collision is not source-testable yet.
- The sidecar must be retained with the binary. The raw MXBC v2.0 decoder alone cannot recover the source display name or full source provenance.
- The v0.9 identity manifest covers function declarations and call occurrences. It does not yet replace the full v0.6 instruction-by-instruction source-map/provenance chain for every emitted non-CALL instruction. This is an explicit remaining scope item, not a completed claim.
- Backend symbols are opaque diagnostic names; tools should display source names from a verified manifest.
