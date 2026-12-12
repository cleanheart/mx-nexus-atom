# MX-ATOM P0-010 — Raw CI Log Excerpts

Source: GitHub Actions Run #225, Job `compiler` (Job ID `147234424734`).  
Run URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47994489160  
Exact tested commit: `ddd9d82ced55a8c801822be0f18da05f0c41e040`

Selected excerpts copied from the decoded GitHub Actions job log. These are excerpts, not the complete log.

## Full repository suite

```text
Ran 471 tests in 1.272s
OK
```

## Dedicated P0-010 suite

```text
##[group]Run python -m unittest tests.test_for_loop_p010 -v
Ran 17 tests in 0.009s
OK
```

All 17 P0-010 test cases appeared with `... ok`, including:

```text
test_nested_counted_loops ... ok
test_requested_counted_loop_returns_ten ... ok
test_return_inside_body_bypasses_update_and_exits ... ok
test_update_runs_after_normal_body_completion ... ok
test_zero_iteration_preserves_initial_value ... ok
```

## Runtime evidence

The CI log emitted this exact prefix from the VM result line:

```text
P0-010 VM RESULT: {'value': 10, 'instructions_executed': 82,
```

## Exact tested revision / environment

```text
"commit": "ddd9d82ced55a8c801822be0f18da05f0c41e040",
"event": "push",
"python": "3.11.18",
"runner": "Linux",
"machine": "x86_64",
```

## Contract regression

```text
Ran 4 tests in 0.000s
OK
```

The full workflow completed with conclusion `success`. Raw job logs are available from the linked run.
