# P0-004 CI Results

## Final successful exact-SHA run
- Workflow: ATOM compiler and full regression
- Run ID: `47973152558`
- Run number: 153
- Job ID: `147164083474`
- Exact tested SHA: `5f7a1b634752ba07a9c36d7b933a0bdb655370d1`
- Event: push
- Conclusion: SUCCESS
- Full repository suite: 387 tests, all passed.
- Dedicated steps all passed:
  - ATOM v0.2: 17
  - Integrated v0.2 compiler/runtime: 11
  - Compiler vertical slice: 13
  - Structured control-flow compiler/verifier: 31
  - v0.1 compatibility: 14
  - Frozen MXBC v2 contract: 4
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47973152558

Dedicated test groups overlap the full suite; do not sum them into 387.

## Earlier runs
- 47972237474 and 47972348452 failed during test correction.
- 47972582307 passed 385/385.
- 47972732670 passed 386/386.
- Final run 47973152558 passed 387/387 on the exact final SHA.
