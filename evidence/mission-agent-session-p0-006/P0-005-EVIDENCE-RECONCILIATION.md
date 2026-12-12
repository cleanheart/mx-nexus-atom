# P0-005 Evidence Reconciliation

## Correct final candidate

- Mission: `MX-ATOM-FIRST-NATIVE-AGENT-P0-005`
- Development branch: `mission/atom-first-native-agent-p0-005`
- Final tested SHA: `f2a3ae863d583d95d2c45e1d4638ddee09071403`
- Exact-SHA workflow run: [47975206984](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47975206984)
- Run number: 162
- Job ID: `147170813472`
- Event: `push`
- Workflow: `ATOM compiler and full regression`
- Job: `compiler`
- Conclusion: SUCCESS
- Full repository suite from raw job log: `Ran 400 tests`; all passed, 0 failures, 0 errors, 0 skips.

The final job metadata confirms all 25 listed steps completed. The substantive steps all concluded SUCCESS: checkout, Python setup, host architecture, full repository test suite, ATOM v0.2 tests, integrated v0.2 compiler/runtime, compiler vertical slice, structured control-flow compiler, v0.1 compatibility, frozen MXBC v2 contract, and tested-revision record. Post-job cleanup completed or was skipped as expected; the job conclusion is SUCCESS. The workflow run had no uploaded artifacts.

## Earlier 398-test run — historical, not final

- SHA: `d4452b7e0ada1b17cbfaa8ea040fa7db51ef4ce1`
- Run: [47974656491](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47974656491)
- Run number: 157
- Job ID: `147168968672`
- Event: `push`
- Result: 398/398 passed.

This is a valid earlier successful run, but it is not the final P0-005 candidate and must not be used as the final evidence.

## Final tested source links

All links below are pinned to final tested commit `f2a3ae863d583d95d2c45e1d4638ddee09071403`:

- [Agent source](https://github.com/cleanheart/mx-nexus-atom/blob/f2a3ae863d583d95d2c45e1d4638ddee09071403/examples/mx_agent_kernel_p005.atom)
- [P0-005 tests](https://github.com/cleanheart/mx-nexus-atom/blob/f2a3ae863d583d95d2c45e1d4638ddee09071403/tests/test_agent_kernel_p005.py)
- [Lexer](https://github.com/cleanheart/mx-nexus-atom/blob/f2a3ae863d583d95d2c45e1d4638ddee09071403/mx/lexer_v2.py)
- [Parser](https://github.com/cleanheart/mx-nexus-atom/blob/f2a3ae863d583d95d2c45e1d4638ddee09071403/mx/parser_v2.py)
- [P0-005 evidence directory](https://github.com/cleanheart/mx-nexus-atom/tree/f2a3ae863d583d95d2c45e1d4638ddee09071403/evidence/mission-first-native-agent-p0-005)

## Historical run ledger

Preserved as historical records; these are not added to or substituted for the final 400-test result:

| Run | SHA | Recorded result |
|---|---|---|
| 47972237474 | `85fcd489c28c12a9ff72982fe52b6a4b959a4fb5` | 385 tests: 382 passed, 2 failed, 1 error |
| 47972348452 | `d423e13afe0567b9c59f2dd04f4b09f98a283dc1` | 385 tests: 384 passed, 1 failed |
| 47972582307 | `6425b2d8920cd244586f1269cdbb9223374c0411` | 385/385 passed |
| 47972732670 | `793e0e508fa00d3c57131024e21524780ed4c389` | 386/386 passed |
| 47973152558 | `5f7a1b634752ba07a9c36d7b933a0bdb655370d1` | 387/387 passed |
| 47973361769 | `f496c07abe4d2ea2a5b6d1794e4f9dfa53f7be16` | 387/387 passed |
| 47974656491 | `d4452b7e0ada1b17cbfaa8ea040fa7db51ef4ce1` | 398/398 passed; earlier candidate |
| 47975206984 | `f2a3ae863d583d95d2c45e1d4638ddee09071403` | **400/400 passed; final candidate** |

## Reconciliation decision

The P0-005 development branch and its commit history are unchanged. The earlier report text was stale. This reconciliation is recorded on the P0-006 branch, and a corrected copy of the P0-005 mission report is included there. No P0-005 branch ref was moved or rewritten.
