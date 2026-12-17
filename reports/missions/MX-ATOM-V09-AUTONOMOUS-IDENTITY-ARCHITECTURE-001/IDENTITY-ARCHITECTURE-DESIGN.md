# Identity Architecture Design — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Repository: cleanheart/mx-nexus-atom
Design base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e
Working branch: mission/atom-v0-9-adversarial-graph-invariants-001
Status: selected design for mirror implementation; no MXBC v2.0 wire-contract change.

## 1. Requirements

Make Source Function Identity independent of declaration order; preserve the frozen MXBC v2.0 layout; bind decoded functions and CALL targets to stable identities; reject ambiguous/tampered mappings; retain duplicate call occurrences separately from graph edges; and use an independent graph oracle.

## 2. Alternatives

### Design A — Stable Source Identity + Explicit Provenance Sidecar

Generate a canonical stable identity from namespace and symbol key. Carry a versioned provenance sidecar bound to exact source and MXBC hashes. The sidecar explicitly binds stable identity to decoded backend symbol and artifact-local Function ID.

Advantages: no MXBC layout change; explicit audit trail; future external attestation support; v0.6/v0.8 paths can remain compatible.

Risks: two-file artifact package; consumers must retain sidecar; a digest is not a digital signature; decoder verification needs source or independently trusted source digest to recompute identity.

### Design B — Canonical Semantic Identity + Verified Backend Binding

Use a canonical symbol key and stable identity in semantic analysis. Give each backend Function a deterministic symbol derived from that identity, rather than $fnN. The MXBC v2.0 Function name field transports this opaque backend symbol; numeric Function ID remains an artifact-local index. A verifier parses the backend symbol, recomputes identity from source, checks the sidecar binding and checks every decoded function/CALL.

Advantages: decoded v2.0 records retain an identity-bearing backend symbol without changing record shape; function-record reordering does not change symbol; runtime CALL indices remain valid.

Risks: backend names become opaque; debug tooling needs source-name mapping; consumers must not treat numeric IDs or opaque names as user-facing names.

### Design C — Versioned MXBC Function Identity Metadata

Add a versioned identity table or new metadata section to MXBC. Decoder reconstructs identities directly from binary.

Advantages: self-contained binary; natural future module identity.

Risks: incompatible with frozen v2.0 section IDs/layout/decoder rules; requires a new MXBC contract/version and explicit Owner approval; migration and dual-version burden. Not authorized in this mission.

## 3. Selected design — Hybrid B + A

Use stable semantic identities and deterministic opaque backend symbols (B), plus a versioned sidecar provenance manifest (A). Do not change MXBC v2.0 bytes schema, section IDs, Function ID allocation, CALL operand layout, DEBUG layout, or v1/v2 decoder isolation.

### 3.1 Stable Function Identity v1

Canonical key:
- schema: ATOM.FUNCTION.IDENTITY
- version: 1
- module_id: ATOM.MODULE.ROOT.V1 (no module declarations exist yet)
- normalized_qualified_name: NFC-normalized source function name; no case folding
- parameter_type_ids: canonical ordered parameter type identifiers

Identity: ATOM.FN.V1:<lowercase SHA-256 hex of canonical UTF-8 JSON>.

Function body, source offset, declaration ordinal and local variable names are excluded. Return type is not part of the symbol key; full parameter and result ABI signature is a mandatory binding attribute and is verified against decoded Function Records. Current language rejects duplicate names; duplicate canonical keys are rejected. Future overload rules must use an explicitly versioned identity schema.

### 3.2 AST and Call Occurrence Identity

Within each function, AST node identity is derived from (stable_function_id, node_kind, function_local_structural_path). The path may use statement/argument positions within the function but must not contain program-level declaration ordinal.

A Function AST declaration receives a stable ast_function_node_id derived from its stable Function Identity. A Call occurrence contains occurrence_id, caller_function_id, target_function_id, AST structural path and source span.

Keep separate:
- AST Call Node count.
- Emitted decoded CALL instruction occurrence count.
- Unique directed graph edge count.

SCC uses unique (caller_function_id, target_function_id) edges. Parity also compares call occurrence multisets and arity.

### 3.3 Backend Identity and MXBC v2.0

Backend symbol:
$atom$fn$v1$<64 lowercase hex identity digest>

- Backend symbol is deterministic and declaration-order-independent.
- CFG function and CALL references use this symbol.
- MXBC encoder still assigns numeric Function IDs in declaration order, as v2.0 requires.
- CALL operand remains numeric artifact-local Function ID.
- Decoded Function.name contains the opaque backend symbol. The verifier parses its schema/version/digest and recomputes identity from the source declaration.
- The backend symbol is a transport representation, not the sole proof. It must agree with the independently validated provenance manifest and source-derived identity.

### 3.4 Provenance Manifest

Sidecar schema: ATOM.MXBC.IDENTITY-BINDING, version 1.

Required top-level fields:
- schema, version
- entry_function_id
- language
- source_sha256
- mxbc_sha256
- semantic_identity_schema
- module_id
- functions
- call_occurrences
- unique_call_edges
- manifest_sha256

