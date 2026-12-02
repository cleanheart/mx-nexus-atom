"""Canonical, target-independent stack IR for the first ATOM v0.2 executable subset.

This is additive. It does not alter the frozen MXBC v1 SUM_EVEN vertical slice.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Instruction:
    opcode: str
    operand: object = None


@dataclass(frozen=True)
class IRFunction:
    name: str
    parameter_types: tuple[str, ...]
    return_type: str
    local_types: tuple[str, ...]
    instructions: tuple[Instruction, ...]


@dataclass(frozen=True)
class IRProgram:
    version: int
    functions: tuple[IRFunction, ...]
    entry: str


class IRValidationError(ValueError):
    pass


_ALLOWED = {
    "CONST_INT", "CONST_BOOL", "LOAD_LOCAL", "STORE_LOCAL",
    "NEG", "POS", "ADD", "SUB", "MUL", "DIV", "MOD",
    "EQ", "NE", "LT", "LE", "GT", "GE", "CALL", "RETURN",
}


def validate_ir(program: IRProgram) -> None:
    if type(program) is not IRProgram or program.version != 2:
        raise IRValidationError("Expected ATOM IR version 2")
    names = [fn.name for fn in program.functions]
    if len(names) != len(set(names)) or program.entry not in names:
        raise IRValidationError("Duplicate functions or missing entry function")
    signatures = {fn.name: (len(fn.parameter_types), fn.return_type) for fn in program.functions}
    for fn in program.functions:
        if not fn.instructions or fn.instructions[-1].opcode != "RETURN":
            raise IRValidationError(f"Function {fn.name!r} must end in RETURN")
        if len(fn.local_types) < len(fn.parameter_types):
            raise IRValidationError("Parameter slots missing from local table")
        for instruction in fn.instructions:
            if instruction.opcode not in _ALLOWED:
                raise IRValidationError(f"Unknown opcode {instruction.opcode!r}")
            if instruction.opcode in ("LOAD_LOCAL", "STORE_LOCAL"):
                if type(instruction.operand) is not int or not 0 <= instruction.operand < len(fn.local_types):
                    raise IRValidationError("Invalid local slot")
            if instruction.opcode == "CALL":
                if (type(instruction.operand) is not tuple or len(instruction.operand) != 2
                        or instruction.operand[0] not in signatures
                        or instruction.operand[1] != signatures[instruction.operand[0]][0]):
                    raise IRValidationError("Invalid function call target or arity")
