# M2/M5 Test Evidence

**Workflow:** ATOM compiler and full regression  
**Run:** #552 / `48743702440`  
**Job:** `149841969453` (`compiler`)  
**Event:** `push`  
**Exact tested SHA:** `93e924d851c1bffe9a402b602d61f4dfff8c87d4`  
**Conclusion:** SUCCESS  
**Run URL:** https://github.com/cleanheart/mx-nexus-atom/actions/runs/48743702440

## Test commands and results

| Scope | Exact command | Tests | Failures | Exit |
|---|---|---:|---:|---:|
| Full repository | `python -m unittest discover -s tests -v` | 767 | 0 | 0 |
| M2 focused | `python -m unittest tests.test_semantic_identity_v08.SemanticIdentityV08Tests.test_property_campaign_is_reproducible_and_can_minimize_a_failure tests.test_semantic_identity_v08.SemanticIdentityV08Tests.test_minimizer_rejects_different_failure_and_no_failure tests.test_semantic_identity_v08.SemanticIdentityV08Tests.test_minimizer_is_deterministic_and_handles_empty_candidates tests.test_semantic_identity_v08.SemanticIdentityV08Tests.test_original_failure_evidence_is_immutable -v` | 4 | 0 | 0 |
| M5 focused | `python -m unittest tests.test_provenance_chain_v08 -v` | 12 | 0 | 0 |
| P0-010 | `python -m unittest tests.test_for_loop_p010 -v` | 29 | 0 | 0 |
| Language v0.2 | `python -m unittest tests.test_language_v2 -v` | 17 | 0 | 0 |
| Integrated compiler/runtime | `python -m unittest tests.test_execution_v2 -v` | 11 | 0 | 0 |
| Compiler vertical slice | `python -m unittest tests.test_bytecode -v` | 13 | 0 | 0 |
| Structured control flow | `python -m unittest tests.test_control_flow_compiler_v2 tests.test_control_flow_v2 -v` | 31 | 0 | 0 |
| V0.1 compatibility + bytecode | `python -m unittest tests.test_execution_v2.ATOMV2ExecutionTests.test_v01_execution_remains_unchanged tests.test_bytecode -v` | 14 | 0 | 0 |
| Frozen MXBC v2 contract | `python -m unittest tests.test_mxbc_v2_contract -v` | 4 | 0 | 0 |

The focused and regression suites overlap with the full suite; counts are not additive. All listed commands printed `OK`, and the compiler job and workflow concluded SUCCESS.

## CI provenance artifact

- Artifact ID: `16499907177`
- Name: `atom-v08-property-campaign-93e924d851c1bffe9a402b602d61f4dfff8c87d4`
- Size: 154,087 bytes
- GitHub-reported SHA-256: `324b7e7870ac9388bdab3f148d4310ccaa07c030deab0b9d124041bbddc5840d`
- Artifact was created by Run #552; not downloaded or independently re-hashed in this audit.

## Local execution limitation

The ChatGPT container could not clone the repository because it could not resolve `github.com`. Local project tests were not run. The remote GitHub Actions runner did execute the listed commands successfully. This does not imply anything about the user's Windows environment.

## Remaining validation

Four independent concurrent agents and a separate QA reviewer were unavailable. The successful CI run is authentic test evidence, not an independent engineering acceptance review.
