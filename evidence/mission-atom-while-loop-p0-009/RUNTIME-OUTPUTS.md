# P0-009 Runtime Outputs

Execution evidence is from the passing exact-SHA CI test run 47989151334, tested SHA 0bffbc801fda992b7e20c6a0a749f73dc1db3d82.

| Scenario | VM assertion / outcome |
|---|---|
| Requested loop: sum 0 through 4 | `result["value"] == 10` |
| Zero iterations | `result["value"] == 9` |
| Nested if/else over four iterations | `result["value"] == 6` |
| Bool condition | `result["value"] == 0` |
| Int condition | Rejected by semantic analysis: `while condition must be Bool` |
| Infinite loop | VM stops at configured test budget 40 with `MXBCV2RuntimeError: Instruction budget exceeded` |

The test harness asserts these results; the CI log records each test as `ok`. The workflow does not separately print a full instruction trace or the returned scalar values, so no unrecorded trace is claimed.
