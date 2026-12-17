"""Experimental v0.9 differential runtime-trap regressions.

These tests run the reference interpreter and verified MXBC v2 VM under the
same resource limits and require matching fail-closed trap categories.
"""
import unittest

from mx.semantic_oracle_v09 import differential_trap_v09


class DifferentialTrapV09Tests(unittest.TestCase):
    def assert_matching_trap(self, result, expected_category):
        self.assertEqual(result["reference"]["category"], expected_category)
        self.assertEqual(result["vm"]["category"], expected_category)
        self.assertTrue(result["differential"]["trap_category_equal"])
        self.assertEqual(result["differential"]["status"], "PASS")

    def test_call_depth_trap_matches(self):
        source = """
fn down(n: Int) -> Int {
  if (n == 0) { return 0 } else { return down(n - 1) }
}
fn main() -> Int { return down(30) }
"""
        result = differential_trap_v09(
            source, entry="main", max_call_depth=4
        )
        self.assert_matching_trap(result, "CALL_DEPTH")

    def test_instruction_budget_trap_matches(self):
        source = """
fn main() -> Int {
  let i: Int = 0
  while (i < 100) { i = i + 1 }
  return i
}
"""
        result = differential_trap_v09(
            source, entry="main", max_steps=10
        )
        self.assert_matching_trap(result, "INSTRUCTION_BUDGET")


if __name__ == "__main__":
    unittest.main()
