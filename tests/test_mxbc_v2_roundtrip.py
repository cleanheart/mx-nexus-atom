import hashlib
import struct
import unittest
from unittest.mock import patch

from mx.parser_v2 import parse_v2
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2, verify_mxbc_v2, MXBCV2Error, compile_source_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2, MXBCV2RuntimeError
from mx.opcodes_v2 import MAX_OPERAND_STACK_DEPTH, MAX_CALL_DEPTH, MAX_EXECUTED_INSTRUCTIONS
from mx.compiler_v2 import compile_v2
from mx.runtime_v2 import run_ir_v2, run_cfg_v2, RuntimeV2Error
from mx.bytecode import encode_sum_even
from mx.control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, CFGValidationError, verify_cfg
from mx.ir_v2 import Instruction, IRFunction, IRProgram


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
        artifact = encode_mxbc_v2(program, debug_records=((0, 0, 12, 1, 4),))
        decoded, debug = decode_mxbc_v2(artifact)
        self.assertEqual(decoded, program)
        self.assertEqual(debug, ((0, 0, 12, 1, 4),))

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

    def test_mxbc_runtime_enforces_exact_stack_limit(self):
        depth = MAX_OPERAND_STACK_DEPTH
        locals_ = ("Int",) * (depth - 1)
        instructions = (
            tuple(Instruction("CONST_INT", 1) for _ in range(depth))
            + tuple(Instruction("STORE_LOCAL", i) for i in range(depth - 1))
        )
        block = BasicBlock(0, instructions, Instruction("RETURN"))
        program = CFGProgram(2, (
            CFGFunction("main", (), "Int", locals_, 0, (block,)),
        ), "main")
        self.assertTrue(verify_cfg(program))
        with patch("mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(program, ())):
            self.assertEqual(run_mxbc_v2(b"test")["value"], 1)

    def test_mxbc_runtime_defensively_rejects_stack_depth_1025(self):
        depth = MAX_OPERAND_STACK_DEPTH + 1
        block = BasicBlock(0,
            tuple(Instruction("CONST_INT", 1) for _ in range(depth)),
            Instruction("RETURN"))
        program = CFGProgram(2, (
            CFGFunction("main", (), "Int", (), 0, (block,)),
        ), "main")
        with self.assertRaises(CFGValidationError):
            verify_cfg(program)
        with patch("mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(program, ())):
            with self.assertRaisesRegex(MXBCV2RuntimeError, "Maximum operand stack depth"):
                run_mxbc_v2(b"forged")

    def test_debug_record_must_belong_to_named_function(self):
        program = self.compile("""
fn first() -> Int { return 1 }
fn main() -> Int { return 2 }
""", entry="main")
        with self.assertRaisesRegex(MXBCV2Error, "does not belong"):
            encode_mxbc_v2(program, debug_records=((0, 2, 0, 1, 1),))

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
        program = compile_cfg_v2(parse_v2("fn main() -> Int { return 1 }"))
        with self.assertRaisesRegex(MXBCV2Error, "strictly sorted and unique"):
            encode_mxbc_v2(program, debug_records=((0, 0, 0, 1, 1), (0, 0, 1, 1, 2)))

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
            ast = parse_v2(source)
            ir = compile_v2(ast)
            cfg = compile_cfg_v2(ast)
            artifact = encode_mxbc_v2(cfg)
            with self.subTest(expression=expression):
                self.assertEqual(run_ir_v2(ir)["value"], expected)
                self.assertEqual(run_cfg_v2(cfg)["value"], expected)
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


if __name__ == "__main__":
    unittest.main()


class MXBCV2RuntimeLocalDefenseTests(unittest.TestCase):
    def forged(self, instructions, *, local_types=("Int",), params=(), entry_args=()):
        block = BasicBlock(0, tuple(instructions), Instruction("RETURN"))
        program = CFGProgram(2, (
            CFGFunction("main", tuple(params), "Int", tuple(local_types), 0, (block,)),
        ), "main")
        return patch("mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(program, ())), entry_args

    def run_forged(self, instructions, *, local_types=("Int",), params=(), entry_args=()):
        mocked, args = self.forged(
            instructions, local_types=local_types, params=params, entry_args=entry_args
        )
        with mocked:
            return run_mxbc_v2(b"forged-runtime-input", args)

    def test_load_store_kill_reject_negative_out_of_range_bool_and_malformed_indices(self):
        invalid = (-1, 1, True, "0")
        for opcode in ("LOAD_LOCAL", "STORE_LOCAL", "KILL_LOCAL"):
            for index in invalid:
                instructions = []
                if opcode == "STORE_LOCAL":
                    instructions.append(Instruction("CONST_INT", 5))
                with self.subTest(opcode=opcode, index=index):
                    with self.assertRaisesRegex(MXBCV2RuntimeError, "Invalid local slot"):
                        self.run_forged(
                            instructions + [Instruction(opcode, index)],
                            local_types=("Int",), params=("Int",), entry_args=(3,)
                        )

    def test_load_local_rejects_uninitialized_and_actual_declared_type_mismatch(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "uninitialized"):
            self.run_forged((Instruction("LOAD_LOCAL", 0),), local_types=("Int",))
        # Decoder/static verifier is deliberately bypassed: parameter metadata
        # initializes slot 0 with Bool while its forged local declaration says Int.
        with self.assertRaisesRegex(MXBCV2RuntimeError, "declared type"):
            self.run_forged(
                (Instruction("LOAD_LOCAL", 0),),
                local_types=("Int",), params=("Bool",), entry_args=(True,)
            )

    def test_store_local_rejects_int_bool_cross_type_and_stack_underflow(self):
        cases = (
            ((Instruction("CONST_BOOL", True), Instruction("STORE_LOCAL", 0)), ("Int",)),
            ((Instruction("CONST_INT", 1), Instruction("STORE_LOCAL", 0)), ("Bool",)),
            ((Instruction("STORE_LOCAL", 0),), ("Int",)),
        )
        for instructions, local_types in cases:
            with self.subTest(local_types=local_types, instructions=instructions):
                expected = "Stack underflow" if not instructions[0].opcode.startswith("CONST") else "wrong local type"
                with self.assertRaisesRegex(MXBCV2RuntimeError, expected):
                    self.run_forged(instructions, local_types=local_types)

    def test_kill_local_requires_initialized_slot_and_kill_then_load_rejects(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Kill of uninitialized"):
            self.run_forged((Instruction("KILL_LOCAL", 0),), local_types=("Int",))
        with self.assertRaisesRegex(MXBCV2RuntimeError, "uninitialized"):
            self.run_forged((
                Instruction("CONST_INT", 4), Instruction("STORE_LOCAL", 0),
                Instruction("KILL_LOCAL", 0), Instruction("LOAD_LOCAL", 0),
            ), local_types=("Int",))

    def test_kill_local_accepts_initialized_slot(self):
        result = self.run_forged((
            Instruction("CONST_INT", 4), Instruction("STORE_LOCAL", 0),
            Instruction("KILL_LOCAL", 0), Instruction("CONST_INT", 9),
        ), local_types=("Int",))
        self.assertEqual(result["value"], 9)

    def test_malformed_forged_call_and_local_metadata_do_not_leak_host_exceptions(self):
        program = CFGProgram(2, (
            CFGFunction("main", (), "Int", ("Int",), 0, (
                BasicBlock(0, (Instruction("CALL", ("missing", 0)),),
                           Instruction("RETURN")),
            )),
        ), "main")
        with patch("mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(program, ())):
            with self.assertRaises(MXBCV2RuntimeError):
                run_mxbc_v2(b"forged")


class MXBCV2RuntimeContractTests(unittest.TestCase):
    def test_runtime_budgets_match_canonical_opcode_limits(self):
        artifact = compile_source_mxbc_v2("fn main() -> Int { return 1 }")
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Invalid instruction budget"):
            run_mxbc_v2(artifact, max_steps=MAX_EXECUTED_INSTRUCTIONS + 1)
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Invalid call-depth limit"):
            run_mxbc_v2(artifact, max_call_depth=MAX_CALL_DEPTH + 1)

    def test_malformed_internal_function_table_is_contained(self):
        program = CFGProgram(2, (None,), "main")
        with patch("mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(program, ())):
            with self.assertRaisesRegex(MXBCV2RuntimeError, "Malformed MXBC function table"):
                run_mxbc_v2(b"forged")


    def test_cfg_runtime_uses_the_same_canonical_resource_caps(self):
        program = compile_cfg_v2(parse_v2("fn main() -> Int { return 1 }"))
        with self.assertRaisesRegex(RuntimeV2Error, "Invalid instruction budget"):
            run_cfg_v2(program, max_steps=MAX_EXECUTED_INSTRUCTIONS + 1)
        with self.assertRaisesRegex(RuntimeV2Error, "Invalid call-depth limit"):
            run_cfg_v2(program, max_call_depth=MAX_CALL_DEPTH + 1)

    def test_bool_local_load_store_and_mxbc_execution(self):
        artifact = compile_source_mxbc_v2(
            "fn main() -> Bool { let flag: Bool = true return flag }"
        )
        self.assertIs(run_mxbc_v2(artifact)["value"], True)


    def test_cfg_and_mxbc_runtime_contract_match_for_calls_returns_and_underflow(self):
        callee = CFGFunction("callee", ("Int",), "Int", ("Int",), 0, (
            BasicBlock(0, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ))
        cases = (
            ("wrong-count", CFGFunction("main", (), "Int", (), 0, (
                BasicBlock(0, (Instruction("CALL", ("callee", 0)),), Instruction("RETURN")),
            )), "Wrong argument count for 'callee'"),
            ("wrong-type", CFGFunction("main", (), "Int", (), 0, (
                BasicBlock(0, (Instruction("CONST_BOOL", True),
                               Instruction("CALL", ("callee", 1))), Instruction("RETURN")),
            )), "Argument 0 of 'callee' has wrong type"),
            ("wrong-return", CFGFunction("main", (), "Int", (), 0, (
                BasicBlock(0, (Instruction("CONST_BOOL", True),), Instruction("RETURN")),
            )), "Return value has wrong type"),
            ("underflow", CFGFunction("main", (), "Int", (), 0, (
                BasicBlock(0, (Instruction("ADD"),), Instruction("RETURN")),
            )), "Stack underflow"),
        )
        for label, main_fn, expected in cases:
            functions = (main_fn, callee) if label in ("wrong-count", "wrong-type") else (main_fn,)
            program = CFGProgram(2, functions, "main")
            with self.subTest(case=label):
                with patch("mx.control_flow_v2.verify_cfg"), patch(
                    "mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(program, ())
                ):
                    with self.assertRaises(RuntimeV2Error) as cfg_error:
                        run_cfg_v2(program)
                    with self.assertRaises(MXBCV2RuntimeError) as mxbc_error:
                        run_mxbc_v2(b"forged")
                self.assertEqual(str(cfg_error.exception), expected)
                self.assertEqual(str(mxbc_error.exception), expected)


    def test_kill_local_semantics_match_linear_cfg_and_mxbc_runtimes(self):
        instructions = (
            Instruction("CONST_INT", 4), Instruction("STORE_LOCAL", 0),
            Instruction("KILL_LOCAL", 0), Instruction("CONST_INT", 9),
        )
        ir = IRProgram(2, (
            IRFunction("main", (), "Int", ("Int",), instructions + (Instruction("RETURN"),)),
        ), "main")
        cfg = CFGProgram(2, (
            CFGFunction("main", (), "Int", ("Int",), 0, (
                BasicBlock(0, instructions, Instruction("RETURN")),
            )),
        ), "main")
        self.assertEqual(run_ir_v2(ir)["value"], 9)
        self.assertEqual(run_cfg_v2(cfg)["value"], 9)
        self.assertEqual(run_mxbc_v2(encode_mxbc_v2(cfg))["value"], 9)
