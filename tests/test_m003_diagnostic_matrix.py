import unittest

from mx.native_v04_pipeline import NativeV04Error, compile_native_v04


class Mission003DiagnosticMatrixTests(unittest.TestCase):
    """Twenty focused positive/negative frontend and semantic scenarios."""

    def test_twenty_focused_diagnostic_and_acceptance_scenarios(self):
        scenarios = [
            ("positive_int_inference", True, None, """fn main() -> Int:
    let value = 42
    return value
"""),
            ("positive_bool_inference", True, None, """fn main() -> Int:
    let flag = true
    if flag:
        return 1
    else:
        return 0
"""),
            ("positive_arithmetic_inference", True, None, """fn main() -> Int:
    let value = 20 + 22
    return value
"""),
            ("positive_shadowing", True, None, """fn main() -> Int:
    let value: Int = 7
    if true:
        let value: Int = 9
    else:
        let other: Int = 10
    return value
"""),
            ("positive_mutable_update", True, None, """fn main() -> Int:
    let value = 1
    value = value + 1
    return value
"""),
            ("positive_branch_initialization", True, None, """fn main() -> Int:
    let value: Int
    if true:
        value = 10
    else:
        value = 20
    return value
"""),
            ("positive_nested_branch_initialization", True, None, """fn main() -> Int:
    let value: Int
    if true:
        if false:
            value = 1
        else:
            value = 2
    else:
        value = 3
    return value
"""),
            ("positive_for_initializer", True, None, """fn main() -> Int:
    let total: Int = 0
    for (let index = 0; index < 3; index = index + 1):
        total = total + index
    return total
"""),
            ("negative_unknown_inference", False, "V04-INFERENCE-001", """fn main() -> Int:
    let value = missing_value
    return 0
"""),
            ("negative_inference_operator_conflict", False, "V04-INFERENCE-001", """fn main() -> Int:
    let value = true + 1
    return 0
"""),
            ("negative_declared_type_conflict", False, "V04-TYPE-DECLARATION-001", """fn main() -> Int:
    let value: Int = true
    return 0
"""),
            ("negative_mutable_update_type_conflict", False, "V04-TYPE-ASSIGN-001", """fn main() -> Int:
    let value = 1
    value = true
    return 0
"""),
            ("negative_unknown_symbol", False, "V04-NAME-001", """fn main() -> Int:
    return missing_value
"""),
            ("negative_unknown_function", False, "V04-CALL-UNDEFINED-001", """fn main() -> Int:
    return missing_function()
"""),
            ("negative_function_arity", False, "V04-CALL-ARITY-001", """fn add(left: Int, right: Int) -> Int:
    return left + right
fn main() -> Int:
    return add(1)
"""),
            ("negative_function_argument_type", False, "V04-CALL-TYPE-001", """fn add(left: Int) -> Int:
    return left
fn main() -> Int:
    return add(true)
"""),
            ("negative_missing_return_path", False, "V04-FLOW-RETURN-001", """fn main() -> Int:
    if true:
        return 1
    else:
        let value: Int = 2
"""),
            ("negative_branch_definite_assignment", False, "V04-FLOW-UNINITIALIZED-001", """fn main() -> Int:
    let value: Int
    if true:
        value = 1
    else:
        let other: Int = 2
    return value
"""),
            ("negative_zero_iteration_loop_assignment", False, "V04-FLOW-UNINITIALIZED-001", """fn main() -> Int:
    let value: Int
    while false:
        value = 1
    return value
"""),
            ("negative_malformed_parser_input", False, "V04-PARSE-002", """fn main() -> Int:
    let value: Int = )
    return 0
"""),
        ]
        self.assertEqual(len(scenarios), 20)
        for name, should_compile, expected_code, source in scenarios:
            with self.subTest(scenario=name):
                if should_compile:
                    result = compile_native_v04(source, "en", entry="main")
                    self.assertEqual(result.compiler_result, "SUCCESS")
                    self.assertEqual(result.verification_result, "MXBC_V2_VERIFIED")
                else:
                    with self.assertRaises(NativeV04Error) as caught:
                        compile_native_v04(source, "en", entry="main")
                    codes = {item.code for item in caught.exception.diagnostics}
                    if not codes:
                        codes = {caught.exception.code}
                    self.assertIn(expected_code, codes)


if __name__ == "__main__":
    unittest.main()
