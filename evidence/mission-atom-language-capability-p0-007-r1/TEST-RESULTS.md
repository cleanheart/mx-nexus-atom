# P0-007 R1 — Test Results

Successful exact-SHA run: #180 / 47984552939
Tested SHA: 70970499a3147ca9fb33080bade5f43b3eacc3e2
Conclusion: SUCCESS
Full repository suite: 442/442 PASS (0 failures, 0 errors, 0 skips).
Dedicated R1 integration tests: 10/10 PASS.

R1 test cases:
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

Additional grouped CI results (overlapping commands, not additive): language v0.2 17/17; integrated compiler/runtime 11/11; compiler vertical slice 13/13; structured control-flow compiler/verifier 31/31; explicit v0.1 regression 14/14; frozen contract 4/4.

Failed iteration history: Run #179 / 47984421055 failed 4 assertions in 442 tests. Assertions were corrected; no failed result was reclassified as PASS.
