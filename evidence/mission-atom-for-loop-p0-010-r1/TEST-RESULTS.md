# P0-010-R1 — Test Results

## Authoritative GitHub Actions Run #231

- Run ID: 47996965928
- Job ID: 147242585326
- Conclusion: SUCCESS
- Branch: mission/atom-for-loop-p0-010-r1
- Exact tested SHA: a3f2ca382c31e10b2793b927e277d8729c82476f
- Runner: Linux x86_64
- Python: 3.11.18
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47996965928

## Results

| Scope | Result |
|---|---:|
| Full repository suite | 474 PASS / 0 FAIL |
| Dedicated P0-010 counted-for suite | 20 PASS / 0 FAIL |
| ATOM v0.2 language tests | 17 PASS / 0 FAIL |
| Integrated v0.2 compiler/runtime | 11 PASS / 0 FAIL |
| Compiler vertical slice | 13 PASS / 0 FAIL |
| Structured control flow + CFG verifier | 31 PASS / 0 FAIL |
| v0.1 compatibility regression | 14 PASS / 0 FAIL |
| Frozen MXBC v2 contract tests | 4 PASS / 0 FAIL |

The 20 dedicated P0-010 tests include both F-01 diagnostic-position tests and the F-02 infinite counted-for budget test. All three appeared as `ok` in the full suite and the dedicated focused test step.

## F-02 runtime assertion

The infinite loop is compiled and verified, encoded to MXBC v2.0, and run with `max_steps=40`. The test asserts the exact exception message `Instruction budget exceeded`. The CI test passed.

## Failed intermediate attempts retained

Run #229 and #230 failed because the newly added tests incorrectly accessed `SourceSpan.start`; the actual data field is `start_offset`. This was corrected in the test code. Run #231 then passed the full and focused suites. No source failure was concealed.
