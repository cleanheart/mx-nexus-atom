# P0-007 R1 — Test Results

## Run #180 — Implementation/Test SHA
- Run: #180 / 47984552939
- Tested SHA: 70970499a3147ca9fb33080bade5f43b3eacc3e2
- Conclusion: SUCCESS.
- Full repository suite: 442/442 PASS; 0 failures, 0 errors, 0 skips.
- Dedicated R1 integration tests: 10/10 PASS.

## Run #181 — Final Evidence SHA
- Run: #181 / 47984870368
- Tested SHA: 592536d863371b0c07192bf3d746ef8eb351bf6a
- Conclusion: SUCCESS.
- Branch HEAD and Run #181 head_sha matched exactly: 592536d863371b0c07192bf3d746ef8eb351bf6a.
- Job ID: 147202749133; all 15 job steps succeeded.
- Full repository suite: 442 tests, 442 passed, 0 failed, 0 errors, 0 skipped. Independently extracted from the raw job log: "Ran 442 tests in 1.320s".
- Dedicated R1 integration tests: 10 individual test cases appear as successful ("ok") in the job log.

## R1 Test Cases
1. String equality -> true branch, full VM pipeline.
2. String inequality -> false condition -> else branch, full VM pipeline.
3. String concatenation in condition.
4. Nested String concatenation/equality in condition.
5. String + Int source-located semantic rejection.
6. Folded Bool condition before CFG lowering.
7. MXBC encode/decode and CFG verifier compatibility.
8. VM executes else rather than then for false condition.
9. Existing Int/Bool control-flow regression.
10. Frozen MXBC v2.0 opcode/header compatibility.

Run #181 grouped commands also report language v0.2 17, integrated compiler/runtime 11, compiler vertical slice 13, structured control-flow compiler/verifier 31, explicit v0.1 regression 14, and frozen contract 4. These are overlapping test commands, not additive to the 442 full-suite result.

## Failed Iteration History
Run #179 / 47984421055 tested SHA aee5a157fa0d13fd89ec48e60cdd0c1109bb380a and failed 4 assertions in a 442-test run. The failures concerned incorrect entry-function selection in CFG assertions, an over-broad BoolLiteral expectation applied to the Int/Bool regression, and an incorrect MXBC version-header assertion. These defects were corrected before Run #180. The failed run remains recorded as failed.

Frozen MXBC v2.0 contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac (unchanged). No String opcode or MXBC wire-format extension is introduced.

Independent review: INDEPENDENT_REVIEW_PENDING.
Owner acceptance: PENDING.

## Finalization Verification Addendum — Run #185

- Run #185 / 47986019162; Finalization Commit CI.
- Tested SHA: 0f2e244b4f3ce721173e50a2e86b9e7102f829e1.
- Job ID: 147206575882; 15/15 job steps SUCCESS.
- Raw job log: "Ran 442 tests in 1.486s", followed by "OK". Full suite: 442/442 PASS; 0 failures, 0 errors, 0 skips.
- Grouped commands separately logged 17, 11, 13, 31, 14 and 4 tests. These overlap the full suite and must not be added to 442.

Run #180: tested SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2; SUCCESS; 442/442.
Run #181: tested SHA 592536d863371b0c07192bf3d746ef8eb351bf6a; SUCCESS; exact tested SHA verified; 442/442.
Run #185: tested SHA 0f2e244b4f3ce721173e50a2e86b9e7102f829e1; SUCCESS; 442/442.
All three results remain separate. Run #179 remains a historical FAILURE with four assertion failures; corrections were made before Run #180.

Frozen contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac (unchanged).
Independent review: INDEPENDENT_REVIEW_PENDING.
Owner acceptance: PENDING.
Raw Run #185 log: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47986019162
