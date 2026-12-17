import unittest

from mx.reference_interpreter_v09 import (
    ReferenceSemanticError, ReferenceTrap, interpret_source_v09,
)


class ReferenceInterpreterV09Tests(unittest.TestCase):
    def test_integer_arithmetic_and_checked_division(self):
        source = "fn main() -> Int { return -17 / 5 + 17 % 5 }\n"
        _interpreter, result = interpret_source_v09(source)
        self.assertEqual(result["value"], -1)
        self.assertEqual(result["return_type"], "Int")

    def test_boolean_equality_and_branch(self):
        source = """
fn choose(flag: Bool) -> Int {
  if (flag == true) { return 7 } else { return 9 }
}
fn main() -> Int { return choose(false) }
"""
        _interpreter, result = interpret_source_v09(source)
        self.assertEqual(result["value"], 9)
        self.assertEqual(result["branch_trace"][-1][2], False)

    def test_while_loop_and_assignment(self):
        source = """
fn sum(n: Int) -> Int {
  let i: Int = 0
  let total: Int = 0
  while (i < n) {
    total = total + i
    i = i + 1
  }
  return total
}
fn main() -> Int { return sum(6) }
"""
        _interpreter, result = interpret_source_v09(source)
        self.assertEqual(result["value"], 15)
        self.assertEqual(result["call_trace"][0][1], result["function_identities"]["main"])

    def test_counted_for_loop(self):
        source = """
fn sum(n: Int) -> Int {
  let total: Int = 0
  for (let i: Int = 0; i < n; i = i + 1) {
    total = total + i
  }
  return total
}
fn main() -> Int { return sum(5) }
"""
        _interpreter, result = interpret_source_v09(source)
        self.assertEqual(result["value"], 10)

    def test_mutual_recursion(self):
        source = """
fn even(n: Int) -> Bool {
  if (n == 0) { return true } else { return odd(n - 1) }
}
fn odd(n: Int) -> Bool {
  if (n == 0) { return false } else { return even(n - 1) }
}
fn main() -> Bool { return even(8) }
"""
        _interpreter, result = interpret_source_v09(source)
        self.assertIs(result["value"], True)
        self.assertGreaterEqual(len(result["call_trace"]), 9)

    def test_resource_budget_is_enforced(self):
        source = "fn main() -> Int { return 1 + 2 + 3 + 4 }\n"
        interpreter = __import__("mx.reference_interpreter_v09", fromlist=["ReferenceInterpreterV09"]).ReferenceInterpreterV09.from_source(source, max_steps=2)
        with self.assertRaises(ReferenceTrap):
            interpreter.run()

    def test_unsupported_string_is_rejected_explicitly(self):
        source = 'fn main() -> Int { let text: String = "x" return 1 }\n'
        with self.assertRaises(ReferenceSemanticError):
            interpret_source_v09(source)


if __name__ == "__main__":
    unittest.main()
