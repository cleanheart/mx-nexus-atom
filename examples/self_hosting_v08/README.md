# ATOM v0.8 executable compiler components

These examples are small ATOM programs compiled by the existing ATOM compiler
and executed by the MXBC v2 VM. They are executable language components, not
production compiler plugins and not a compiler pipeline written in ATOM.

All three components are compiled through the v0.8 compiler entry point
(`mx.semantic_identity_v08.compile_source_v08`), which enforces the v0.8
recursion policy through the iterative strongly connected components guard
before any artifact is emitted.

## Binding contract validator

Source: `binding_contract_validator.atom`
Entry: `validate_binding_contract(kind, declared_type, initializer_type, duplicate, shadows)`

Contract:
- kind 1 = local declaration; kind 2 = parameter
- type 1 = Int; type 2 = Bool
- a local initializer type must equal the declared type
- a parameter initializer type must be 0 (no initializer)
- duplicate and shadows are 0 when absent and nonzero when present

Regression: `python -m unittest tests.test_self_hosting_v08 -v`

The test compiles the ATOM source through `compile_source_v08`, checks
deterministic MXBC v2 output and executes four positive and seven negative
cases in the VM.

## Typed expression validator

Source: `typed_expression_validator.atom`
Entry: `validate_typed_expression(operator_kind, left_type, right_type, result_type)`

Contract:
- operator kind 1 requires Int operands and an Int result
- operator kind 2 requires equal operand types and a Bool result
- operator kind 3 requires Int operands and a Bool result
- any other operator kind is rejected

Regression: `python -m unittest tests.test_typed_expression_validator_v08 -v`

The test compiles the ATOM source through `compile_source_v08`, checks
deterministic MXBC v2 output and executes nine positive and negative cases in
the VM.

## CFG Block/Terminator Validator

Source: `cfg_block_validator.atom`
Entry: `validate_cfg_block(block_id, terminator_kind, successor_count, predecessor_count, terminator_is_last)`

Contract:
- block_id and predecessor_count must be nonnegative
- the terminator must be the final instruction
- kind 1 = JUMP, exactly one successor
- kind 2 = BRANCH, exactly two successors
- kind 3 = RETURN, zero successors
- unknown terminator kinds are rejected

Regression: `python -m unittest tests.test_cfg_block_validator_v08 -v`

The test compiles the ATOM source through `compile_source_v08`, verifies
deterministic MXBC v2 output and executes 11 positive and negative cases in
the VM.

The validator is deliberately local to one block. It does not establish that
successor IDs exist, that predecessor and successor edges agree across blocks,
that all blocks are reachable, or that the whole graph is well formed. Those
graph-wide checks remain the responsibility of the existing Python CFG
verifier.

## Manual compile and execution

```bash
python tools/atomc_v08.py typed_expression_validator.atom \
    --entry validate_typed_expression --run 1 1 1 1
```

The command prints the recursion policy, the semantic and provenance digests,
the canonical byte length, the graph components, the MXBC verification state,
the MXBC digest and, with `--run`, the VM result. A recursive program is
rejected before any artifact is emitted and the command exits with status 1.
