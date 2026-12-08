# P0-009 Test Results

## Dedicated source-to-VM tests
All six tests below were executed by GitHub Actions on exact tested SHA 0bffbc801fda992b7e20c6a0a749f73dc1db3d82 and reported `ok`:

1. `test_requested_five_iteration_loop_returns_ten` — PASS; Source → Parse → Semantic Analysis → CFG verification → MXBC v2.0 encode/decode → VM; asserts result 10 and verifies a backward JUMP edge.
2. `test_zero_iteration_loop_preserves_initial_value` — PASS; asserts result 9.
3. `test_nested_if_and_multiple_loop_iterations` — PASS; asserts result 6.
4. `test_non_bool_condition_is_rejected` — PASS; semantic analysis rejects Int condition.
5. `test_bool_condition_is_accepted` — PASS; zero-iteration Bool loop returns 0.
6. `test_non_terminating_loop_stops_at_instruction_budget` — PASS; bounded VM run raises `Instruction budget exceeded`.

## Exact-SHA CI
- Workflow run: 47989151334
- Job: 147216902344 (`compiler`)
- Tested SHA: 0bffbc801fda992b7e20c6a0a749f73dc1db3d82
- Conclusion: SUCCESS; all 15 job steps completed successfully.
- Full repository suite: 454 tests, 1.218s, OK.
- Additional grouped suites recorded by workflow: ATOM v0.2/CFG, integrated runtime, v0.1 compatibility, and MXBC v2 contract. These groups overlap the full suite and must not be added to 454.
- Raw job log contains all six P0-009 test names with `ok`.

Run URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47989151334
