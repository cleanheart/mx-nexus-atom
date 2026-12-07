import hashlib
import struct
import unittest

from mx.bytecode_v2 import compile_source_mxbc_v2, decode_mxbc_v2, MXBCV2Error
from mx.control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, verify_cfg, CFGValidationError
from mx.ir_v2 import Instruction


def _section(data, section_id):
    pos = 24
    while pos < len(data):
        sid, flags, length = struct.unpack_from("<HHI", data, pos)
        payload = pos + 8
        if sid == section_id:
            return pos, payload, length
        pos = payload + length
    raise AssertionError(f"section {section_id} missing")


def _resign(data):
    integrity_pos, _, _ = _section(data, 6)
    data[integrity_pos + 12:integrity_pos + 44] = hashlib.sha256(
        data[:integrity_pos]
    ).digest()
    return bytes(data)


def _mutate_instruction(artifact, index, *, opcode=None, a=None, b=None, c=None):
    data = bytearray(artifact)
    _, payload, length = _section(data, 4)
    count, = struct.unpack_from("<I", data, payload)
    if not 0 <= index < count:
        raise AssertionError("instruction index outside CODE")
    pos = payload + 4 + index * 16
    if opcode is not None:
        data[pos] = opcode
    for offset, value in ((4, a), (8, b), (12, c)):
        if value is not None:
            struct.pack_into("<I", data, pos + offset, value)
    return _resign(data)


def _flat_index(program, opcode, function_name="main"):
    index = 0
    for fn in program.functions:
        for block in sorted(fn.blocks, key=lambda item: item.block_id):
            for ins in (*block.instructions, block.terminator):
                if fn.name == function_name and ins.opcode == opcode:
                    return index
                index += 1
    raise AssertionError(f"{opcode} not found")


