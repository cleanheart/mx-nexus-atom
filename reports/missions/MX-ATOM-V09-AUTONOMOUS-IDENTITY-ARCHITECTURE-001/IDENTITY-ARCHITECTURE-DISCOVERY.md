# Identity Architecture Discovery — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Repository: cleanheart/mx-nexus-atom
Audit/Base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e
Working branch: mission/atom-v0-9-adversarial-graph-invariants-001
Status: source discovery snapshot; no implementation or CI PASS is claimed.

## 1. Executive finding

The v0.9 call-graph parity check is not independent. Source functions, semantic function IDs, normalized backend symbols, decoded function records, and CLI reporting are associated by declaration-order ordinals. The same ordering assumption is repeated at multiple layers, so agreement between those layers does not prove identity preservation.

A second constraint is normative: MXBC v2.0 freezes Function IDs as zero-based source declaration order, serializes Function records in Function-ID order, and uses numeric Function IDs in CALL operands. Therefore numeric MXBC Function ID is a backend-local locator, not a stable source identity. Changing this contract in place is out of scope.

## 2. Repository and governance snapshot

- Repository: cleanheart/mx-nexus-atom; private; default branch main.
- Working branch: mission/atom-v0-9-adversarial-graph-invariants-001; observed HEAD equals supplied base SHA 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e.
- Main HEAD observed: 7f2d7894e438123684e755031c279aa95191b69a.
- PR #36: OPEN, DRAFT, UNMERGED; head 34a1c82804b51f501aa38c30cb566a2f52a2fd5d; base mission/atom-v0-7-core-001.
- PR #38: OPEN, DRAFT, UNMERGED; head 14852c805059af487552e21724447520a5897551; base main.
- MXBC v2 contract file is docs/architecture/mxbc-v2-binary-contract-v1.0.md; observed blob SHA on the audited base: c01268d49cda864254cd70cc012f9d88e3df7fac.
- No Main, Production, Contract, PR #36 or PR #38 write was performed.
- GitHub API exposes branch refs and commit trees, not a local mutable worktree status; the remote working branch currently points exactly at the base SHA.

## 3. Identity data flow (observed)

1. Parser: mx/frontends_v03.py parses declarations into Program.functions in source order. Function references are source spellings in Call.function.
2. Type checker: mx/typecheck_v2.py::check_program builds a name-keyed signature dictionary and rejects duplicate top-level function names. There is no first-class module-qualified Function Symbol object in this language subset.
3. v0.6 semantic builder: mx/semantic_core_v06.py::_Builder.build enumerates program.functions; Function ID is generated from path ("function", index). Function and AST node paths therefore change when declarations move. Calls resolve by name through function_by_name, but the resulting target ID is positional.
4. v0.5 backend normalization: mx/semantic_core_v05.py::_normalize_program_names maps names to $fn{index}, rewrites calls using that dictionary, and selects the entry through the same mapping.
5. CFG lowering: mx/control_flow_compiler_v2.py emits CALL operands containing normalized backend function names. Function records remain in Program order.
6. MXBC v2 encoder: mx/bytecode_v2.py::encode_mxbc_v2 assigns numeric Function IDs by enumerating CFG functions; CALL names are converted to those numeric IDs. This is required by the frozen v2.0 contract.
7. Decoder: decode_mxbc_v2 reconstructs CFG Function records using decoded names and numeric IDs. It does not recover a source semantic identity because v2.0 has no Function Identity field.
8. v0.6 provenance: mx/semantic_core_v06.py validates Source CFG and decoded CFG by Function list order and uses Function index in source-map records. It proves layout alignment under that ordering, not order-independent source identity.
9. v0.8 provenance: mx/semantic_identity_v08.py::verify_provenance_chain_v08 validates artifact digest, semantic/typed-IR digests, AST provenance, source map and decoded CFG. Function-level comparison still uses corresponding list positions.
10. v0.9 graph: mx/semantic_identity_v09.py::analyze_identity_v09 builds ordinal = {name: index}, emits integer edges, and runs SCC over those ordinals. Duplicate calls are collapsed by a set; AST Call nodes remain separate occurrences.
11. v0.9 parity: _verify_call_graph_parity expects decoded names $fn0... and maps numeric backend targets to source ordinals by index. This repeats the same assumption rather than independently binding identity.
12. CLI: tools/atomc_v09.py maps decoded functions to source names using enumerate(decoded.functions) and identity.function_names[index]. Its JSON is not independent identity evidence.
13. Runtime: mx/runtime_mxbc_v2.py dispatches by decoded function name; CALL target indices have already been resolved by the decoder to function names. Runtime execution is bounded by call depth and instruction count.

