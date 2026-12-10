"""Fourth ATOM-authored compiler component: typed expression contract validator.

The validator is compiled through the v0.8 compiler entry point, so the
component is exercised on the shipped v0.8 path and not on a helper-level
compile call only.
"""
import unittest
from pathlib import Path
from mx.semantic_identity_v08 import compile_source_v08
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "examples/self_hosting_v08/typed_expression_validator.atom").read_text(encoding="utf-8")


class TypedExpressionValidatorV08Tests(unittest.TestCase):
    def test_compiles_executes_positive_negative_and_is_deterministic(self):
        first = compile_source_v08(SOURCE, "en", entry="validate_typed_expression")
        second = compile_source_v08(SOURCE, "en", entry="validate_typed_expression")
        self.assertEqual(first.core_build.mxbc, second.core_build.mxbc)
        cases = (
            ((1, 1, 1, 1), True),
            ((2, 1, 1, 2), True),
            ((2, 2, 2, 2), True),
            ((3, 1, 1, 2), True),
            ((1, 1, 2, 1), False),
            ((2, 1, 2, 2), False),
            ((3, 2, 2, 2), False),
            ((9, 1, 1, 1), False),
            ((1, 1, 1, 2), False),
        )
        outputs = []
        for args, expected in cases:
            result = run_mxbc_v2(first.core_build.mxbc, args=args)["value"]
            outputs.append(result)
            self.assertIs(result, expected)
        self.assertEqual(outputs, [case[1] for case in cases])
        self.assertEqual(first.core_build.verification, "MXBC_V2_VERIFIED")
        self.assertEqual(first.identity.semantic_digest,
                         compile_source_v08(SOURCE, "en", entry="validate_typed_expression")
                         .identity.semantic_digest)


if __name__ == "__main__":
    unittest.main()
