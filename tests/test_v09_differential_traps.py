"""Differential runtime trap tests for the independent ATOM v0.9 oracle."""
import unittest

from mx.semantic_oracle_v09 import differential_trap_v09


class DifferentialTrapV09Tests(unittest.TestCase):
    def test_call_depth_trap_matches(self):
        source = """
fn down(n: Int) -> Int {
  if (n == 0) { return 0 } else { return down(n - 1) }
}
fn main() -> Int { return down(30) }
"""
        result = differential_trap_v09(source, entry="main", max_call_depth=4)
        self.assertEqual(result["reference"]["category"], "CALL_DEPTH")
        self.assertEqual(result["vm"]["category"], "CALL_DEPTH")
        self.assertTrue(result["differential"]["trap_category_equal"])

    def test_instruction_budget_trap_matches(self):
        source = """
fn main() -> Int {
  let i: Int = 0
  while (i < 100) { i = i + 1 }
  return i
}
"""
        result = differential_trap_v09(source, entry="main", max_steps=10)
        self.assertEqual(result["reference"]["category"], "INSTRUCTION_BUDGET")
        self.assertEqual(result["vm"]["category"], "INSTRUCTION_BUDGET")
        self.assertTrue(result["differential"]["trap_category_equal"])


if __name__ == "__main__":
    unittest.main()