## 4. Root causes

RC-1 — Function identity is derived from order. _Builder.build uses _stable(..., ("function", index), ...). The ID changes when declaration order changes. Nested scope, binding and AST node IDs inherit this instability because their paths include the function index.

RC-2 — Backend alpha-renaming is ordinal. _normalize_program_names maps each declaration to $fn{index}. The v0.9 verifier assumes this exact sequence.

RC-3 — Numeric backend IDs are confused with semantic identity. MXBC v2.0 defines numeric Function IDs as source-order ordinals. They are valid local CALL references, but not durable source identities.

RC-4 — Provenance is aligned positionally. v0.6 CFG alignment, v0.8 chain validation, v0.9 parity and CLI reporting compare or map ordered function arrays. Agreement can preserve the same shared mistake.

RC-5 — Graph edge representation loses occurrence multiplicity. The graph uses a set of caller/callee pairs. That is correct for SCC topology, but it is not a call-occurrence ledger. AST occurrence count, emitted CALL occurrence count and unique edge count need separate invariants.

## 5. Frozen compatibility constraints

The normative MXBC v2.0 contract states:
- Function IDs equal source declaration order, starting at zero.
- Function records are serialized in Function-ID order.
- CALL operand 0 is a numeric Function ID.
- Function names are UTF-8 NFC, non-empty and unique.
- DEBUG records have a fixed six-u32 shape and cannot affect execution or verification semantics.
- Unknown/reordered sections are rejected; no new section can be added to v2.0.
- Incompatible wire changes require a new contract revision and Owner decision.

Therefore adding identity bytes to Function records, repurposing DEBUG, changing Function ID allocation, or adding a section to v2.0 is not an authorized repair.

## 6. Identity loss and hidden dependencies

- Source spelling is the current top-level symbol lookup key; no module identity is modeled.
- Function ID, scope ID, binding ID and AST node ID are currently derived from paths containing function declaration index.
- Backend names $fnN are generated from order and used as symbol references by CALL.
- Decoded CFG contains only the frozen v2.0 function name/signature/blocks; it cannot infer source-level module identity or source declaration identity.
- v0.8 provenance digests authenticate consistency of supplied records, but a digest alone is not a signature or independent attestation.
- Runtime trace names are backend names, so a stable backend-symbol strategy may affect diagnostic presentation.
- Current source language rejects duplicate top-level names; true multi-module collision testing is not yet possible at source level.

## 7. Risk register

| Risk | Impact | Required control |
|---|---|---|
| Positional mapping reused in verifier and oracle | False PASS | Independent source oracle and decoded-bytecode reconstruction |
| Stable ID derived from body/source offsets | Body edits or formatting change identity | Derive declaration identity from canonical symbol key only |
| Name-only matching | Identity swap/name substitution can pass | Recompute ID from namespace/name/signature and verify binding |
| Numeric MXBC ID treated as durable ID | Reordering breaks graph correspondence | Treat numeric ID only as per-artifact backend locator |
| Sidecar not bound to exact source and artifact | Stale manifest paired with different bytes | Source SHA-256 + exact artifact SHA-256 + strict schema and bijection |
| Hash described as authenticity | Forged package can be self-consistently rehashed | Hashes prove linkage/integrity, not signer authenticity |
| Duplicate calls collapsed too early | Lost occurrence evidence | Preserve occurrence list; derive unique edge set separately |
| Module identity invented before module system | False namespace guarantees | Use explicit root-module namespace now; defer true multi-module resolution |

## 8. Audit conclusion

The root defect is architectural: the compiler has no first-class stable source Function Identity carried independently of declaration order into backend output. The v2.0 wire contract intentionally uses order-local numeric IDs and cannot be changed in place.

The repair must preserve this distinction:
- Stable Source Function Identity: semantic declaration identity.
- Backend Function ID: artifact-local numeric locator mandated by MXBC v2.0.
- Backend symbol: deterministic transport key derived from stable identity.
- Provenance binding: versioned record binding source identity, source symbol/signature, backend symbol, backend Function ID, source SHA and artifact SHA.
- Decoded CALL: numeric target -> decoded Function Record -> stable identity reconstructed and checked through the binding.

No implementation or CI PASS is claimed by this discovery report.