Each function record:
- stable_function_id
- ast_function_node_id
- source_qualified_name
- backend_symbol
- backend_function_id (artifact-local locator only)
- parameter_type_ids
- return_type_id
- source declaration span

Manifest function records are sorted by stable_function_id. backend_function_id is not identity; it is validated as a unique in-range reference to a decoded record whose backend_symbol and ABI signature match exactly. The manifest digest is over canonical JSON with manifest_sha256 omitted.

The verifier must:
1. Parse strict canonical JSON (reject duplicate keys, unknown schema/version, wrong field types, non-NFC names, duplicate IDs/symbols/backend IDs, missing/unknown records).
2. Verify source_sha256 against exact source bytes.
3. Verify mxbc_sha256 against exact MXBC bytes.
4. Reparse source and independently recompute canonical function identities, signatures, call occurrences and unique edges.
5. Decode and verify MXBC v2.0 independently.
6. Check every decoded Function Record is bound exactly once to a source identity; compare backend symbol and ABI signature. Also require each backend_function_id to match the source declaration ordinal mandated by frozen MXBC v2.0, without using that ordinal to generate or recover the stable identity.
7. For each decoded CALL, resolve numeric ID to decoded Function Record, then to stable identity through the verified binding.
8. Compare decoded call occurrence multiset and unique identity-edge set with source-derived expectations.
9. Reject missing, duplicate, unknown, forged, swapped or ambiguous mappings.

A plain SHA-256 manifest digest and artifact hash establish deterministic integrity linkage, not signer authenticity. Authenticity still requires a separately trusted CI/attestation anchor; M2 Trusted Workflow Anchor and External Attestation remain separate PARTIAL statuses.

## 4. Trade-off matrix

| Dimension | A | B | C | Selected hybrid |
|---|---|---|---|---|
| Correctness | High with source recomputation | High with canonical symbols | High if new format correct | High; two binding channels |
| Determinism | High | High | High | High |
| Uniqueness | Canonical key | Canonical key | Metadata key | Canonical key + collision rejection |
| Namespace safety | Explicit module key | Explicit module key | Explicit module key | Root module now; future module IDs |
| Provenance integrity | Strong linkage | Symbol alone insufficient | Self-contained metadata | Source + symbol + manifest + artifact |
| Binary compatibility | Preserved | Preserved | Broken for v2.0 | Preserved |
| Decoder complexity | Sidecar-aware | Symbol-aware | New decoder | Sidecar-aware verifier |
| Runtime impact | None | Opaque names | Format-specific | No VM semantic change |
| Debugging | Manifest lookup | Opaque names | Metadata lookup | Manifest-backed display names |
| Module system | Extend manifest | Extend module key | Native metadata | Extend identity schema later |
| Incremental compilation | Good with module identity | Good | Good | Good; future module contract needed |
| Self-hosting | Straightforward spec | Deterministic symbol spec | Larger bootstrap change | Suitable staged path |
| Migration risk | Low | Low-medium | High | Low-medium; v0.9 diagnostic names change |

## 5. Rejected alternatives

- Index-based IDs: change under declaration permutation.
- Source function name alone: omits namespace/signature and cannot prove backend binding.
- Hash of body or source span: harmless body edits/formatting change identity.
- Hash-only sidecar without source/artifact recomputation: self-consistent forged manifest can be rehashed.
- Reusing DEBUG: fixed record shape and explicitly non-semantic; cannot be repurposed.
- Adding an identity section to MXBC v2.0: violates frozen contract; Design C needs a new contract and Owner approval.

## 6. Compatibility and migration

Existing MXBC v2.0 header, sections, records, opcode IDs, Function ID order, CALL operands, integrity digest and decoder remain unchanged. Existing v0.6/v0.8 paths remain available; v0.9 gets its stable identity/backend-symbol path. v0.9 binary function names become opaque backend symbols; tools resolve display names through manifest. v1/v2 decoder separation remains unchanged.

No Main, Production, Contract, PR #36 or PR #38 modification is authorized.

## 7. Implementation sequence

1. Implement canonical function identity and namespace/signature validation.
2. Build v0.9 semantic graph using stable identity strings; keep call occurrence multiset and unique edge set separate.
3. Compile v0.9 backend symbols derived from stable identity, not ordinal.
4. Emit deterministic provenance manifest bound to source and exact MXBC digest.
5. Add strict source+artifact+decoded-MXBC binding verifier.
6. Add independent reachability SCC oracle and metamorphic permutation suite.
7. Add identity swap/forgery/reordering/duplicate/missing/unknown tests.
8. Run actual MXBC v2 VM, focused/full regression, exact-SHA Push and PR CI separately.
9. Prepare self-review and Gemini review package. No independent Gemini review is claimed until a real reviewer response exists.

## 8. Open design boundary

The current language has one global function namespace and no module declarations or overloads. The v1 identity key reserves module_id and parameter signature fields, but does not claim source-level multi-module resolution. Module-path canonicalization, import identity, ABI evolution and incremental cache invalidation remain future work.

No implementation or CI PASS is claimed by this design document.
