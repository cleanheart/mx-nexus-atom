"""Boolean return type and value preservation in the independent source oracle."""
import unittest

from mx.semantic_oracle_v09 import differential_execute_v09


class BooleanReturnDifferentialTests(unittest.TestCase):
    def test_bool_return_type_and_value_match_real_vm(self):
        source = """
fn invert(value: Bool) -> Bool {
  if (value == true) { return false } else { return true }
}
fn main() -> Bool { return invert(false) }
"""
        result = differential_execute_v09(source, entry="main")
        self.assertIs(result["reference"]["value"], True)
        self.assertIs(result["vm"]["value"], True)
        self.assertEqual(result["reference"]["return_type"], "Bool")
        self.assertTrue(result["differential"]["value_equal"])
        self.assertTrue(result["differential"]["branch_trace_equal"])


if __name__ == "__main__":
    unittest.main()
