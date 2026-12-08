# P0-004 Test Results

## Final exact-SHA CI
- Tested commit: `f496c07abe4d2ea2a5b6d1794e4f9dfa53f7be16`
- Full repository suite: **387/387 PASS**
- Failures: 0
- Errors: 0
- Skips: 0
- Workflow Run: [47973361769](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47973361769)
- Job: `147164744063`

## New P0-004 source tests
Eleven tests cover:
- Cases A-F (nested scope, scope escape, branch isolation, independent branch locals, nested lifetime, nested escape).
- Exact source diagnostic filename/line/column/category/fragment/caret.
- UTF-8 byte offsets and Unicode code-point columns.
- LF, CRLF and CR line-ending source-span mapping.
- KILL_LOCAL at normal scope exit.
- No dead cleanup after RETURN.
- CI-emitted AST, typed CFG and diagnostic snapshots for all six source cases.

## CI diagnostic history retained
- Run 47972237474, SHA `85fcd489c28c12a9ff72982fe52b6a4b959a4fb5`: 385 tests; 382 passed, 2 failed, 1 error.
- Run 47972348452, SHA `d423e13afe0567b9c59f2dd04f4b09f98a283dc1`: 385 tests; 384 passed, 1 failed.
- Run 47972582307, SHA `6425b2d8920cd244586f1269cdbb9223374c0411`: 385/385 PASS.
- Run 47972732670, SHA `793e0e508fa00d3c57131024e21524780ed4c389`: 386/386 PASS.
- Run 47973152558, SHA `5f7a1b634752ba07a9c36d7b933a0bdb655370d1`: 387/387 PASS.
- Final run 47973361769, exact final SHA above: 387/387 PASS, including AST snapshots for invalid source cases.

Earlier failed runs are retained and are not substituted for the final result.