class MXBCV2AdversarialDecoderTests(unittest.TestCase):
    def assert_decoder_rejects(self, artifact, message=None):
        with self.assertRaises(MXBCV2Error) as caught:
            decode_mxbc_v2(artifact)
        if message:
            self.assertIn(message, str(caught.exception))

    def test_forged_local_index_and_uninitialized_local_rejected(self):
        source = "fn main() -> Int { let x: Int = 4\n return x }"
        program, _ = decode_mxbc_v2(compile_source_mxbc_v2(source))
        load_index = _flat_index(program, "LOAD_LOCAL")
        self.assert_decoder_rejects(
            _mutate_instruction(compile_source_mxbc_v2(source), load_index, a=0xFFFFFFFF),
            "Invalid local slot"
        )
        store_index = _flat_index(program, "STORE_LOCAL")
        self.assert_decoder_rejects(
            _mutate_instruction(compile_source_mxbc_v2(source), store_index, opcode=0x05),
            "uninitialized"
        )

    def test_invalid_call_reference_and_wrong_arity_rejected(self):
        source = "fn helper(x: Int) -> Int { return x } fn main() -> Int { return helper(3) }"
        artifact = compile_source_mxbc_v2(source, entry="main")
        program, _ = decode_mxbc_v2(artifact)
        call_index = _flat_index(program, "CALL")
        self.assert_decoder_rejects(
            _mutate_instruction(artifact, call_index, a=0xFFFFFFFF),
            "CALL function ID out of range"
        )
        self.assert_decoder_rejects(
            _mutate_instruction(artifact, call_index, b=0),
            "arity"
        )

    def test_invalid_branch_target_and_stack_underflow_rejected(self):
        source = "fn main() -> Int { if (true) { return 1 } else { return 2 } }"
        artifact = compile_source_mxbc_v2(source)
        program, _ = decode_mxbc_v2(artifact)
        branch_index = _flat_index(program, "BRANCH")
        self.assert_decoder_rejects(
            _mutate_instruction(artifact, branch_index, a=0xFFFFFFFF),
            "Missing target"
        )
        simple = compile_source_mxbc_v2("fn main() -> Int { return 5 }")
        self.assert_decoder_rejects(
            _mutate_instruction(simple, 0, opcode=0x20),
            "Stack underflow"
        )

    def test_invalid_opcode_unexpected_operand_and_malformed_terminator_rejected(self):
        artifact = compile_source_mxbc_v2("fn main() -> Int { return 5 }")
        program, _ = decode_mxbc_v2(artifact)
        return_index = _flat_index(program, "RETURN")
        self.assert_decoder_rejects(
            _mutate_instruction(artifact, 0, opcode=0xFE), "Unknown opcode"
        )
        self.assert_decoder_rejects(
            _mutate_instruction(artifact, return_index, a=1), "unused instruction operand"
        )
        self.assert_decoder_rejects(
            _mutate_instruction(artifact, return_index, opcode=0x01),
            "missing terminator"
        )

    def test_malformed_and_duplicate_function_tables_rejected(self):
        source = "fn one() -> Int { return 1 } fn two() -> Int { return 2 }"
        artifact = compile_source_mxbc_v2(source, entry="one")
        data = bytearray(artifact)
        _, payload, _ = _section(data, 3)
        struct.pack_into("<I", data, payload, 0)
        self.assert_decoder_rejects(_resign(data), "function count")

        data = bytearray(artifact)
        _, payload, _ = _section(data, 3)
        fmt = "<I H B B H H I I I I"
        size = struct.calcsize(fmt)
        fcount, entry = struct.unpack_from("<II", data, payload)
        self.assertEqual(fcount, 2)
        first = payload + 8
        f1 = struct.unpack_from(fmt, data, first)
        name1 = first + size
        next_record = name1 + f1[1] + f1[2] + f1[4] + f1[7] * 12
        f2 = struct.unpack_from(fmt, data, next_record)
        name2 = next_record + size
        self.assertEqual(f1[1], f2[1])
        data[name2:name2 + f2[1]] = data[name1:name1 + f1[1]]
        self.assert_decoder_rejects(_resign(data), "Duplicate function name")

    def test_invalid_entry_function_and_section_count_rejected(self):
        artifact = compile_source_mxbc_v2("fn main() -> Int { return 1 }")
        data = bytearray(artifact)
        _, payload, _ = _section(data, 3)
        struct.pack_into("<I", data, payload + 4, 99)
        self.assert_decoder_rejects(_resign(data), "entry function ID")
        data = bytearray(artifact)
        struct.pack_into("<H", data, 12, 4)
        self.assert_decoder_rejects(_resign(data), "section count")


class MXBCV2AdversarialCFGTests(unittest.TestCase):
    def test_duplicate_block_and_join_initialization_mismatch_rejected(self):
        duplicate = CFGProgram(2, (
            CFGFunction("main", (), "Int", (), 0, (
                BasicBlock(0, (Instruction("CONST_INT", 1),), Instruction("RETURN")),
                BasicBlock(0, (Instruction("CONST_INT", 2),), Instruction("RETURN")),
            )),
        ), "main")
        with self.assertRaisesRegex(CFGValidationError, "Duplicate block"):
            verify_cfg(duplicate)

        mismatch = CFGProgram(2, (
            CFGFunction("main", (), "Int", ("Int",), 0, (
                BasicBlock(0, (Instruction("CONST_BOOL", True),),
                           Instruction("BRANCH", (1, 2))),
                BasicBlock(1, (Instruction("CONST_INT", 1), Instruction("STORE_LOCAL", 0)),
                           Instruction("JUMP", 3)),
                BasicBlock(2, (), Instruction("JUMP", 3)),
                BasicBlock(3, (Instruction("CONST_INT", 7),), Instruction("RETURN")),
            )),
        ), "main")
        with self.assertRaisesRegex(CFGValidationError, "Incompatible"):
            verify_cfg(mismatch)


if __name__ == "__main__":
    unittest.main()
