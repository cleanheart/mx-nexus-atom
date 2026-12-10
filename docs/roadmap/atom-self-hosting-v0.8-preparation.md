# ATOM Self-hosting Advancement — V0.8 Preparation

## Existing V0.7 ATOM-authored components
The V0.7 source `examples/self_hosting_v07/operator_and_function_contract_checker.atom` contains:
1. `infer_binary_result_type`
2. `validate_function_contract`

The V0.7 test compiles each entry using `compile_source_v06` and executes its MXBC through `run_mxbc_v2`. These are bounded ATOM-authored helpers, not a compiler pipeline written in ATOM.

## Third component — binding contract validator
File: `examples/self_hosting_v08/binding_contract_validator.atom`  
Function: `validate_binding_contract(kind, declared_type, initializer_type, duplicate, shadows)`

Codes:
- kind 1 = local declaration; kind 2 = parameter
- type 1 = Int; type 2 = Bool
- local initializer_type must equal declared_type
- parameter initializer_type must be 0 (no initializer)
- duplicate/shadows are 0 when absent, nonzero when present

Test: `tests/test_self_hosting_v08.py`
- Compiles with `compile_source_v06` and executes in the existing MXBC v2 VM.
- Covers four positive and seven negative cases.
- Original exact-head evidence: Run #497 / ID `48488391557`, tested SHA `d0e061808b79a0e02e79210cee5a8b6fd1db9378`, SUCCESS, 720 tests. This run proves the preparation-branch revision at that SHA only.

## Fourth component — typed-expression validator
File: `examples/self_hosting_v08/typed_expression_validator.atom`  
Test: `tests/test_typed_expression_validator_v08.py`
- Compiles the ATOM source and executes it in the existing MXBC v2 VM.
- Covers positive and negative operator/type contract cases.
- This is a bounded executable validator, not the authoritative compiler type checker.

## Fifth component — CFG Block/Terminator Validator
File: `examples/self_hosting_v08/cfg_block_validator.atom`  
Function: `validate_cfg_block(block_id, terminator_kind, successor_count, predecessor_count, terminator_is_last)`

Contract:
- block_id and predecessor_count must be nonnegative
- terminator must be the final instruction
- kind 1 = JUMP, exactly one successor
- kind 2 = BRANCH, exactly two successors
- kind 3 = RETURN, zero successors
- unknown terminator kinds are rejected

Test: `tests/test_cfg_block_validator_v08.py`
- Compiles through `compile_source_v08`.
- Executes in the existing MXBC v2 VM.
- Checks deterministic MXBC bytes and 11 positive/negative cases.
- Exact-head implementation evidence: Run #513 / ID `48496307446`, tested SHA `3f28ad06a8386c0f17ed708fcf4867c3fc4c310d`, SUCCESS, 740 tests.
- After integration into the V0.8 preparation branch with PR #35, Run #521 / ID `48568771425` tested preparation HEAD `adfd12c0fc1ffa693622b7dd8344c94adfef2785` on a `pull_request` event and passed 740 tests.

The CFG validator checks a local single-block contract only. It is not a graph-wide CFG verifier; the Python CFG verifier remains authoritative.

## Integration status
PR #35 was merged into `mission/atom-v0-8-prep-001` on 2026-12-10. The merged branch includes the typed-expression validator, CFG Block/Terminator Validator, semantic identity, compiler-entry SCC recursion rejection and provenance guards. PR #34 remains open and unmerged; it targets `mission/atom-v0-7-core-001`. Do not state that these V0.8 components are still separate from or absent from the preparation branch.

## Scope boundary
These are real ATOM source functions compiled and executed by the existing compiler/VM. They are bounded helper components. They are not integrated as replacements for the authoritative semantic builder, do not constitute a self-hosted compiler, and do not replace Python logic. Python compiler and VM remain authoritative.

## Remaining candidates and acceptance gaps
- Deterministic semantic record checksum helper remains a future candidate after canonical serialization input is specified.
- Full Source Span → AST Node → Semantic Entity → Typed IR → CFG → MXBC adversarial identity-chain verification remains outstanding.
- Generated CFG campaign currently covers 500 single-block cases, not multi-block/join-heavy CFGs.
- Native String runtime/ABI remains unimplemented.

Every component requires source, exact compile entry, deterministic VM output, positive/negative cases and exact-head CI log evidence.
