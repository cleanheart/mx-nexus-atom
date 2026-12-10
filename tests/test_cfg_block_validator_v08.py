"""Fifth ATOM-authored component: executable local CFG block/terminator contract."""
import unittest
from pathlib import Path

from mx.semantic_identity_v08 import compile_source_v08
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "examples/self_hosting_v08/cfg_block_validator.atom").read_text(encoding="utf-8")


class CFGBlockValidatorV08Tests(unittest.TestCase):
    def test_compiles_executes_valid_and_invalid_block_contracts(self):
        first = compile_source_v08(SOURCE, "en", entry="validate_cfg_block")
        second = compile_source_v08(SOURCE, "en", entry="validate_cfg_block")
        self.assertEqual(first.core_build.mxbc, second.core_build.mxbc)
        self.assertEqual(first.core_build.verification, "MXBC_V2_VERIFIED")

        cases = (
            ((0, 1, 1, 0, True), True),   # JUMP: exactly one successor
            ((7, 1, 1, 3, True), True),
            ((2, 2, 2, 1, True), True),   # BRANCH: exactly two successors
            ((3, 3, 0, 4, True), True),   # RETURN: no successors
            ((-1, 1, 1, 0, True), False),
            ((0, 1, 2, 0, True), False),
            ((0, 2, 1, 0, True), False),
            ((0, 3, 1, 0, True), False),
            ((0, 3, 0, -1, True), False),
            ((0, 1, 1, 0, False), False),
            ((0, 9, 0, 0, True), False),
        )
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertIs(run_mxbc_v2(first.core_build.mxbc, args=args)["value"], expected)


if __name__ == "__main__":
    unittest.main()
