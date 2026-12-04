"""Frozen MXBC v2.0 numeric opcode registry.

Wire IDs and operand layouts are normative; do not renumber within major version 2.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class OpcodeSpec:
    opcode: int
    mnemonic: str
    operands: tuple[str, ...]
    terminator: bool = False


OPCODES = (
    OpcodeSpec(0x01, "CONST_INT", ("constant_index",)),
    OpcodeSpec(0x02, "CONST_BOOL", ("constant_index",)),
    OpcodeSpec(0x03, "LOAD_LOCAL", ("local_slot",)),
    OpcodeSpec(0x04, "STORE_LOCAL", ("local_slot",)),
    OpcodeSpec(0x05, "KILL_LOCAL", ("local_slot",)),
    OpcodeSpec(0x10, "NEG", ()),
    OpcodeSpec(0x11, "POS", ()),
    OpcodeSpec(0x20, "ADD", ()),
    OpcodeSpec(0x21, "SUB", ()),
    OpcodeSpec(0x22, "MUL", ()),
    OpcodeSpec(0x23, "DIV", ()),
    OpcodeSpec(0x24, "MOD", ()),
    OpcodeSpec(0x28, "EQ", ()),
    OpcodeSpec(0x29, "NE", ()),
    OpcodeSpec(0x2A, "LT", ()),
    OpcodeSpec(0x2B, "LE", ()),
    OpcodeSpec(0x2C, "GT", ()),
    OpcodeSpec(0x2D, "GE", ()),
    OpcodeSpec(0x30, "CALL", ("function_id", "argument_count")),
    OpcodeSpec(0x40, "BRANCH", ("true_block_id", "false_block_id"), True),
    OpcodeSpec(0x41, "JUMP", ("target_block_id",), True),
    OpcodeSpec(0x42, "RETURN", (), True),
)

BY_OPCODE = {item.opcode: item for item in OPCODES}
BY_MNEMONIC = {item.mnemonic: item for item in OPCODES}

if len(BY_OPCODE) != len(OPCODES) or len(BY_MNEMONIC) != len(OPCODES):
    raise RuntimeError("Duplicate MXBC v2 opcode ID or mnemonic")
if any(not 0 <= item.opcode <= 0xFF or len(item.operands) > 3 for item in OPCODES):
    raise RuntimeError("Invalid MXBC v2 opcode registry entry")

HEADER_SIZE = 24
INSTRUCTION_SIZE = 16
SECTION_HEADER_SIZE = 8
MAX_ARTIFACT_BYTES = 16_777_216
MAX_FUNCTIONS = 4_096
MAX_CONSTANTS = 65_535
MAX_BLOCKS_PER_FUNCTION = 65_535
MAX_INSTRUCTIONS = 1_000_000
MAX_LOCALS_PER_FUNCTION = 65_535
MAX_PARAMETERS_PER_FUNCTION = 255
MAX_OPERAND_STACK_DEPTH = 1_024
MAX_CALL_DEPTH = 64
MAX_EXECUTED_INSTRUCTIONS = 1_000_000
MAX_DEBUG_RECORDS = 1_000_000
