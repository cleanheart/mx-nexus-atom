# Test Results — Mission P0-002

Final candidate commit SHA: `6dea33cc6f1999b0c0020c4a0db2205261e532d7`
Workflow: `ATOM compiler and full regression`
Python: 3.11.18; GitHub-hosted Linux x86_64 runner.

## Exact-SHA successful run

[Run 47967456441](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967456441) — conclusion: **success**.

| Workflow step | Result | Test count from log |
|---|---|---:|
| Full repository suite | PASS | 367 |
| ATOM language v0.2 | PASS | 17 |
| Integrated v0.2 compiler/runtime | PASS | 11 |
| Compiler vertical slice | PASS | 13 |
| Structured control-flow compiler + CFG verifier | PASS | 25 |
| Explicit v0.1 compatibility regression | PASS | 14 |
| Frozen MXBC v2 contract tests | PASS | 4 |

The full repository suite reported `Ran 367 tests` and no failures. All subsequent dedicated workflow steps completed successfully.

## Failed attempts and correction trace

- Run 47967030656, SHA `5c034db7b218aef0de69164f2d6697d3f759d546`: failed import due to a literal escaped newline in a new test.
- Run 47967141537 (pull_request) and 47967144043 (push), SHA `90d584b3832942e111bc1d9adf61c3b258e9af16`: full suite discovered 367 tests and failed one assertion because the expected TYPES byte string contained literal backslash characters instead of byte escapes.
- Corrected the assertion to compare actual six-byte value `02 00 01 00 02 00`.
- Run 47967456441 on final candidate SHA `6dea33cc6f1999b0c0020c4a0db2205261e532d7`: all seven workflow test steps passed.

Failed runs are retained as diagnostic history; they are not counted as passing evidence.
