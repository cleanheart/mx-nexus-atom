import hashlib
import struct
import unittest
from pathlib import Path

from mx.parser_v2 import parse_v2
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2, verify_mxbc_v2, MXBCV2Error, compile_source_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2, _kill_local_noop
from mx.compiler_v2 import compile_v2
from mx.runtime_v2 import run_ir_v2
from mx.bytecode import encode_sum_even
from mx.control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, CFGValidationError, verify_cfg
from mx.ir_v2 import Instruction


class MXBCV2RoundTripTests(unittest.TestCase):
    def compile(self, source, entry=None):
        return compile_cfg_v2(parse_v2(source), entry=entry)

    def test_canonical_encode_decode_execute_if_else(self):
        program = self.compile("""
fn main() -> Int {
  if (true) { return 41 + 1 } else { return 0 }
}
""")
        first = encode_mxbc_v2(program)
        second = encode_mxbc_v2(program)
        self.assertEqual(first, second)
        decoded, debug = decode_mxbc_v2(first)
        self.assertEqual(decoded, program)
        self.assertEqual(debug, ())
        self.assertEqual(run_mxbc_v2(first)["value"], 42)
        self.assertEqual(hashlib.sha256(first).hexdigest(), hashlib.sha256(second).hexdigest())

    def test_nested_branch_and_merge(self):
        program = self.compile("""
fn main() -> Int {
  let x: Int = 5
  if (x > 3) {
    if (x == 5) { return 10 } else { return 11 }
  } else {
    return 12
  }
}
""")
        artifact = encode_mxbc_v2(program)
        self.assertEqual(run_mxbc_v2(artifact)["value"], 10)
        self.assertEqual(decode_mxbc_v2(artifact)[0], program)

    def test_calls_and_nonfirst_entry(self):
        program = self.compile("""
fn helper(x: Int) -> Int { return x * 2 }
fn main() -> Int { return helper(21) }
""", entry="main")
        artifact = encode_mxbc_v2(program)
        decoded, _ = decode_mxbc_v2(artifact)
        self.assertEqual(decoded.entry, "main")
        self.assertEqual(run_mxbc_v2(artifact)["value"], 42)

    def test_bool_result(self):
        program = self.compile("fn main() -> Bool { return true == false }")
        self.assertIs(run_mxbc_v2(encode_mxbc_v2(program))["value"], False)

    def test_integrity_rejects_mutation(self):
        artifact = bytearray(encode_mxbc_v2(self.compile("fn main() -> Int { return 7 }")))
        artifact[8] ^= 1
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(bytes(artifact))

    def test_truncation_and_trailing_bytes_rejected(self):
        artifact = encode_mxbc_v2(self.compile("fn main() -> Int { return 7 }"))
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(artifact[:-1])
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(artifact + b"\x00")

    def test_wrong_major_and_minor_rejected_without_fallback(self):
        artifact = encode_mxbc_v2(self.compile("fn main() -> Int { return 7 }"))
        for offset, value in ((4, 1), (5, 1)):
            altered = bytearray(artifact)
            altered[offset] = value
            with self.assertRaises(MXBCV2Error):
                decode_mxbc_v2(bytes(altered))

    def test_nonzero_header_reserved_rejected(self):
        artifact = bytearray(encode_mxbc_v2(self.compile("fn main() -> Int { return 7 }")))
        artifact[14] = 1
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(bytes(artifact))

    def test_debug_records_round_trip(self):
        program = self.compile("fn main() -> Int { return 7 }")
        artifact = encode_mxbc_v2(program, debug_records=((0, 0, 12, 12, 1, 4),))
        decoded, debug = decode_mxbc_v2(artifact)
        self.assertEqual(decoded, program)
        self.assertEqual(debug, ((0, 0, 12, 12, 1, 4),))

    def test_kill_local_preserves_concrete_local_value(self):
        concrete_locals = [73]
        before = tuple(concrete_locals)
        self.assertIsNone(_kill_local_noop(concrete_locals, 0))
        self.assertEqual(concrete_locals, list(before))
        self.assertEqual(concrete_locals[0], 73)

    def test_kill_local_preserves_runtime_operand_stack(self):
        program = CFGProgram(2, (
            CFGFunction("main", (), "Int", ("Int",), 0, (
                BasicBlock(0, (
                    Instruction("CONST_INT", 5),
                    Instruction("STORE_LOCAL", 0),
                    Instruction("CONST_INT", 42),
                    Instruction("KILL_LOCAL", 0),
                ), Instruction("RETURN")),
            )),
        ), "main")
        artifact = encode_mxbc_v2(program)
        result = run_mxbc_v2(artifact)
        self.assertEqual(result["value"], 42)
        self.assertIn(("main", 0, 3, "KILL_LOCAL"), result["trace"])

    def test_signed_int_constants_are_sorted_numerically(self):
        program = CFGProgram(2, (
            CFGFunction("main", (), "Int", (), 0, (
                BasicBlock(0, (
                    Instruction("CONST_INT", 1),
                    Instruction("CONST_INT", -2),
                    Instruction("ADD"),
                ), Instruction("RETURN")),
            )),
        ), "main")
        artifact = encode_mxbc_v2(program)
        pos = 24
        constants = None
        while pos < len(artifact):
            sid, _flags, length = struct.unpack_from("<HHI", artifact, pos)
            start = pos + 8
            if sid == 1:
                constants = artifact[start:start + length]
                break
            pos = start + length
        count, = struct.unpack_from("<I", constants)
        self.assertEqual(count, 2)
        values = [
            struct.unpack_from("<q", constants, 4 + index * 16 + 8)[0]
            for index in range(count)
        ]
        self.assertEqual(values, [-2, 1])
        self.assertEqual(decode_mxbc_v2(artifact)[0], program)

    def test_wire_record_widths_match_frozen_mxbc_v2_contract(self):
        program = self.compile("fn main() -> Int { return 7 }")
        artifact = encode_mxbc_v2(program, debug_records=((0, 0, 0, 0, 1, 1),))
        sections = {}
        pos = 24
        while pos < len(artifact):
            sid, flags, length = struct.unpack_from("<HHI", artifact, pos)
            self.assertEqual(flags, 0)
            start = pos + 8
            sections[sid] = artifact[start:start + length]
            pos = start + length

        constants = sections[1]
        count, = struct.unpack_from("<I", constants)
        self.assertEqual(count, 1)
        self.assertEqual(len(constants), 4 + count * 16)
        self.assertEqual(constants[5:12], bytes(7))

        functions = sections[3]
        fcount, entry_id = struct.unpack_from("<II", functions)
        self.assertEqual((fcount, entry_id), (1, 0))
        offset = 8
        function_id, name_length = struct.unpack_from("<IH", functions, offset)
        offset += 6
        self.assertEqual(function_id, 0)
        offset += name_length
        parameter_count, = struct.unpack_from("<H", functions, offset)
        offset += 2 + parameter_count
        result_type = functions[offset]
        offset += 1
        local_count, = struct.unpack_from("<H", functions, offset)
        offset += 2 + local_count
        entry_block, block_count = struct.unpack_from("<II", functions, offset)
        offset += 8
        self.assertEqual((result_type, entry_block, block_count), (1, 0, 1))
        self.assertEqual(len(functions) - offset, block_count * 12)

        self.assertEqual(sections[2], b"\x02\x00\x01\x00\x02\x00")

        debug = sections[5]
        debug_count, = struct.unpack_from("<I", debug)
        self.assertEqual(debug_count, 1)
        self.assertEqual(len(debug), 4 + debug_count * 24)
        self.assertEqual(struct.unpack_from("<HH", sections[6]), (1, 32))
        self.assertEqual(len(sections[6]), 36)

    def test_semantic_invalid_program_cannot_be_encoded(self):
        program = self.compile("fn main() -> Int { return 7 }")
        # A forged artifact with a valid digest but malformed bytecode is rejected
        # by decoder semantic verification, not merely by the digest check.
        artifact = bytearray(encode_mxbc_v2(program))
        # Locate CODE section, then change RETURN opcode to unknown 0xFE.
        pos = 24
        while pos < len(artifact):
            sid, flags, length = struct.unpack_from("<HHI", artifact, pos)
            payload = pos + 8
            if sid == 4:
                artifact[payload + 4] = 0xFE
                break
            pos = payload + length
        integrity_pos = len(artifact) - 44
        artifact[integrity_pos + 8:integrity_pos + 44] = hashlib.sha256(artifact[:integrity_pos]).digest()
        with self.assertRaises(MXBCV2Error):
            verify_mxbc_v2(bytes(artifact))

    def test_v1_artifact_is_rejected_by_v2_decoder(self):
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(encode_sum_even())

    def test_ir_vm_and_mxbc_vm_agree_on_shared_linear_subset(self):
        source = """
fn double(x: Int) -> Int { return x * 2 }
fn main() -> Int { return double(21) + 1 }
"""
        ast = parse_v2(source)
        ir = compile_v2(ast, entry="main")
        cfg = compile_cfg_v2(ast, entry="main")
        ir_result = run_ir_v2(ir)
        bytecode_result = run_mxbc_v2(encode_mxbc_v2(cfg))
        self.assertEqual(ir_result["value"], bytecode_result["value"])
        self.assertEqual(ir_result["value"], 43)

    def test_ir_vm_and_mxbc_vm_agree_on_division_trap(self):
        source = "fn main() -> Int { return 10 / 0 }"
        ast = parse_v2(source)
        ir = compile_v2(ast)
        cfg = compile_cfg_v2(ast)
        with self.assertRaisesRegex(ValueError, "Division by zero"):
            run_ir_v2(ir)
        with self.assertRaisesRegex(ValueError, "Division by zero"):
            run_mxbc_v2(encode_mxbc_v2(cfg))

    def test_verified_stack_limit_is_enforced(self):
        block = BasicBlock(0, tuple(Instruction("CONST_INT", 1) for _ in range(1025)),
                           Instruction("RETURN"))
        program = CFGProgram(2, (CFGFunction("main", (), "Int", (), 0, (block,)),), "main")
        with self.assertRaisesRegex(CFGValidationError, "stack limit"):
            verify_cfg(program)

    def test_debug_record_must_belong_to_named_function(self):
        program = self.compile("""
fn first() -> Int { return 1 }
fn main() -> Int { return 2 }
""", entry="main")
        with self.assertRaisesRegex(MXBCV2Error, "does not belong"):
            encode_mxbc_v2(program, debug_records=((0, 2, 0, 0, 1, 1),))

    def test_section_flags_and_order_are_rejected(self):
        artifact = encode_mxbc_v2(self.compile("fn main() -> Int { return 1 }"))
        # First section begins immediately after the 24-byte header.
        bad_flags = bytearray(artifact)
        bad_flags[26] = 1
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(bytes(bad_flags))
        bad_order = bytearray(artifact)
        bad_order[24:26] = struct.pack("<H", 2)
        with self.assertRaises(MXBCV2Error):
            decode_mxbc_v2(bytes(bad_order))

    def test_end_to_end_source_compile_verify_and_execute(self):
        source = """
fn main() -> Int {
  if (true) { return 20 + 22 } else { return 0 }
}
"""
        artifact = compile_source_mxbc_v2(source)
        self.assertTrue(verify_mxbc_v2(artifact))
        self.assertEqual(run_mxbc_v2(artifact)["value"], 42)

    def test_debug_records_cannot_duplicate_instruction_key(self):
        program = self.compile("fn main() -> Int { return 1 }")
        with self.assertRaisesRegex(MXBCV2Error, "strictly sorted and unique"):
            encode_mxbc_v2(program, debug_records=((0, 0, 0, 0, 1, 1), (0, 0, 1, 1, 1, 2)))

    def test_false_branch_and_merge_path_execute(self):
        program = self.compile("""
fn main(x: Int) -> Int {
  if (x > 0) {
    let y: Int = 7
    return y
  } else {
    let z: Int = 8
  }
  return 9
}
""")
        artifact = encode_mxbc_v2(program)
        self.assertEqual(run_mxbc_v2(artifact, (1,))["value"], 7)
        self.assertEqual(run_mxbc_v2(artifact, (0,))["value"], 9)

    def test_all_scalar_opcode_semantics(self):
        cases = (
            ("1 + 2", "Int", 3), ("5 - 8", "Int", -3),
            ("-3 * 4", "Int", -12), ("-7 / 3", "Int", -2),
            ("-7 % 3", "Int", -1), ("-5", "Int", -5),
            ("+5", "Int", 5), ("1 == 1", "Bool", True),
            ("1 != 2", "Bool", True), ("1 < 2", "Bool", True),
            ("2 <= 2", "Bool", True), ("3 > 2", "Bool", True),
            ("3 >= 3", "Bool", True), ("true != false", "Bool", True),
        )
        for expression, result_type, expected in cases:
            source = f"fn main() -> {result_type} {{ return {expression} }}"
            artifact = compile_source_mxbc_v2(source)
            with self.subTest(expression=expression):
                self.assertEqual(run_mxbc_v2(artifact)["value"], expected)

    def test_vm_call_depth_and_instruction_budget_limits(self):
        recursive = compile_source_mxbc_v2("""
fn recurse(x: Int) -> Int { return recurse(x) }
fn main() -> Int { return recurse(0) }
""", entry="main")
        with self.assertRaisesRegex(ValueError, "Maximum call depth"):
            run_mxbc_v2(recursive, max_call_depth=3)
        simple = compile_source_mxbc_v2("fn main() -> Int { return 1 }")
        with self.assertRaisesRegex(ValueError, "Instruction budget"):
            run_mxbc_v2(simple, max_steps=1)

    def test_vm_checked_i64_overflow(self):
        artifact = compile_source_mxbc_v2(
            "fn main() -> Int { return 9223372036854775807 + 1 }")
        with self.assertRaisesRegex(ValueError, "overflow"):
            run_mxbc_v2(artifact)

    def test_encoder_rejects_non_unicode_scalar_function_name(self):
        bad_name = "bad\ud800"
        program = CFGProgram(2, (
            CFGFunction(bad_name, (), "Int", (), 0, (
                BasicBlock(0, (Instruction("CONST_INT", 1),), Instruction("RETURN")),
            )),
        ), bad_name)
        with self.assertRaisesRegex(MXBCV2Error, "valid UTF-8"):
            encode_mxbc_v2(program)

    def test_encoder_requires_canonical_zero_entry_block(self):
        blocks = (
            BasicBlock(0, (), Instruction("JUMP", 2)),
            BasicBlock(1, (Instruction("CONST_INT", 7),), Instruction("JUMP", 0)),
            BasicBlock(2, (), Instruction("RETURN")),
        )
        program = CFGProgram(2, (
            CFGFunction("main", (), "Int", (), 1, blocks),
        ), "main")
        self.assertTrue(verify_cfg(program))
        with self.assertRaisesRegex(MXBCV2Error, "entry block ID must be zero"):
            encode_mxbc_v2(program)


    def test_branch_join_source_compiles_to_verified_mxbc_and_executes(self):
        source = (Path(__file__).resolve().parents[1] /
                  "examples" / "branch_join_lifetime.atom").read_text(encoding="utf-8")
        artifact = compile_source_mxbc_v2(source)
        verified = verify_mxbc_v2(artifact)
        self.assertEqual(verified.entry, "main")
        self.assertEqual(run_mxbc_v2(artifact, (True,))["value"], 42)
        self.assertEqual(run_mxbc_v2(artifact, (False,))["value"], 42)

    def test_invalid_source_reports_semantic_diagnostic(self):
        from mx.typecheck_v2 import TypeCheckError
        source = (Path(__file__).resolve().parents[1] /
                  "examples" / "invalid_branch_condition.atom").read_text(encoding="utf-8")
        with self.assertRaisesRegex(TypeCheckError, "if condition must be Bool"):
            compile_source_mxbc_v2(source)



if __name__ == "__main__":
    unittest.main()
