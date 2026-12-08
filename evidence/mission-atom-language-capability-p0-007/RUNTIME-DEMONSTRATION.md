# Runtime Demonstration

Each valid example is intended to pass Source -> Lexer/Parser -> Semantic Analysis -> String Constant Folding -> CFG -> MXBC v2.0 Encode -> Decode/Verify -> MXBC v2.0 VM. Expected outputs: string_literal_p007=true; string_concat_p007=true; string_equality_p007=true. Actual output, instruction count, and exact SHA must be copied from exact-SHA CI logs; until then those fields are PENDING.
