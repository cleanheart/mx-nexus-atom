# P0-004 CI Results

## Final successful exact-SHA run
- Workflow: ATOM compiler and full regression
- Run ID: `47973361769`
- Run number: 155
- Job ID: `147164744063`
- Exact tested SHA: `f496c07abe4d2ea2a5b6d1794e4f9dfa53f7be16`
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
- CI emitted AST snapshots for valid and invalid cases, typed CFG snapshots for accepted cases, and source diagnostics for rejected cases.
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47973361769

Dedicated test groups overlap the full suite; do not sum them into 387.
