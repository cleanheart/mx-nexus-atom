"""V0.8-prep prototype test: compile and execute an ATOM-authored binding validator.

The validator is compiled through the v0.8 compiler entry point, so the
component is exercised on the shipped v0.8 path.
"""
import unittest
from pathlib import Path
from mx.semantic_identity_v08 import compile_source_v08
from mx.runtime_mxbc_v2 import run_mxbc_v2
ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "examples/self_hosting_v08/binding_contract_validator.atom").read_text(encoding="utf-8")
class BindingContractValidatorV08Tests(unittest.TestCase):
    def test_binding_contract_validator_compiles_and_executes_positive_negative_cases(self):
        build = compile_source_v08(SOURCE, "en", entry="validate_binding_contract")
        cases = (
            ((1, 1, 1, 0, 0), True), ((1, 2, 2, 0, 0), True),
            ((2, 1, 0, 0, 0), True), ((2, 2, 0, 0, 0), True),
            ((1, 1, 1, 1, 0), False), ((1, 1, 1, 0, 1), False),
            ((1, 1, 2, 0, 0), False), ((1, 9, 9, 0, 0), False),
            ((9, 1, 1, 0, 0), False), ((2, 1, 1, 0, 0), False),
            ((2, 2, 2, 0, 0), False),
        )
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertIs(run_mxbc_v2(build.core_build.mxbc, args=args)["value"], expected)
        self.assertEqual(build.core_build.verification, "MXBC_V2_VERIFIED")
if __name__ == "__main__":
    unittest.main()
