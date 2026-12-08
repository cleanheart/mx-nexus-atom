# P0-007 R1 — Runtime Demonstration

Example: examples/string_condition_p007.atom

Pipeline used by each integration test:
Source -> Parse -> Semantic Analysis -> String Constant Folding -> CFG lowering -> CFG verifier -> MXBC v2.0 Encode -> Decode/Verify -> MXBC v2.0 VM.

Expected and actual VM return values (asserted in Run #180 tests):
| Entry | Expected | Actual | Branch |
|---|---:|---:|---|
| string_true_path | 101 | 101 | true |
| string_false_path | 404 | 404 | else (condition false) |
| string_nested_path | 505 | 505 | true |

The first source condition is "MX" + "ATOM" == "MXATOM".
The second is "MX" + "ATOM" != "MXATOM".
The third is ("M" + "X") + ("A" + "TOM") == "MXATOM".

The test verifies the folded AST condition is BoolLiteral before CFG creation. Encoded entry block uses existing CONST_BOOL and BRANCH. The false entry's CONST_BOOL is false; VM returns 404, proving else selection. No runtime String is created.

Run #180: 47984552939; tested SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2.
