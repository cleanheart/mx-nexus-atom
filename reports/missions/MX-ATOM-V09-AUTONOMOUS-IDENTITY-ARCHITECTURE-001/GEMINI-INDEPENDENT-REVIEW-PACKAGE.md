# Gemini Flash 3.8 — Independent Review Package

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Repository: cleanheart/mx-nexus-atom
Implementation tested SHA: a089821d964f45a9217fb052e82c239a656ac3be
Review PR: #40 (draft; unmerged)
Status: PACKAGE PREPARED — INDEPENDENT REVIEW NOT VERIFIED

## 1. Review objective

Independently determine whether the v0.9 compiler now preserves stable source Function Identity through AST declaration, semantic graph, backend Function representation, MXBC v2.0 Function Record, decoder and CALL Target resolution. Do not assume the implementation or this package is correct. Reproduce the findings from source and evidence.

## 2. Exact implementation and CI evidence

Implementation code SHA: a089821d964f45a9217fb052e82c239a656ac3be
Mission Push CI run: 48945813275; job 150541261153; event push; success.
Standard full regression run: 48945813177; job 150541260120; event push; success.
Focused tests: 57/57 PASS.
Full repository regression: 824/824 PASS.
Skip: 0; failures: 0.
Actual MXBC v2 VM output: 31; instructions executed: 59.
AST Call occurrences: 8; decoded CALL occurrences: 8; unique graph edges: 8.
MXBC SHA-256: 93ae950f66fa4a0990daa3392743401a369324a873e1485600793f2b28dff916.
Manifest file SHA-256: 4bb72beb0565f37a07ae8046f6a9db5749c23e322c477c504a15d5bec4d68334.
Manifest internal digest: 261d4f5b46e97f98ddc160c9f7a73a89a60e3d037f918baa900f6cf08b100944.
GitHub artifact ID: 16603964102.
Artifact ZIP SHA-256: ea9f4d9f591d5a83a9b2918feb4efabe82e764f5a0b623669ace7194e69698a9.
Artifact: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48945813275/artifacts/16603964102

PR #40 CI was separately triggered:
- PR head SHA at that run: 58595eb0a0a417c6e1e950b384d5d955df1c010d.
- Base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e.
- GitHub synthetic merge SHA tested: 3793d73dec13bf0dcd0cc1660709feb2cd3140d7.
- PR workflow run: 48946021969; job 150541916750; event pull_request; success.
- Standard compiler PR run: 48946021970; job 150541916521; success.
- PR artifact ID: 16604453958; ZIP digest e557764eb52c1bbe5888834bae07d4ab9204938a6434ae5d3c0d58ff0e15e8d1.

## 3. Relevant source files

- mx/identity_binding_v09.py — canonical identity, backend symbol rewrite, manifest construction, strict verification, v0.9 compile and execute path.
- mx/semantic_identity_v09.py — v0.9 public API.
- mx/semantic_core_v06.py — prior positional Function ID and CFG provenance implementation; inspect to ensure v0.9 no longer relies on it for stable identity.
- mx/semantic_core_v05.py — prior $fnN normalization.
- mx/bytecode_v2.py — frozen MXBC v2.0 encoder/decoder.
- mx/control_flow_compiler_v2.py — CFG lowering.
- mx/runtime_mxbc_v2.py — real VM execution.
- tools/atomc_v09.py — JSON CLI and decoded CALL reporting.
- tests/test_v09_identity_architecture.py — independent identity/graph oracle and adversarial mutations.
- tests/test_v09_multi_scc.py
- tests/test_v09_three_node_scc.py
- tests/test_v09_mutual_recursion.py
- tests/test_v09_bounded_recursion.py
- .github/workflows/atom-v09-identity-architecture.yml

## 4. Design and evidence documents

- reports/missions/MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001/IDENTITY-ARCHITECTURE-DISCOVERY.md
- IDENTITY-ARCHITECTURE-DESIGN.md
- IDENTITY-PROVENANCE-SPECIFICATION.md
- MXBC-V2-IDENTITY-BINDING.md
- GRAPH-INVARIANTS-VERIFICATION.md
- INDEPENDENT-TEST-ORACLE-REPORT.md
- ENGINEER-SELF-ADVERSARIAL-REVIEW.md
- PR-SCOPE.md

