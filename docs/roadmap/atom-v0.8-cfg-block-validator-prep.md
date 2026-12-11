# CFG Block/Terminator Validator — V0.8 next component preparation

Status: PREPARED DESIGN; not yet an executable ATOM component.

Planned ATOM entry point:
`validate_cfg_block(block_id, terminator_kind, successor_count, predecessor_count, terminator_is_last)`

Initial bounded integer contract:
- block_id >= 0
- terminator_kind is one of JUMP, BRANCH, RETURN (encoded as 1, 2, 3)
- JUMP has exactly one successor; BRANCH exactly two; RETURN zero
- predecessor_count is nonnegative
- terminator_is_last must be true
- reject unknown terminators and inconsistent edge cardinality

Implementation sequence:
1. Author the validator in ATOM using only current Int/Bool operations.
2. Compile with compile_source_v06 and execute in run_mxbc_v2.
3. Add positive and negative cases, deterministic bytecode assertion, and CI.
4. Keep full graph-wide validation in Python verifier until ATOM gains structured collections/loops and the component has parity evidence.

No CFG or MXBC v2 format changes are included.
