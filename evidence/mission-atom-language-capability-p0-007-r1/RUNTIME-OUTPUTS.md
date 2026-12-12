# P0-007 R1 — Runtime Demonstration

Example: examples/string_condition_p007.atom

## Pipeline
Source -> Parse -> Semantic Analysis -> String Constant Folding -> CFG lowering -> CFG verifier -> MXBC v2.0 Encode -> Decode/Verify -> MXBC v2.0 VM.

## Expected and Actual VM Results
The R1 integration cases execute the encoded and decoded artifact in the VM.

| Entry | Expected | Actual | Branch |
|---|---:|---:|---|
| string_true_path | 101 | 101 | true |
| string_false_path | 404 | 404 | else (condition false) |
| string_nested_path | 505 | 505 | true |

The first source condition is "MX" + "ATOM" == "MXATOM".
The second is "MX" + "ATOM" != "MXATOM".
The third is ("M" + "X") + ("A" + "TOM") == "MXATOM".

The test verifies that each String expression is folded before CFG lowering. The resulting Bool condition is represented using existing CONST_BOOL and BRANCH operations. For string_false_path, the encoded/decoded condition is false and the VM returns 404 from the else branch rather than 303 from the then branch. No runtime String object or String opcode is created.

## Exact-SHA CI Provenance
- Run #180 / 47984552939 tested implementation/test SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2; SUCCESS; 442/442 full suite; 10/10 R1 integration tests.
- Run #181 / 47984870368 tested final evidence SHA 592536d863371b0c07192bf3d746ef8eb351bf6a; SUCCESS; branch HEAD equaled run head_sha; raw job log shows 442 tests run and passed, and all 10 R1 integration tests succeeded.

Run #179 / 47984421055 is retained as a failed earlier iteration: 442 tests with 4 assertion failures. It is not counted as a passing run.

Frozen MXBC v2.0 contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac (unchanged). Compile-time String folding does not add String runtime representation, allocation, opcode, Type ID, section, or wire-format changes.

Independent review: INDEPENDENT_REVIEW_PENDING.
Owner acceptance: PENDING.

## Finalization Verification Addendum — Run #185

Run #185 / 47986019162 is the Finalization Commit CI for tested SHA 0f2e244b4f3ce721173e50a2e86b9e7102f829e1 (Job 147206575882). Conclusion SUCCESS; all 15 job steps succeeded. The raw job log independently records "Ran 442 tests in 1.486s" and "OK": 442/442, no failures/errors/skips.

Separate CI provenance:
- Run #180: SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2; SUCCESS; 442/442.
- Run #181: SHA 592536d863371b0c07192bf3d746ef8eb351bf6a; SUCCESS; exact tested SHA verified; 442/442.
- Run #185: SHA 0f2e244b4f3ce721173e50a2e86b9e7102f829e1; SUCCESS; 442/442.
Run #179 remains historical FAILURE with four assertion failures; it is not counted as a passing run.

Frozen MXBC v2.0 contract blob SHA remains c01268d49cda864254cd70cc012f9d88e3df7fac. No runtime String object/opcode, Type ID, section, or wire-format change.

Independent review: INDEPENDENT_REVIEW_PENDING.
Owner acceptance: PENDING.
Run #185: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47986019162
