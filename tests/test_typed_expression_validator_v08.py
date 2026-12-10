"""Fourth ATOM-authored compiler component: typed expression contract validator."""
import unittest
from pathlib import Path
from mx.semantic_core_v06 import compile_source_v06
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "examples/self_hosting_v08/typed_expression_validator.atom").read_text(encoding="utf-8")


class TypedExpressionValidatorV08Tests(unittest.TestCase):
    def test_compiles_executes_positive_negative_and_is_deterministic(self):
        first = compile_source_v06(SOURCE, "en", entry="validate_typed_expression")
        second = compile_source_v06(SOURCE, "en", entry="validate_typed_expression")
        self.assertEqual(first.mxbc, second.mxbc)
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
            result = run_mxbc_v2(first.mxbc, args=args)["value"]
            outputs.append(result)
            self.assertIs(result, expected)
        self.assertEqual(outputs, [case[1] for case in cases])
        self.assertEqual(first.verification, "MXBC_V2_VERIFIED")


if __name__ == "__main__":
    unittest.main()
