# P0-004 CI Results

## Final successful exact-SHA run
- Workflow: ATOM compiler and full regression
- Run ID: `47972732670`
- Run number: 151
- Job ID: `147162654137`
- Exact tested SHA: `793e0e508fa00d3c57131024e21524780ed4c389`
- Event: push
- Conclusion: SUCCESS
- Full repository suite: 386 tests, all passed.
- Dedicated steps all passed:
  - ATOM v0.2: 17
  - Integrated v0.2 compiler/runtime: 11
  - Compiler vertical slice: 13
  - Structured control-flow compiler/verifier: 31
  - v0.1 compatibility: 14
  - Frozen MXBC v2 contract: 4
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47972732670

Dedicated test groups overlap the full suite; do not sum them into 386.

## Earlier failed runs
- 47972237474 — failed test fixture assumptions.
- 47972348452 — one stale expected line number.
- Both corrected before the final successful exact-SHA run.
