# Test Report

Exact-SHA source revision: 645151d51b015e24665997cdcdf026b814e3f973.

GitHub Actions run #177 / 47981177761, job 147190594034: SUCCESS.

- Full repository suite: 431 tests, 431 passed, 0 failed, 0 errors, 0 skipped.
- P0-007 dedicated module: 14 tests, all passed.
- ATOM v0.2 language tests: 17 passed.
- Integrated v0.2 compiler/runtime: 11 passed.
- Compiler vertical slice: 13 passed.
- Structured control-flow compiler/verifier: 31 passed.
- v0.1 compatibility regression: 14 passed.
- Frozen MXBC v2 contract tests: 4 passed.

The grouped workflow commands overlap the full suite and are not additive. The dedicated module verifies ASCII/UTF-8, empty strings, escapes, concatenation, equality, invalid operands, invalid escape, unterminated literal, source spans, constant-fold limit, runtime escape rejection, and Int/Bool regression.
