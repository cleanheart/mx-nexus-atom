# ATOM v0.8 executable compiler components

These examples are small ATOM programs compiled by the existing ATOM compiler and executed by the MXBC v2 VM. They are executable language components, not production compiler plugins.

## CFG Block/Terminator Validator

Source: `cfg_block_validator.atom`  
Entry: `validate_cfg_block(block_id, terminator_kind, successor_count, predecessor_count, terminator_is_last)`

Terminator kind values:
- `1`: JUMP — exactly one successor.
- `2`: BRANCH — exactly two successors.
- `3`: RETURN — zero successors.

The function returns `true` only when the local block contract is valid. It rejects negative block IDs/predecessor counts, non-final terminators, unknown kinds and invalid successor cardinalities.

The validator is deliberately local to one block. It does not establish that successor IDs exist, predecessor/successor edges agree across blocks, all blocks are reachable, or the whole graph is well formed. Those graph-wide checks remain the responsibility of the existing CFG verifier.

Regression:
`python -m unittest tests.test_cfg_block_validator_v08 -v`

The test compiles the ATOM source through `compile_source_v08`, verifies deterministic MXBC v2 output, and executes positive and negative cases in the VM.
