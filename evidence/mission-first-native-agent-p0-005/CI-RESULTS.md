# P0-005 CI Results

First verified run:
- Workflow: ATOM compiler and full regression
- Trigger: push
- Run ID: `47974656491` (run number 157)
- Job ID: `147168968672` (`compiler`)
- Tested SHA: `d4452b7e0ada1b17cbfaa8ea040fa7db51ef4ce1`
- Result: SUCCESS
- Full suite: 398 run, 398 passed, 0 failed, 0 errors, 0 skipped.
- Workflow groups: ATOM v0.2 17; integrated compiler/runtime 11; compiler vertical slice 13; structured control-flow/CFG 31; v0.1 compatibility + bytecode 14; frozen MXBC v2 contract 4. Group totals overlap the full suite.

Run URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47974656491

This is the first successful P0-005 run, not the final revision's run. The final commit adds two more regression tests and updates evidence; its exact-SHA CI is pending. The final mission report must use that later run and SHA.
