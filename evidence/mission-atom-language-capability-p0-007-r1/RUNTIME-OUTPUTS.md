# P0-007 R1 — Runtime Demonstration

Example: examples/string_condition_p007.atom

Pipeline: ATOM Source -> Parse -> Semantic Analysis -> String Constant Folding -> Structured CFG -> CFG Verification -> MXBC v2.0 Encode -> Decode/Verify -> MXBC v2.0 VM.

Expected results:
- string_true_path: 101 (condition "MX" + "ATOM" == "MXATOM" is true).
- string_false_path: 404 (condition "MX" + "ATOM" != "MXATOM" is false, so else branch returns 404).
- string_nested_path: 505 (nested concatenation equality is true).

Actual VM outputs: PENDING execution/CI. Do not treat expected values as actual outputs.
