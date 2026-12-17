# Identity Adversarial Test Report — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Tested source snapshot: 8ef7aa7558c3a5a4a4f6eb45b339d593979b31ee
Working branch: mission/atom-v0-9-adversarial-graph-invariants-001

## 1. Test strategy

Tests are designed to fail if Function Identity is inferred from source declaration ordinal, decoded Function array position, or a source-name list indexed by backend Function ID.

The test oracle independently computes the fixture identity from the canonical identity schema, parses the decoded backend symbol format independently, reconstructs decoded CALL edges without positional source-name mapping, and uses an independent BFS reachability oracle for SCC properties.

## 2. Adversarial test matrix

| Case | Expected result | Actual result |
|---|---|---|
| Function declaration permutation | Same stable ID and AST Function Node ID by source symbol | PASS |
| Recompiled declaration permutation | Backend symbol unchanged; local Function ID may change | PASS |
| Call/edge declaration order permutation | Same unique graph and SCC membership | PASS |
| Duplicate Call to same target | Two AST/decoded occurrences, one unique graph edge | PASS |
| Self-loop | One-node recursive SCC | PASS |
| Direct recursion regression | Correct recursive SCC and VM result | PASS |
| Mutual recursion | Two-node SCC remains intact | PASS |
| Three-function cycle | Three-node SCC remains intact | PASS |
| Multiple separate SCCs | SCCs remain separate | PASS |
| One-way cross-SCC edge | No SCC merge | PASS |
| Disconnected function | Isolated singleton component | PASS |
| Non-recursive helper | Singleton non-recursive component | PASS |
| SCC mutual reachability | Every pair in component reachable both ways | PASS |
| Cross-SCC mutual reachability | No node pair across distinct SCCs mutually reachable | PASS |
| Duplicate identity injection | Reject | PASS |
| Identity swap while names unchanged | Reject | PASS |
| Missing provenance record | Reject | PASS |
| Forged source name | Reject | PASS |
| Unknown identity | Reject | PASS |
| Wrong decoded CALL target after artifact/manifest rehash | Reject by occurrence multiset mismatch | PASS |
| Raw backend Function Record reorder | Reject when violating v2.0 source order | PASS |
| Unknown manifest version | Reject | PASS |
| Truncated manifest | Reject | PASS |
| Deterministic encode/decode/re-encode | Exact binary equality | PASS |
| Wrong argument type | Reject | PASS |
| Wrong return type | Reject | PASS |
| Call depth limit | Enforced | PASS |
| Instruction budget | Enforced | PASS |

## 3. Duplicate Call accounting

Dedicated fixture: main invokes helper twice with different arguments.

- AST Call occurrence count: 2
- Decoded CALL instruction count: 2
- Unique directed graph edge count: 1
- Distinct Call occurrence IDs: 2
- VM output: 5

This confirms graph deduplication does not erase source/backend occurrence evidence.

## 4. Multi-SCC actual execution

Source: examples/v09_multi_scc/multi_scc.atom

- VM output: 31
- Instructions executed: 59
- AST Call occurrences: 8
- Decoded CALL occurrences: 8
- Unique graph edges: 8
- Recursive SCC 1: alpha, beta
- Recursive SCC 2: cycle_x, cycle_y, cycle_z
- One-way edge: beta -> cycle_x
- Disconnected node: isolated
- Non-recursive helper: helper

## 5. Exact CI evidence

Push:
- Mission workflow run 48946806410; job 150544549335; event push.
- Tested SHA 8ef7aa7558c3a5a4a4f6eb45b339d593979b31ee.
- Focused tests 57/57 PASS.
- Full repository regression 824/824 PASS.
- Skip 0; failures 0.
- Artifact ID 16605131973; ZIP SHA-256 0fdb746f91b4090dfa99cf206059e3b5dc4cd0ce0846a6fbfaf369252755513e.

PR:
- PR #40 mission workflow run 48946809767; job 150544468323; event pull_request.
- PR head SHA 8ef7aa7558c3a5a4a4f6eb45b339d593979b31ee.
- Base SHA 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e.
- Synthetic merge SHA 3c676e8f3bfbf82189c4415b8abf29b3bca8b508.
- Focused tests 57/57 PASS.
- Full repository regression 824/824 PASS.
- Skip 0; failures 0.
- Artifact ID 16604801523; ZIP SHA-256 70a08c0a5f937efb50388449c0ddb9b463c4f9475832df55dc568f1b3a261f18.

## 6. Known limits

- No source-level modules/imports; namespace collision is not yet a source-language test.
- No Hypothesis-based arbitrary graph generation.
- Identity-specific maximum function/call-edge exhaustion campaign is incomplete.
- Independent oracle covers constrained fixtures, not a second complete ATOM parser.
- Full instruction-level source provenance for non-CALL instructions remains incomplete.
- Gemini Flash 3.8 and other independent AI review remain NOT VERIFIED.
