# MX-ATOM V0.8 — M2/M5 Differential and Adversarial Test Evidence

**Tested implementation SHA:** \`803d8cf113b657b3a62b97898b90b888b00c86bc\`  
**Push run:** \`48792368831\` / job \`150008521861\` — SUCCESS  
**PR run:** \`48792378501\` / job \`150008555570\` — SUCCESS

This report distinguishes the former acceptance path from the repaired behavior. "Actual" below means the behavior observed in the successful Actions test run, not a test merely authored.

## M2 — property minimizer

| Old bypass / defect | Repaired behavior | Test evidence | Execution |
|---|---|---|---|
| \`verify_original=False\` skipped original replay | Replay is mandatory even when the legacy flag is explicitly false | \`test_original_replay_cannot_be_disabled_by_legacy_flag\` | PASS |
| Stored expected result could be forged | Independent oracle recomputes original expected; stored claim must match | \`test_forged_original_expected_is_rejected_by_independent_oracle\` | PASS |
| Stored actual result could be forged | Evaluator reruns original source; stored claim must match | \`test_forged_original_actual_is_rejected_by_evaluator_replay\` | PASS |
| Stored expected/actual and signature could be mutually forged | Signature is checked, then source replay validates the underlying result | C1 forged signature + forged expected/actual tests | PASS |
| Caller-supplied construct identity could be trusted | Source is recompiled; supplied identity must equal recomputed identity | \`test_forged_original_construct_identity_is_rejected\` | PASS |
| Replay exception could be mistaken for evidence | Original replay exception becomes a controlled rejection | \`test_original_replay_exception_is_reported_and_rejected\` | PASS |
| Original program could be non-failing while evidence claimed failure | Fresh replay rejects evidence when actual equals independent expected | \`test_original_source_without_failure_is_rejected\` | PASS |
| Same integer delta could hide a different opcode | Construct identity distinguishes ADD from SUB | \`test_c1_same_delta_different_opcode_is_rejected\` | PASS |
| ADD regression could be minimized to unrelated expression | \`41+(7)\` retains ADD identity and original mismatch | C2 \`41+7\` regression | PASS |
| Candidate expected value could be forged | Candidate expected is ignored and recomputed | \`test_c1_forged_candidate_expected_is_not_trusted\` | PASS |

## M5 — provenance integrity

| Old bypass / defect | Repaired behavior | Test evidence | Execution |
|---|---|---|---|
| Empty artifact digest bypassed identity check | Required artifact digest format and equality enforced | Required-digest adversarial test | PASS |
| Empty/missing source-map digest bypassed identity check | Required domain-prefixed digest and canonical recomputation enforced | Required-digest adversarial test | PASS |
| Missing/null/malformed identity digest | Fail closed | Required-digest adversarial test | PASS |
| Recomputed digest could hide altered artifact | Rebuild from retained source must reproduce exact MXBC and CFG | Self-consistent artifact and source rebuild tests | PASS |
| Recomputed source-map digest could hide altered mapping | Source map must match rebuilt source map and AST provenance | \`test_changed_source_map_with_recomputed_digest_is_rejected\` | PASS |
| Structurally valid branch target could differ from source | Rebuilt CFG comparison rejects target alteration | \`test_structurally_valid_forged_branch_target_is_rejected_by_source_rebuild\` | PASS |
| Structurally valid jump target could differ from source | Rebuilt CFG comparison rejects target alteration | \`test_structurally_valid_forged_jump_target_is_rejected_by_source_rebuild\` | PASS |
| Self-consistent metadata could claim authenticity | Explicitly documented that SHA-256 is not authenticity | Module/verifier security limitation | Recorded |

## Commands executed on the tested SHA

| Command / suite | Actual result |
|---|---:|
| \`python -m unittest discover -s tests -v\` | 816 tests — OK |
| M2 focused workflow command (semantic identity + M2 minimizer + campaign failure classes) | 37 tests — OK |
| \`python -m unittest tests.test_provenance_chain_v08 -v\` | 26 tests — OK |
| \`python -m unittest tests.test_m2_m5_corrective_adversarial -v\` | 26 tests — OK |
| P0-010 counted for-loop | 29 tests — OK |
| Language v0.2 | 17 tests — OK |
| Integrated v0.2 compiler/runtime | 11 tests — OK |
| Compiler vertical slice | 13 tests — OK |
| CFG compiler + CFG verifier | 31 tests — OK |
| V0.1 compatibility + bytecode | 14 tests — OK |
| Frozen MXBC v2 contract | 4 tests — OK |

Counts overlap; do not sum them as a unique test total. Full repository suite is the authoritative 816-test count.

## Execution provenance

The GitHub Actions job completed every workflow step successfully for both events:

- Push: run \`48792368831\`, job \`150008521861\`, exact SHA \`803d8cf113b657b3a62b97898b90b888b00c86bc\`.
- Pull request: run \`48792378501\`, job \`150008555570\`, exact SHA \`803d8cf113b657b3a62b97898b90b888b00c86bc\`.

No test was disabled or skipped to obtain a green result. Local execution in the ChatGPT runtime was unavailable because the repository working tree was not mounted there; all counts above are from actual GitHub Actions execution logs.
