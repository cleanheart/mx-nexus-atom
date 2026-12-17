"""CI entrypoint smoke test for the independent v0.9 semantic oracle."""
import unittest

from mx.semantic_oracle_v09 import differential_execute_v09


class OracleCISmokeTests(unittest.TestCase):
    def test_reference_model_and_real_mxbc_vm_agree(self):
        source = "fn main() -> Int { return 40 + 2 }\n"
        result = differential_execute_v09(source, entry="main")
        self.assertEqual(result["reference"]["value"], 42)
        self.assertEqual(result["vm"]["value"], 42)
        self.assertTrue(result["differential"]["value_equal"])
        self.assertTrue(result["differential"]["branch_trace_equal"])
        self.assertTrue(result["differential"]["identity_equal"])
        self.assertEqual(len(result["source_sha256"]), 64)
        self.assertEqual(len(result["compiler_revision"]), 40)


if __name__ == "__main__":
    unittest.main()
