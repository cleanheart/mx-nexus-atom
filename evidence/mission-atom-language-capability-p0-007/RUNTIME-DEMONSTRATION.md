# Runtime Demonstration — P0-007 / R1

## Original P0-007
Three valid source examples traversed Source -> Lexer/Parser -> Semantic Analysis -> String Constant Folding -> CFG -> MXBC v2.0 Encode -> Decode/Verify -> VM.
- string_literal_p007.atom: VM result true.
- string_concat_p007.atom: VM result true.
- string_equality_p007.atom: VM result true.
Invalid String + Int was rejected semantically with a source-located diagnostic.

Source Implementation SHA: 645151d51b015e24665997cdcdf026b814e3f973
Evidence Commit SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783
Exact-SHA CI Run #178: 47981407826
Tested SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783
Full suite: 431/431 PASS.

## R1 Structured Control-Flow
Example: examples/string_condition_p007.atom
The R1 tests assert actual VM return values after MXBC encoding and decoding:
- string_true_path: 101 — equality condition true; true branch returned 101.
- string_false_path: 404 — inequality condition false; else branch returned 404.
- string_nested_path: 505 — nested concatenation/equality true; true branch returned 505.

The folded condition is BoolLiteral before CFG lowering. CFG entry emits existing CONST_BOOL followed by BRANCH. No String opcode reaches MXBC. The VM follows the selected branch and returns the asserted integer.

R1 Run #180: 47984552939; tested SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2; SUCCESS; 442/442 full suite; 10/10 R1 tests.
