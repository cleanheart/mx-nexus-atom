# P0-006 CI Results

## Implementation/test candidate
- Workflow: ATOM compiler and full regression
- Run ID: `47976578985` (run number 167)
- Job ID: `147175322169` (`compiler`)
- Event: `push`
- Tested SHA: `3c668e1a45793145509aef0287fffeb3150eb18a`
- Conclusion: SUCCESS
- Full suite: 417 run, 417 passed, 0 failed, 0 errors, 0 skipped.
- Dedicated P0-006 tests: 17 passed.
- Other workflow groups: ATOM v0.2 17; integrated compiler/runtime 11; compiler vertical slice 13; structured control-flow/CFG 31; v0.1 compatibility + bytecode 14; frozen MXBC v2 contract 4. These group totals overlap the full suite.
- [Run](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47976578985)

## Evidence-commit exact-SHA confirmation
- Run ID: `47977055913` (run number 173)
- Job ID: `147176951978` (`compiler`)
- Event: `push`
- Tested SHA: `2aaa68ccac576bdbd7863b1772392c5fbb1cab88`
- Conclusion: SUCCESS
- Full suite: 417 run, 417 passed, 0 failed, 0 errors, 0 skipped.
- Dedicated P0-006 tests: 17 passed.
- All substantive workflow steps succeeded, including checkout, Python setup, full repository suite, language v0.2, integrated compiler/runtime, compiler vertical slice, structured control-flow, v0.1 compatibility, frozen MXBC v2 contract, and tested-revision recording.
- [Run](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47977055913)

## Failed attempts preserved
- Run 47976423561 / SHA `72a7a601375351549684c8dffc42cbf4dd92b725`: 417 tests, one error because the overflow test expected the lower-level `RuntimeV2Error` rather than the actual `MXBCV2RuntimeError` raised by `run_mxbc_v2`.
- Run 47976505673 / SHA `fdf75245c7cb8d519349da7fbe2eebf79c3ed824`: same one test expectation error.
- Run 47976512771 / SHA `9190d33e6ce4a44608e28553f4440536e5fe37a1`: same one test expectation error.

The test was corrected to assert the actual MXBC runtime exception. A final documentation commit follows this record; its own exact-SHA CI is checked separately and reported in the mission closeout.
