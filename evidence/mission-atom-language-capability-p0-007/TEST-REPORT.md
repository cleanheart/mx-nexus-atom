# Test Report — P0-007 / R1

## P0-007 Exact-SHA Result
Source Implementation SHA: 645151d51b015e24665997cdcdf026b814e3f973
Evidence Commit SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783
Exact-SHA CI Run #178: 47981407826
Tested SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783
Full repository suite: 431 tests, 431 passed, 0 failed, 0 errors, 0 skipped.
P0-007 dedicated module: 14/14 passed.

Run #177 / 47981177761 tested Source Implementation SHA 645151d51b015e24665997cdcdf026b814e3f973. Run #178 / 47981407826 tested Evidence Commit SHA d3ac466ed1a2d66f90366b92d96b04bf501be783. These runs are distinct and their tested revisions are not conflated.

## R1 Exact-SHA Result
R1 tested SHA: 70970499a3147ca9fb33080bade5f43b3eacc3e2
R1 Actions Run #180 / 47984552939: SUCCESS.
Full repository suite: 442 tests, 442 passed, 0 failed, 0 errors, 0 skipped.
R1 dedicated integration tests: 10/10 passed.
ATOM v0.2 language tests: 17 passed.
Integrated v0.2 compiler/runtime: 11 passed.
Compiler vertical slice: 13 passed.
Structured control-flow compiler/verifier: 31 passed.
Explicit v0.1 compatibility regression: 14 passed.
Frozen MXBC v2 contract tests: 4 passed.

Run #179 / 47984421055 was an earlier failed R1 attempt: 442 tests, 4 assertion failures. The selected-entry lookup, Bool-fold expectation scope and version-header assertion were corrected; Run #180 passed the complete suite.

The grouped workflow commands overlap the full repository suite and are not additive. R1 tests exercise both branch outcomes through Source -> Parse -> Semantic Analysis -> String Constant Folding -> CFG -> MXBC encode/decode/verify -> VM.
