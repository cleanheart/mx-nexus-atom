# Runtime Demonstration

Pipeline for each valid example: Source -> Lexer/Parser -> Semantic Analysis -> String Constant Folding -> CFG -> MXBC v2.0 Encode -> Decode/Verify -> MXBC v2.0 VM.

| Example | Compile/Decode | Actual VM output | Evidence |
|---|---|---|---|
| examples/string_literal_p007.atom | PASS | true | P0-007 test_ascii_string_literal_folds_to_existing_bool and test_utf8_unicode_literal_full_mxbc_pipeline |
| examples/string_concat_p007.atom | PASS | true | P0-007 test_string_concatenation_constant_folding_example |
| examples/string_equality_p007.atom | PASS | true | P0-007 test_string_equality_example |

All three values were asserted from run_mxbc_v2 over encoded and decoded MXBC v2.0 artifacts. Exact-SHA Actions run #177 / 47981177761, job 147190594034, tested source SHA 645151d51b015e24665997cdcdf026b814e3f973. The resulting instruction sequence for the literal/equality case is existing CONST_BOOL; no String opcode is present.
