"""Canonical, target-independent stack IR for the ATOM v0.2 executable subset."""
from dataclasses import dataclass

from .typed_state_v2 import (
    INT_MIN, INT_MAX, MAX_OPERAND_STACK_DEPTH, TYPES,
    TypedStateError, require_type, transfer_instruction,
)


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
    "CONST_INT", "CONST_BOOL", "LOAD_LOCAL", "STORE_LOCAL", "KILL_LOCAL",
    "NEG", "POS", "ADD", "SUB", "MUL", "DIV", "MOD",
    "EQ", "NE", "LT", "LE", "GT", "GE", "CALL", "RETURN",
}
_NO_OPERAND = {
    "NEG", "POS", "ADD", "SUB", "MUL", "DIV", "MOD",
    "EQ", "NE", "LT", "LE", "GT", "GE", "RETURN",
}
_TYPES = TYPES
MAX_STACK_DEPTH = MAX_OPERAND_STACK_DEPTH


def _require_type(value, context):
    try:
        require_type(value, context)
    except TypedStateError as exc:
        raise IRValidationError(str(exc)) from exc


def validate_ir(program: IRProgram) -> None:
    """Structural validation plus the shared typed abstract interpreter."""
    if type(program) is not IRProgram or type(program.version) is not int or program.version != 2:
        raise IRValidationError("Expected ATOM IR version 2")
    if type(program.functions) is not tuple or not program.functions:
        raise IRValidationError("IR functions must be a non-empty tuple")
    if type(program.entry) is not str or not program.entry:
        raise IRValidationError("Invalid entry function")

    names = []
    for fn in program.functions:
        if type(fn) is not IRFunction:
            raise IRValidationError("Malformed IR function record")
        if type(fn.name) is not str or not fn.name:
            raise IRValidationError("Invalid function name")
        if (type(fn.parameter_types) is not tuple or type(fn.local_types) is not tuple
                or type(fn.instructions) is not tuple):
            raise IRValidationError("Function tables and instructions must be tuples")
        for item in fn.parameter_types:
            _require_type(item, "parameter")
        _require_type(fn.return_type, "return")
        for item in fn.local_types:
            _require_type(item, "local")
        if len(fn.local_types) < len(fn.parameter_types):
            raise IRValidationError("Parameter slots missing from local table")
        if fn.local_types[:len(fn.parameter_types)] != fn.parameter_types:
            raise IRValidationError("Parameter/local slot type mismatch")
        names.append(fn.name)

    if len(names) != len(set(names)) or program.entry not in names:
        raise IRValidationError("Duplicate functions or missing entry function")

    signatures = {fn.name: (fn.parameter_types, fn.return_type) for fn in program.functions}
    for fn in program.functions:
        if not fn.instructions:
            raise IRValidationError(f"Function {fn.name!r} must end in RETURN")
        if (type(fn.instructions[-1]) is not Instruction
                or fn.instructions[-1].opcode != "RETURN"):
            raise IRValidationError(f"Function {fn.name!r} must end in RETURN")

        stack = []
        initialized = set(range(len(fn.parameter_types)))
        for pc, instruction in enumerate(fn.instructions):
            if (type(instruction) is not Instruction
                    or type(instruction.opcode) is not str):
                raise IRValidationError(f"Malformed instruction at {fn.name!r}:{pc}")
            op, operand = instruction.opcode, instruction.operand
            if op not in _ALLOWED:
                raise IRValidationError(f"Unknown opcode {op!r}")
            if op in _NO_OPERAND and operand is not None:
                raise IRValidationError(f"Unexpected operand for {op} at {fn.name!r}:{pc}")

            if op == "RETURN":
                if pc != len(fn.instructions) - 1:
                    raise IRValidationError("RETURN must be the final instruction")
                if len(stack) != 1:
                    raise IRValidationError("RETURN requires exactly one stack value")
                if stack[0] != fn.return_type:
                    raise IRValidationError("Return value has wrong type")
                continue

            try:
                transfer_instruction(
                    op, operand, stack, initialized, fn.local_types, signatures,
                    f"{fn.name}:{pc}",
                )
            except TypedStateError as exc:
                raise IRValidationError(str(exc)) from exc
