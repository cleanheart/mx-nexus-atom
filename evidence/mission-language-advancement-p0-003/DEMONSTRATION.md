# P0-003 Demonstration

## Valid source
`examples/branch_join_lifetime.atom`

Expected: parse, semantic type-check, lower to typed CFG, encode as MXBC v2.0, strict decode/verify, execute to Int 42 for both Bool inputs.

The corresponding test is `test_branch_join_source_compiles_to_verified_mxbc_and_executes` in `tests/test_mxbc_v2_roundtrip.py`.

## Invalid source
`examples/invalid_branch_condition.atom`

Expected: reject because an Int is used as an if condition; Bool is required.

The corresponding test is `test_invalid_source_reports_semantic_diagnostic`.

## CFG-level cases
A-E are represented by explicit typed CFG fixtures in `tests/test_control_flow_v2.py`. Their actual CI outcomes are pending until an exact final SHA workflow run completes.
