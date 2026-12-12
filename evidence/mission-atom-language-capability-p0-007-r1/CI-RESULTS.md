# P0-007 R1 — Exact-SHA CI Results

Starting SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783
R1 implementation/test SHA: 70970499a3147ca9fb33080bade5f43b3eacc3e2
Final evidence SHA before this reconciliation: 592536d863371b0c07192bf3d746ef8eb351bf6a

## Run #180 — Implementation/Test Revision
- Run ID: 47984552939 (Run #180)
- Tested SHA: 70970499a3147ca9fb33080bade5f43b3eacc3e2
- Conclusion: SUCCESS
- Full repository suite: 442 tests, 442 passed, 0 failed, 0 errors, 0 skipped.
- Dedicated R1 integration tests: 10/10 passed.
- Frozen contract tests: 4/4 passed.
- Structured control-flow tests: 31/31 passed.
- Job ID: 147201684855; all job steps completed successfully.

## Run #181 — Final Evidence Revision
- Run ID: 47984870368 (Run #181)
- Tested SHA / head_sha: 592536d863371b0c07192bf3d746ef8eb351bf6a
- Final branch HEAD at that run: 592536d863371b0c07192bf3d746ef8eb351bf6a
- Branch HEAD equals Run #181 head_sha: VERIFIED.
- Conclusion: SUCCESS.
- Job ID: 147202749133.
- All 15 job steps: SUCCESS.
- Full repository suite: 442 tests, 442 passed, 0 failed, 0 errors, 0 skipped. This count was independently extracted from the Run #181 job log ("Ran 442 tests in 1.320s").
- Dedicated R1 integration module: 10 test cases; all shown as "ok" in the Run #181 job log.
- Grouped commands in Run #181: language v0.2 17; integrated compiler/runtime 11; compiler vertical slice 13; structured control flow 31; v0.1 compatibility 14; frozen MXBC v2 contract 4. These commands overlap the full suite and are not additive.

Run #180 and Run #181 are distinct workflow executions on distinct SHAs. Their counts are reported separately; no combined or synthetic test total is calculated.

## Failed Iteration History — Run #179
- Run ID: 47984421055 (Run #179)
- Tested SHA: aee5a157fa0d13fd89ec48e60cdd0c1109bb380a
- Result: FAILURE; 442 tests executed with 4 assertion failures.
- The failed assertions exposed test-harness defects: selecting the wrong function entry when checking CFG for a non-first entry function; applying a String-specific BoolLiteral assertion to an Int/Bool regression; and an incorrect MXBC version-header assertion. Corrections were made in the successful R1 implementation/test SHA. The failed run remains part of the history and is not reclassified as PASS.

## Frozen Contract and Compatibility Boundary
Frozen contract path: docs/architecture/mxbc-v2-binary-contract-v1.0.md
Frozen contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac (unchanged).
No String Type ID, String opcode, runtime String representation/allocation, String local/parameter/return, MXBC section, or wire-format change was introduced. Compile-time String expressions fold to existing Bool constants before CFG/MXBC lowering.

Run #180: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47984552939
Run #181: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47984870368
Run #179: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47984421055

Independent review: INDEPENDENT_REVIEW_PENDING.
Owner acceptance: PENDING.

## Finalization Verification Addendum — Run #185

- Run: #185 / 47986019162 (Finalization Commit CI).
- Tested SHA: 0f2e244b4f3ce721173e50a2e86b9e7102f829e1.
- Job ID: 147206575882.
- Conclusion: SUCCESS.
- All 15 job steps: SUCCESS (steps 1–12 and post/complete steps 23–25).
- Full repository suite: 442 tests run, 442 passed, 0 failures, 0 errors, 0 skips. Independently extracted from the raw job log: "Ran 442 tests in 1.486s".
- The six additional grouped test commands are separate overlapping checks (17, 11, 13, 31, 14, 4); they are not additive to the full-suite count.

Run #180 (tested SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2; SUCCESS; 442/442), Run #181 (tested SHA 592536d863371b0c07192bf3d746ef8eb351bf6a; SUCCESS; exact tested SHA verified; 442/442), and Run #185 (tested SHA 0f2e244b4f3ce721173e50a2e86b9e7102f829e1; SUCCESS; 442/442) are distinct runs and are reported separately. No combined test total is calculated.

Run #179 remains recorded as FAILURE: 442 tests with four assertion failures caused by test-harness defects (incorrect entry-function selection, over-broad BoolLiteral assertion, and incorrect MXBC version-header assertion). It is not reclassified as PASS.

Frozen MXBC v2.0 contract blob SHA remains c01268d49cda864254cd70cc012f9d88e3df7fac. Compatibility boundary unchanged: no String Type ID/opcode, runtime String representation/allocation, String local/parameter/return, section, or wire-format change.

Raw Run #185 job log: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47986019162
Independent review: INDEPENDENT_REVIEW_PENDING.
Owner acceptance: PENDING.
