# MX-ATOM v0.9 — Semantic Oracle Final Evidence Closure

Mission: `MX-ATOM-V09-ORACLE-EVIDENCE-CLOSURE-001`  
Repository: `cleanheart/mx-nexus-atom`  
Working branch: `mission/atom-v0-9-adversarial-graph-invariants-001`  
Audited implementation / exact tested SHA: `624d430805d10ba4cc18f47f33d915fd14f89fec`

## Overall verdict: PARTIAL

The prior reported SHA `224fe60...` was not the current branch HEAD. GitHub reports PR #40 head `624d430805d10ba4cc18f47f33d915fd14f89fec`. Exact-SHA Push and PR workflows were found and inspected on that head.

## Role disclosure

Mission Coordinator, Parser Independence Reviewer, Semantic Oracle Reviewer, and Evidence Auditor were performed as four role-based workstreams by the same ChatGPT execution. They are not four independent AI models. No source changes were made by review roles. No Gemini review was received; status is `NOT VERIFIED`.

## 1. Source / test implementation state

The audited branch contains the previously implemented:
- `mx/reference_interpreter_v09.py`
- `mx/semantic_oracle_v09.py`
- `tests/test_v09_reference_interpreter.py`
- `tests/test_v09_differential_execution.py`
- `tests/test_v09_oracle_independence.py`
- `tests/test_v09_adversarial_differential.py`
- `tests/test_v09_adversarial_artifact_mutations.py`
- `tests/test_v09_f002_forgery_reproduction.py`
- `tests/test_v09_oracle_identity_graph.py`
- three semantic-oracle `.atom` fixtures and the multi-SCC fixture.

The latest implementation commit `624d430...` adds a trap-category comparison helper in `mx/semantic_oracle_v09.py`. That helper was present in the tested SHA, but a dedicated trap-parity execution was not found in the evidence artifact.

This evidence-closure pass made no parser or runtime source-code changes. It adds only the mission reports in this directory.

## 2. Parser independence

**PARTIAL.** The reference interpreter imports `parse_multilingual`; `frontends_v03.py` imports Production `lex_v2` and Production `Parser`; `parser_v2.py` uses the same lexer and shared AST dataclasses. Parser common-mode risk therefore remains. No independent reference parser, grammar validator, or two-parser AST comparison was implemented. See `PARSER-INDEPENDENCE-REPORT.md`.

## 3. Differential execution

At exact SHA `624d430...`, CI logs report these source-level reference / real MXBC v2 VM results:

| Fixture | Reference | VM | Result |
|---|---:|---:|---|
| arithmetic_bool_branch | 44 | 44 | PASS |
| loop_sum | 21 | 21 | PASS |
| mutual_recursion | 20 | 20 | PASS |
| multi_scc | 31 | 31 | PASS |

The focused suite passed 59/59. Full repository regression passed 871/871. The F-002 forgery reproduction passed 6/6. The complete requested boundary/trap/nested-construct matrix was not run or evidenced; see `DIFFERENTIAL-EXECUTION-REPORT.json` and `TEST-MATRIX.json`.

## 4. Adversarial artifact mutation

The six F-002 reproduction cases altered executable body constants, call argument, function-body length, entry body, local layout, and control-flow constant. The test evidence reports:
- artifact was re-encoded;
- manifest and artifact digest were rehashed;
- verifier rejected each case;
- VM was not invoked after rejection (`REJECTED_BEFORE_VM`).

This is a meaningful fail-closed result for those six cases. It is not a proof that every possible mutation is rejected.

## 5. Artifact integrity

All four requested previous artifacts and the latest exact-head Push/PR artifacts were downloaded. Local SHA-256 exactly matched GitHub API digest for all four archives in the requested reconciliation and both current-head archives. See `ARTIFACT-DIGEST-RECONCILIATION.json`.

## 6. CI evidence

**Push identity workflow:** run `48954979070`, job `150570769146`, tested SHA `624d430...`, event SHA `624d430...`, SUCCESS.  
**Push full compiler regression:** run `48954979073`, job `150570769267`, SUCCESS; full suite 871/871.  
**PR identity workflow:** run `48954982944`, job `150570781801`, tested/head SHA `624d430...`, synthetic event SHA `4e4a5d0cfd5b8891a285ebcd02285ea7e9024a55`, base SHA `3814d5ad8ba09a09c1d7814316f5dce37f2cb52e`, SUCCESS.  
**PR full compiler regression:** run `48954982922`, job `150570781616`, SUCCESS; full suite 871/871.

The PR synthetic event SHA is not reported as the PR head. All relevant steps completed successfully.

## 7. Semantic Oracle

The model derives function identity, call occurrences, call edges and SCCs from AST rather than Production CFG or decoded bytecode. Tests cover declaration-order permutation, rename-sensitive identity, mutual recursion, multiple SCCs, disconnected functions and cross-SCC edges. Exhaustive enumeration of small graphs and full identity collision analysis were not evidenced; therefore correctness remains PARTIAL rather than an unconditional PASS.

## 8. Governance

- Main SHA: `d31031d86a7f758e461c7ea66dc6fe155650c85e`.
- Working branch head: `624d430805d10ba4cc18f47f33d915fd14f89fec`.
- PR #40: OPEN / DRAFT / UNMERGED; head `624d430...`; base `mission/atom-v0-9-identity-review-base-001` at `3814d5ad...`.
- PR #36: OPEN / DRAFT / UNMERGED.
- PR #38: OPEN / DRAFT / UNMERGED.
- No `production` branch was returned by branch search.
- MXBC v2 Contract blob SHA on Main and working branch: `c01268d49cda864254cd70cc012f9d88e3df7fac`.
- No Main, Production, Contract, PR merge, release, deployment, force push, secret, OIDC, repository permission, or signing-key change was made.

See `GOVERNANCE-READBACK.json`.

## 9. External review and outstanding security work

- Gemini Flash 3.8: `GEMINI_REVIEW_STATUS: NOT VERIFIED`. No review artifact is created because no real Gemini review was obtained.
- F-005 signed build attestation: `NOT IMPLEMENTED — OUT OF SCOPE`. This remains separate outstanding security work.
- F-006 independent semantic oracle acceptance: `PARTIAL`; parser independence and complete differential matrix remain open.

## 10. Acceptance verdicts

- Reference Interpreter Correctness: **PARTIAL**
- Semantic Oracle Correctness: **PARTIAL**
- Differential Execution: **PARTIAL**
- Parser Independence: **PARTIAL**
- Artifact Digest Integrity: **PASS**
- Push CI: **PASS**
- PR CI: **PASS**
- Governance Readback: **PASS**
- Gemini Independent Review: **NOT VERIFIED**
- F-005 Signed Build Attestation: **NOT IMPLEMENTED — OUT OF SCOPE**
- F-006: **PARTIAL**

No critical/high severity exploit was reproduced in the six F-002 forgery cases. However, parser common-mode risk is a high-priority unresolved assurance gap; it is not labelled a confirmed exploit.

## Merge readiness

**NOT READY — DO NOT MERGE.** PR #40 remains draft and unmerged. Successful CI and matching artifact digests do not compensate for parser common-mode risk, missing differential edge cases, and absent Gemini review. Merge/release/deployment remain unauthorized.
