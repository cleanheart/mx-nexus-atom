import unittest

from mx.native import EXAMPLE, parse as parse_v1, execute as execute_v1
from mx.parser_v2 import parse_v2
from mx.compiler_v2 import compile_v2
from mx.runtime_v2 import run_ir_v2, RuntimeV2Error


ADD_PROGRAM = """fn add(a: Int, b: Int) -> Int {
  let total: Int = a + b
  return total
}
fn twice(x: Int) -> Int {
  return add(x, x)
}
"""


class ATOMV2ExecutionTests(unittest.TestCase):
    def test_compile_and_execute_function_call(self):
        ir = compile_v2(parse_v2(ADD_PROGRAM), entry="twice")
        result = run_ir_v2(ir, [21])
        self.assertEqual(result["value"], 42)
        self.assertGreater(result["instructions_executed"], 0)
        self.assertTrue(result["trace"])

    def test_execute_arithmetic_precedence(self):
        source = "fn calc() -> Int { return 1 + 2 * 3 }"
        self.assertEqual(run_ir_v2(compile_v2(parse_v2(source)))["value"], 7)

    def test_execute_boolean_comparison(self):
        source = "fn is_small(x: Int) -> Bool { return x < 10 }"
        self.assertIs(run_ir_v2(compile_v2(parse_v2(source)), [9])["value"], True)
        self.assertIs(run_ir_v2(compile_v2(parse_v2(source)), [10])["value"], False)

    def test_boolean_equality_and_inequality(self):
        cases = (
            ("true == true", True),
            ("false == false", True),
            ("true != false", True),
            ("false != true", True),
            ("true == false", False),
            ("false != false", False),
        )
        for expression, expected in cases:
            source = f"fn compare() -> Bool {{ return {expression} }}"
            with self.subTest(expression=expression):
                ir = compile_v2(parse_v2(source))
                self.assertIs(run_ir_v2(ir)["value"], expected)

    def test_reject_mixed_int_bool_equality(self):
        for expression in ("1 == true", "false != 0"):
            source = f"fn compare() -> Bool {{ return {expression} }}"
            with self.subTest(expression=expression):
                with self.assertRaises(ValueError):
                    compile_v2(parse_v2(source))

    def test_checked_division_and_remainder(self):
        div = "fn calc(a: Int, b: Int) -> Int { return a / b }"
        mod = "fn calc(a: Int, b: Int) -> Int { return a % b }"
        self.assertEqual(run_ir_v2(compile_v2(parse_v2(div)), [-7, 3])["value"], -2)
        self.assertEqual(run_ir_v2(compile_v2(parse_v2(mod)), [-7, 3])["value"], -1)
        with self.assertRaises(RuntimeV2Error):
            run_ir_v2(compile_v2(parse_v2(div)), [1, 0])

    def test_reject_wrong_entry_arguments(self):
        ir = compile_v2(parse_v2(ADD_PROGRAM), entry="twice")
        with self.assertRaises(RuntimeV2Error):
            run_ir_v2(ir, [])
        with self.assertRaises(RuntimeV2Error):
            run_ir_v2(ir, [True])

    def test_reject_integer_overflow(self):
        source = "fn calc() -> Int { return 9223372036854775807 + 1 }"
        with self.assertRaises(RuntimeV2Error):
            run_ir_v2(compile_v2(parse_v2(source)))

    def test_instruction_budget(self):
        ir = compile_v2(parse_v2(ADD_PROGRAM), entry="twice")
        with self.assertRaises(RuntimeV2Error):
            run_ir_v2(ir, [1], max_steps=1)

    def test_call_depth_limit(self):
        source = "fn loop(x: Int) -> Int { return loop(x) }"
        ir = compile_v2(parse_v2(source))
        with self.assertRaises(RuntimeV2Error):
            run_ir_v2(ir, [1], max_call_depth=4)

    def test_v01_execution_remains_unchanged(self):
        self.assertEqual(execute_v1(parse_v1(EXAMPLE), [1, 2, 3, 4])["result"], 6)


if __name__ == "__main__":
    unittest.main()
