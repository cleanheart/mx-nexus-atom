# P0-004 Test Results

## Final exact-SHA CI
- Tested commit: `793e0e508fa00d3c57131024e21524780ed4c389`
- Full repository suite: **386/386 PASS**
- Failures: 0
- Errors: 0
- Skips: 0
- Workflow Run: [47972732670](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47972732670)
- Job: `147162654137`

## New P0-004 source tests
Ten tests cover:
- Cases A-F (nested scope, scope escape, branch isolation, independent branch locals, nested lifetime, nested escape).
- Exact source diagnostic file/line/column/category/fragment/caret.
- UTF-8 byte offsets and Unicode code-point columns.
- KILL_LOCAL at normal scope exit.
- No dead cleanup after RETURN.
- CI-emitted AST, typed CFG and diagnostic snapshots.

## CI diagnostic history retained
- Run 47972237474, SHA `85fcd489c28c12a9ff72982fe52b6a4b959a4fb5`: 385 tests; 382 passed, 2 failed, 1 error. Test line expectation and missing Bool runtime argument.
- Run 47972348452, SHA `d423e13afe0567b9c59f2dd04f4b09f98a283dc1`: 385 tests; 384 passed, 1 failed. One stale diagnostic line assertion.
- Run 47972582307, SHA `6425b2d8920cd244586f1269cdbb9223374c0411`: 385/385 PASS, before adding CI-emitted snapshot test.
- Final run 47972732670, exact final SHA above: 386/386 PASS.

Earlier failed runs are retained and are not substituted for the final result.
