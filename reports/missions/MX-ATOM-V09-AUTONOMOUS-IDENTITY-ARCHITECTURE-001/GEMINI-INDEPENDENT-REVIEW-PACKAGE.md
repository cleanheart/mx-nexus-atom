# Gemini Flash 3.8 — Independent Review Package

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Repository: cleanheart/mx-nexus-atom
Implementation tested SHA: 94226dfd2e3891eb436a6adb4b34842d8f91c131
Review PR: #40 (draft; unmerged)
Status: PACKAGE PREPARED — INDEPENDENT REVIEW NOT VERIFIED

## 1. Review objective

Independently determine whether v0.9 preserves stable source Function Identity through AST declaration, semantic graph, backend Function representation, MXBC v2.0 Function Record, decoder and CALL Target resolution. Do not assume this package is correct; reproduce the claims.

## 2. Exact implementation and CI evidence

Implementation code SHA: 94226dfd2e3891eb436a6adb4b34842d8f91c131.
Mission Push CI: run 48946536421; job 150543599554; event push; success.
Standard full regression: run 48946536446; job 150543596091; event push; success.
Focused: 57/57 PASS. Full repository: 824/824 PASS. Skip=0; failures=0.
VM output=31; instructions=59; AST calls=8; decoded CALLs=8; unique edges=8.
MXBC SHA-256: 93ae950f66fa4a0990daa3392743401a369324a873e1485600793f2b28dff916.
Manifest file SHA-256: 4bb72beb0565f37a07ae8046f6a9db5749c23e322c477c504a15d5bec4d68334.
Manifest internal digest: 261d4f5b46e97f98ddc160c9f7a73a89a60e3d037f918baa900f6cf08b100944.
Push artifact ID 16605076309; ZIP SHA-256 b7520f3c48c4e495212e2082ef13acfeb77bb1f609ecc49c94ad96d843f32a59.
Artifact: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48946536421/artifacts/16605076309

PR #40 CI was separately run:
- PR head SHA: 94226dfd2e3891eb436a6adb4b34842d8f91c131
- Base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e
- Synthetic merge SHA: ef89141bc5eb7742435604b60d7885e2b77b280d
- Mission PR run 48946538014; job 150543652547; event pull_request; success.
- Standard PR run 48946538013; job 150543625887; success.
- PR artifact ID 16604796176; ZIP digest 84a2af482ab4112429d02f8bf95f3e7fdb3ba7ce2edcc938e8f160634e268d68.

## 3. Relevant source files

- mx/identity_binding_v09.py — canonical identity, backend symbol rewrite, manifest, strict verification, v0.9 compile/execute.
- mx/semantic_identity_v09.py — v0.9 API.
- mx/semantic_core_v06.py — prior positional identity and CFG provenance.
- mx/semantic_core_v05.py — prior $fnN normalization.
- mx/bytecode_v2.py — frozen MXBC v2 encoder/decoder.
- mx/control_flow_compiler_v2.py — CFG lowering.
- mx/runtime_mxbc_v2.py — VM.
- tools/atomc_v09.py — CLI and decoded CALL reporting.
- tests/test_v09_identity_architecture.py — independent identity/graph oracle and adversarial tests.
- tests/test_v09_multi_scc.py, test_v09_three_node_scc.py, test_v09_mutual_recursion.py, test_v09_bounded_recursion.py.
- .github/workflows/atom-v09-identity-architecture.yml.

## 4. Design summary to inspect, not assume

Stable Function Identity v1 hashes canonical schema/version/module ID/NFC qualified name/ordered parameter type IDs. Current module ID is ATOM.MODULE.ROOT.V1 because language has no module syntax.

Backend symbol is $atom$fn$v1$ plus identity digest. MXBC v2.0 numeric Function ID remains source-order ordinal. A sidecar binds source identity, AST Function Node ID, source name, ABI, backend symbol, local Function ID, source SHA, artifact SHA, entry identity and Call occurrences.

Decoder resolves numeric CALL targets to decoded Function Records, then maps through verified backend symbol/manifest to stable identity. Duplicate Call occurrences are separate from unique graph edges.

Raw Function Record reorder violating v2.0 source order is rejected. Recompiling a declaration-order permutation preserves stable identity and reassigns local IDs.

## 5. Adversarial cases

Declaration-order permutation; Call order permutation; duplicate Call occurrences; self-loop; direct/mutual/three-node recursion; multiple SCCs; one-way cross-SCC call; disconnected function; non-recursive helper; raw backend reorder rejection; duplicate identity; identity swap; missing/forged/unknown provenance; wrong decoded CALL target after rehash; unknown manifest version; truncated manifest; encode/decode/re-encode; call-depth and instruction-budget checks.

Independent oracle uses its own constrained declaration scan/canonical hashing, regex-based decoded symbol reconstruction, explicit expected edges and BFS reachability. It is not a second full parser.

## 6. Questions for reviewer

1. Is the Stable Function Identity key semantically appropriate?
2. Does any path still recover identity from declaration order, decoded index or source-name array position?
3. Is backend symbol encoding unambiguous and fail-closed?
4. Does verifier enforce source/artifact binding, canonical JSON, entry, full function bijection, frozen source-order locator and CALL occurrence parity?
5. Can identity swap, name-preserving substitution, duplicate/missing/unknown/forged metadata, stale artifact, wrong CALL target or invalid record order pass?
6. Is the test oracle independent enough? Identify hidden shared assumptions.
7. Are SCC and graph equivalence correctly tested?
8. Does v0.9 bypass essential v0.6/v0.8 verification or source-map guarantees?
9. Is MXBC v2.0 wire compatibility actually preserved?
10. What is the most important missing adversarial test or architectural defect?

## 7. Known limitations

- SHA-256 digests provide integrity linkage, not signer authenticity.
- No module/import syntax; true cross-module namespace collision is not source-testable.
- Production verifier shares source identity analysis with compiler.
- No arbitrary property-based graph generation.
- No identity-specific maximum function/edge exhaustion campaign.
- Full instruction-level provenance for non-CALL instructions is incomplete.
- Backend names are opaque and need manifest-backed display names.
- Gemini review has not been performed; do not infer a verdict.

## 8. Requested reviewer output

Provide verdict PASS/PARTIAL/FAIL/BLOCKED; exact files/lines inspected; reproduction commands/results; confirmed defects/severity; false positives; missing tests; compatibility analysis; prioritized repairs; and confirmation whether Gemini Flash 3.8 actually executed the review.

Do not be influenced toward PASS. Treat every claim as a hypothesis until independently reproduced.
