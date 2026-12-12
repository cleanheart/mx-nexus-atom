import unittest

from mx.opcodes_v2 import (
    OPCODES, BY_OPCODE, BY_MNEMONIC, HEADER_SIZE, INSTRUCTION_SIZE,
    SECTION_HEADER_SIZE, MAX_ARTIFACT_BYTES, MAX_FUNCTIONS,
    MAX_CONSTANTS, MAX_BLOCKS_PER_FUNCTION, MAX_INSTRUCTIONS,
    MAX_LOCALS_PER_FUNCTION, MAX_PARAMETERS_PER_FUNCTION,
    MAX_OPERAND_STACK_DEPTH, MAX_CALL_DEPTH, MAX_EXECUTED_INSTRUCTIONS,
    MAX_DEBUG_RECORDS,
)


class MXBCV2ContractTests(unittest.TestCase):
    def test_opcode_ids_and_mnemonics_are_unique(self):
        self.assertEqual(len(OPCODES), 22)
        self.assertEqual(len(BY_OPCODE), len(OPCODES))
        self.assertEqual(len(BY_MNEMONIC), len(OPCODES))

    def test_opcode_layout_fits_fixed_instruction_record(self):
        self.assertEqual(HEADER_SIZE, 24)
        self.assertEqual(INSTRUCTION_SIZE, 16)
        self.assertEqual(SECTION_HEADER_SIZE, 8)
        for item in OPCODES:
            self.assertGreaterEqual(item.opcode, 0)
            self.assertLessEqual(item.opcode, 255)
            self.assertLessEqual(len(item.operands), 3)

    def test_only_control_flow_ops_are_terminators(self):
        terminators = {item.mnemonic for item in OPCODES if item.terminator}
        self.assertEqual(terminators, {"BRANCH", "JUMP", "RETURN"})

    def test_resource_limits_are_positive_and_bounded(self):
        limits = (
            MAX_ARTIFACT_BYTES, MAX_FUNCTIONS, MAX_CONSTANTS,
            MAX_BLOCKS_PER_FUNCTION, MAX_INSTRUCTIONS,
            MAX_LOCALS_PER_FUNCTION, MAX_PARAMETERS_PER_FUNCTION,
            MAX_OPERAND_STACK_DEPTH, MAX_CALL_DEPTH,
            MAX_EXECUTED_INSTRUCTIONS, MAX_DEBUG_RECORDS,
        )
        self.assertTrue(all(type(value) is int and value > 0 for value in limits))
        self.assertEqual(MAX_ARTIFACT_BYTES, 16_777_216)
        self.assertEqual(MAX_CALL_DEPTH, 64)


if __name__ == "__main__":
    unittest.main()
