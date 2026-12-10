# ATOM Self-hosting Advancement — V0.8 Preparation

## Existing V0.7 ATOM-authored components
The V0.7 source examples/self_hosting_v07/operator_and_function_contract_checker.atom contains:
1. infer_binary_result_type
2. validate_function_contract

The V0.7 test compiles each entry using compile_source_v06 and executes its MXBC through run_mxbc_v2. Run #493 complete compiler job log shows the V0.7 VM test passing. This demonstrates bounded ATOM-authored helpers, not a compiler pipeline written in ATOM.

## Third component prototype in this branch
File: examples/self_hosting_v08/binding_contract_validator.atom
Function: validate_binding_contract(kind, declared_type, initializer_type, duplicate, shadows)

Codes:
- kind 1 = local declaration; kind 2 = parameter
- type 1 = Int; type 2 = Bool
- local initializer_type must equal declared_type
- parameter initializer_type must be 0 (no initializer)
- duplicate/shadows are 0 when absent, nonzero when present

The function returns Bool and rejects unsupported kind/type IDs, duplicate declarations, forbidden shadowing, initializer mismatch and parameters with initializer.

Test: tests/test_self_hosting_v08.py
- Compiles the ATOM source with existing V0.6 compiler, selecting this function as entry.
- Executes the produced MXBC in existing VM.
- Covers four positive and seven negative input cases.
- CI is the required execution evidence. Until that CI succeeds, prototype is prepared, not verified.

## Scope boundary
This is a real ATOM source function and bounded compiler-policy helper. It is not integrated into authoritative semantic builder, does not parse AST nodes, does not emit IR/CFG/MXBC, and does not replace Python logic. Python compiler and VM remain authoritative. Do not call this a self-hosted compiler.

## Next component candidates
1. Binding record validator (current prototype).
2. Typed expression operator/type compatibility validator.
3. CFG block/terminator shape validator.
4. Deterministic semantic record checksum helper after canonical serialization input is specified.

Every component requires source, exact compile entry, deterministic VM output, positive/negative cases and CI log evidence.
