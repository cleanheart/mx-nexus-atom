# P0-009 Runtime Outputs — Final Evidence Reconciliation

Authoritative run: #216 (47989463097), exact tested SHA `d54db485cdce246b74d668e8741d6459a787d74b`.
Job: 147217905090; SUCCESS.

| Scenario | Assertion / observed test outcome |
|---|---|
| Requested sum loop 0..4 | `result["value"] == 10` — PASS |
| Zero iterations | `result["value"] == 9` — PASS |
| Nested if/else over four iterations | `result["value"] == 6` — PASS |
| Bool loop condition | Accepted; result 0 — PASS |
| Int loop condition | Semantic error: `while condition must be Bool` — PASS |
| Non-terminating loop | With test budget 40, VM raises `MXBCV2RuntimeError: Instruction budget exceeded` — PASS |

The six test methods and `Ran 454 tests in 1.444s` are preserved verbatim in RAW-CI-LOG-EXCERPTS.md from Run #216. The raw CI log records test method outcomes, not a separate scalar-output transcript; the values above are assertions in the test harness.

## Historical Run #215
Run #215 (47989410511), tested SHA `7803ad5b28d2fbbd533f97b9123390cbe3145e39`, also passed the six loop assertions and full 454-test suite (2.910s). This is historical evidence, not final-SHA evidence.
