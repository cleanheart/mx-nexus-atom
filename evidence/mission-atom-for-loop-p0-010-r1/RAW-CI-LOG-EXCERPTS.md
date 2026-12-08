# P0-010-R1 — Raw CI Log Excerpts

Source: GitHub Actions Run #231, Job #147242585326  
URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47996965928  
Exact tested SHA: `a3f2ca382c31e10b2793b927e277d8729c82476f`

## Full suite

```text
Ran 474 tests in 1.210s
OK
```

## Dedicated P0-010 tests

```text
Ran 20 tests in 0.011s
OK
```

Relevant tests:

```text
test_duplicate_for_initializer_diagnostic_points_to_let_token ... ok
test_infinite_counted_for_stops_at_instruction_budget ... ok
test_unknown_for_initializer_assignment_diagnostic_points_to_target ... ok
```

## Other regression groups

```text
Ran 17 tests ... OK
Ran 11 tests ... OK
Ran 13 tests ... OK
Ran 31 tests ... OK
Ran 14 tests ... OK
Ran 4 tests ... OK
```

## Environment and exact revision

```text
"commit": "a3f2ca382c31e10b2793b927e277d8729c82476f",
"event": "push",
"python": "3.11.18",
"runner": "Linux",
"machine": "x86_64",
```

The workflow job completed with conclusion `success`.
