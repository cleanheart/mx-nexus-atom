# P0-009 Test Results — Final Evidence Reconciliation

## Authoritative final Exact-SHA CI: Run #216
- Run ID: 47989463097
- Job ID: 147217905090 (`compiler`)
- Tested SHA: `d54db485cdce246b74d668e8741d6459a787d74b` (exact final branch HEAD)
- Status: SUCCESS; 15/15 job steps successful.
- Full repository suite: 454 tests in 1.444s; all passed.
- Raw evidence: `RAW-CI-LOG-EXCERPTS.md` contains verbatim timestamps, all six P0-009 test names with `ok`, full-suite count, and tested SHA metadata.
- Run URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47989463097

## Six loop tests (Run #216)
1. `test_bool_condition_is_accepted` — PASS.
2. `test_nested_if_and_multiple_loop_iterations` — PASS.
3. `test_non_bool_condition_is_rejected` — PASS.
4. `test_non_terminating_loop_stops_at_instruction_budget` — PASS.
5. `test_requested_five_iteration_loop_returns_ten` — PASS.
6. `test_zero_iteration_loop_preserves_initial_value` — PASS.

## Historical Run #215 — retained
- Run ID: 47989410511; Job: 147217782458.
- Tested SHA: `7803ad5b28d2fbbd533f97b9123390cbe3145e39` (not final branch HEAD).
- SUCCESS; full suite 454 tests in 2.910s; all six loop tests reported `ok`.
- Historical log excerpt is preserved in `RAW-CI-LOG-EXCERPTS.md`.
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47989410511

## Earlier implementation-stage Run #211 — historical
- Run ID: 47989151334; tested SHA `0bffbc801fda992b7e20c6a0a749f73dc1db3d82`.
- SUCCESS; 454 tests; six loop tests passed.
- Retained as historical evidence, not a substitute for final SHA.

Grouped test-suite counts printed later in the workflow overlap the 454 full-suite run; do not add them to 454.
