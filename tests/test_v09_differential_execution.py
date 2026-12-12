import unittest

from mx.semantic_oracle_v09 import differential_execute_v09


ARITHMETIC = "fn main() -> Int { return 6 * 7 - 11 }\n"
BOOLEAN = """
fn choose(flag: Bool) -> Int {
  if (flag != false) { return 13 } else { return 17 }
}
fn main() -> Int { return choose(true) }
"""
LOOP = """
fn sum(n: Int) -> Int {
  let i: Int = 0
  let total: Int = 0
  while (i < n) {
    total = total + i
    i = i + 1
  }
  return total
}
fn main() -> Int { return sum(7) }
"""
MUTUAL = """
fn alpha(n: Int) -> Int {
  if (n == 0) { return 10 } else { return beta(n - 1) }
}
fn beta(n: Int) -> Int {
  if (n == 0) { return 20 } else { return alpha(n - 1) }
}
fn main() -> Int { return alpha(3) }
"""


class DifferentialExecutionV09Tests(unittest.TestCase):
    def _check(self, source, expected):
        result = differential_execute_v09(source, entry="main")
        self.assertEqual(result["reference"]["value"], expected)
        self.assertEqual(result["vm"]["value"], expected)
        self.assertTrue(result["differential"]["value_equal"])
        self.assertTrue(result["differential"]["call_graph_equal"])
        self.assertEqual(result["differential"]["status"], "PASS")
        self.assertEqual(len(result["source_sha256"]), 64)
        self.assertTrue(result["identity_verification"]["verified"])

    def test_integer_arithmetic_real_mxbc_vm(self):
        self._check(ARITHMETIC, 31)

    def test_boolean_branch_real_mxbc_vm(self):
        self._check(BOOLEAN, 13)

    def test_while_loop_real_mxbc_vm(self):
        self._check(LOOP, 21)

    def test_mutual_recursion_real_mxbc_vm(self):
        self._check(MUTUAL, 20)


if __name__ == "__main__":
    unittest.main()