## 5. Architecture summary to inspect, not assume

Stable Function Identity v1 hashes canonical schema/version/module ID/NFC qualified name/ordered parameter type IDs. Current module ID is ATOM.MODULE.ROOT.V1 because the language has no module syntax.

Backend symbol is $atom$fn$v1$ plus the identity digest. MXBC v2.0 numeric Function ID remains the source-order ordinal required by the frozen contract. A sidecar manifest binds source identity, AST Function Node ID, source name, ABI, backend symbol, artifact-local Function ID, exact source SHA-256, exact MXBC SHA-256, entry identity and Call occurrences.

The decoder resolves numeric CALL targets to decoded Function Records, then maps through the validated backend symbol/manifest to stable identity. Duplicate call occurrences are preserved separately from unique graph edges.

A raw Function Record reorder that violates v2.0 source order is rejected. Recompiling a declaration-order permutation is expected to preserve stable identities while changing local numeric IDs.

## 6. Adversarial cases included

Declaration-order permutation; Call/edge order permutation; duplicate Call occurrences; self-loop; direct and mutual recursion; three-node SCC; multiple SCCs; one-way cross-SCC call; disconnected function; non-recursive helper; backend Function Record reorder rejection; duplicate identity injection; identity swap; missing provenance; forged source name; unknown identity; wrong decoded CALL target after recomputing manifest digest; unknown manifest version; truncated manifest; deterministic encode/decode/re-encode; call-depth and instruction-budget enforcement.

The independent test oracle uses its own fixture declaration scan and canonical hashing, regex-based decoded backend-symbol reconstruction, explicit expected graph edges and a BFS reachability implementation. It is not a second full ATOM parser.

## 7. Questions for independent reviewer

1. Is the Stable Function Identity key semantically appropriate? Are namespace, overload, ABI and Unicode normalization boundaries correct?
2. Does any code path still derive or recover stable identity from declaration order, decoded index, source-name array position or shared compiler mapping?
3. Is backend symbol encoding unambiguous, collision-safe enough for this language stage, and validated fail-closed?
4. Does the sidecar verifier enforce exact source/artifact binding, canonical JSON, entry identity, source-order Function ID contract, complete function bijection and CALL occurrence parity?
5. Can identity swap, name-preserving substitution, duplicate/missing/unknown/forged metadata, stale artifact, wrong CALL target or backend record reordering pass?
6. Is the test oracle genuinely independent enough? Identify any hidden shared assumption.
7. Are SCC membership and graph equivalence correctly tested for disconnected nodes, duplicate edges, self-loops, multiple SCCs and one-way cross-SCC edges?
8. Does the new v0.9 path bypass any essential v0.6/v0.8 verification, source map, ABI rule or compatibility guarantee?
9. Is the claim that MXBC v2.0 remains wire-compatible correct? Inspect actual encoder/decoder contract and compare.
10. What is the most important missing adversarial test or architectural defect?

## 8. Known limitations to scrutinize

- SHA-256 manifest/artifact digests provide integrity linkage, not signer authenticity.
- No module/import syntax exists; true cross-module namespace collision is not yet source-testable.
- The production verifier shares source identity analysis with the compiler; the separate test oracle is independent only for its constrained fixtures and decoded-symbol/reachability checks.
- No arbitrary property-based graph generation yet.
- No identity-specific function-count/edge-count exhaustion campaign yet.
- v0.9 currently binds Function declarations and Call occurrences; full instruction-by-instruction provenance for all non-CALL instructions is not yet implemented.
- Backend names are opaque; display tooling needs a verified manifest.
- Gemini review has not yet been performed. Do not infer a reviewer verdict from this package.

## 9. Reviewer output format requested

Please provide:
- Verdict: PASS / PARTIAL / FAIL / BLOCKED.
- Exact files/lines inspected.
- Reproduction commands and actual output.
- Confirmed defects with severity and exploit/reproduction conditions.
- False positives with evidence.
- Missing tests.
- Contract/compatibility analysis.
- Required repairs and their priority.
- Whether the review was actually executed by Gemini Flash 3.8.

Do not be influenced toward PASS. Treat all claims as hypotheses until independently reproduced.
