import unittest

from mx.bytecode import BytecodeError, decode, encode_sum_even
from mx.compiler import compile_source
from mx.native import EXAMPLE, execute as execute_v1, parse as parse_v1
from mx.runtime import run_bytecode
from mx.parser_v2 import ParseError, parse_v2
from mx.compiler_v2 import compile_v2
from mx.runtime_v2 import run_ir_v2
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.control_flow_v2 import verify_cfg


class CompatibilityBoundaryTests(unittest.TestCase):
    """Executable guarantees at the current ATOM/MXBC compatibility boundary."""

    def test_v01_source_execution_is_preserved(self):
        legacy = parse_v1(EXAMPLE)
        self.assertEqual(execute_v1(legacy, [1, 2, 3, 4])["result"], 6)

    def test_v02_bool_equality_does_not_coerce_int(self):
        source = "fn compare() -> Bool { return true == true }"
        program = compile_v2(parse_v2(source))
        self.assertIs(run_ir_v2(program)["value"], True)

    def test_v02_mixed_bool_int_equality_is_rejected(self):
        source = "fn compare() -> Bool { return 1 == true }"
        with self.assertRaises(ValueError):
            compile_v2(parse_v2(source))

    def test_v02_if_else_is_verified_as_cfg_not_claimed_as_mxbc_v2(self):
        source = """fn choose(x: Int) -> Int {
  if (x > 0) { return 7 } else { return 9 }
}"""
        cfg = compile_cfg_v2(parse_v2(source))
        self.assertTrue(verify_cfg(cfg))
        self.assertEqual(len(cfg.functions[0].blocks), 3)

    def test_v02_missing_else_is_rejected(self):
        source = "fn choose(x: Int) -> Int { if (x > 0) { return 7 } }"
        with self.assertRaises(ParseError):
            parse_v2(source)

    def test_mxbc_v1_canonical_artifact_remains_stable(self):
        first = encode_sum_even()
        second = encode_sum_even()
        self.assertEqual(first, second)
        decoded = decode(first)
        self.assertEqual(decoded.major, 1)
        self.assertEqual(decoded.minor, 0)
        self.assertEqual(decoded.instructions, (1, 255))
        self.assertEqual(run_bytecode(first, [1, 2, 3, 4])["value"], 6)

    def test_mxbc_v1_decoder_rejects_major_v2_without_fallback(self):
        v1 = encode_sum_even()
        candidate_v2_header = v1[:4] + bytes((2, 0)) + v1[6:]
        with self.assertRaises(BytecodeError):
            decode(candidate_v2_header)

    def test_mxbc_v1_decoder_rejects_unknown_minor_version(self):
        v1 = encode_sum_even()
        candidate = v1[:4] + bytes((1, 1)) + v1[6:]
        with self.assertRaises(BytecodeError):
            decode(candidate)

    def test_mxbc_v1_decoder_rejects_truncation_and_trailing_data(self):
        v1 = encode_sum_even()
        for candidate in (v1[:-1], v1 + b"\\x00"):
            with self.subTest(length=len(candidate)):
                with self.assertRaises(BytecodeError):
                    decode(candidate)


if __name__ == "__main__":
    unittest.main()
