# P0-009 — Raw GitHub Actions Log Evidence (Selected Excerpts)

This file preserves verbatim selected lines from the raw GitHub Actions job logs. It is an excerpt, not a claim that the complete 865-line job log has been copied into this repository.

## Run #216 — Final Exact-SHA CI
- Run ID: 47989463097
- Job ID: 147217905090 (`compiler`)
- Tested commit: `d54db485cdce246b74d668e8741d6459a787d74b`
- Event: push
- Runner: Linux
- Python: 3.11.18
- Conclusion: SUCCESS; all 15 job steps completed.
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47989463097

### Six loop tests and full suite — verbatim raw log lines
```text
2026-12-08T04:49:26.0093732Z test_bool_condition_is_accepted (test_while_loop_p009.WhileLoopP009Tests.test_bool_condition_is_accepted) ... ok
2026-12-08T04:49:26.0102051Z test_nested_if_and_multiple_loop_iterations (test_while_loop_p009.WhileLoopP009Tests.test_nested_if_and_multiple_loop_iterations) ... ok
2026-12-08T04:49:26.0104292Z test_non_bool_condition_is_rejected (test_while_loop_p009.WhileLoopP009Tests.test_non_bool_condition_is_rejected) ... ok
2026-12-08T04:49:26.0107953Z test_non_terminating_loop_stops_at_instruction_budget (test_while_loop_p009.WhileLoopP009Tests.test_non_terminating_loop_stops_at_instruction_budget) ... ok
2026-12-08T04:49:26.0114306Z test_requested_five_iteration_loop_returns_ten (test_while_loop_p009.WhileLoopP009Tests.test_requested_five_iteration_loop_returns_ten) ... ok
2026-12-08T04:49:26.0119330Z test_zero_iteration_loop_preserves_initial_value (test_while_loop_p009.WhileLoopP009Tests.test_zero_iteration_loop_preserves_initial_value) ... ok
2026-12-08T04:49:26.0120715Z Ran 454 tests in 1.444s
2026-12-08T04:49:26.3666139Z   "commit": "d54db485cdce246b74d668e8741d6459a787d74b",
2026-12-08T04:49:26.3666616Z   "event": "push",
2026-12-08T04:49:26.3666939Z   "python": "3.11.18",
2026-12-08T04:49:26.3667276Z   "runner": "Linux",
```

## Run #215 — Historical Evidence (preserved)
- Run ID: 47989410511
- Job ID: 147217782458 (`compiler`)
- Tested commit: `7803ad5b28d2fbbd533f97b9123390cbe3145e39`
- Event: push
- Runner: Linux
- Python: 3.11.18
- Conclusion: SUCCESS; all 15 job steps completed.
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47989410511

### Six loop tests and full suite — verbatim raw log lines
```text
2026-12-08T04:49:09.5292935Z test_bool_condition_is_accepted (test_while_loop_p009.WhileLoopP009Tests.test_bool_condition_is_accepted) ... ok
2026-12-08T04:49:09.5308582Z test_nested_if_and_multiple_loop_iterations (test_while_loop_p009.WhileLoopP009Tests.test_nested_if_and_multiple_loop_iterations) ... ok
2026-12-08T04:49:09.5312719Z test_non_bool_condition_is_rejected (test_while_loop_p009.WhileLoopP009Tests.test_non_bool_condition_is_rejected) ... ok
2026-12-08T04:49:09.5319060Z test_non_terminating_loop_stops_at_instruction_budget (test_while_loop_p009.WhileLoopP009Tests.test_non_terminating_loop_stops_at_instruction_budget) ... ok
2026-12-08T04:49:09.5330640Z test_requested_five_iteration_loop_returns_ten (test_while_loop_p009.WhileLoopP009Tests.test_requested_five_iteration_loop_returns_ten) ... ok
2026-12-08T04:49:09.5340106Z test_zero_iteration_loop_preserves_initial_value (test_while_loop_p009.WhileLoopP009Tests.test_zero_iteration_loop_preserves_initial_value) ... ok
2026-12-08T04:49:09.5342866Z Ran 454 tests in 2.910s
2026-12-08T04:49:10.1314894Z   "commit": "7803ad5b28d2fbbd533f97b9123390cbe3145e39",
2026-12-08T04:49:10.1315597Z   "event": "push",
2026-12-08T04:49:10.1316403Z   "python": "3.11.18",
2026-12-08T04:49:10.1316924Z   "runner": "Linux",
```

## Earlier implementation-stage history — Run #211
Run #211 (ID 47989151334) tested commit `0bffbc801fda992b7e20c6a0a749f73dc1db3d82` and also reported 454/454 with the same six loop tests passing. It remains historical implementation-stage evidence; it is not the final branch HEAD.

## Reconciliation rule
Run #216 is the authoritative final exact-HEAD evidence because its tested commit exactly matches the P0-009 final SHA. Run #215 and #211 are retained as historical runs and are not substituted for Run #216.
