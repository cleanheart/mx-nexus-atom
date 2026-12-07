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
_TYPES = {"Int", "Bool"}
MAX_STACK_DEPTH = 1024
INT_MIN = -(2 ** 63)
INT_MAX = (2 ** 63) - 1


def _require_type(value, context):
    if type(value) is not str or value not in _TYPES:
        raise IRValidationError(f"Invalid {context} type")


def _require_stack_depth(stack, function_name):
    if len(stack) > MAX_STACK_DEPTH:
        raise IRValidationError(
            f"Function {function_name!r} exceeds maximum stack depth {MAX_STACK_DEPTH}"
        )


def validate_ir(program: IRProgram) -> None:
    """Validate IR structure and perform typed abstract interpretation.

    The current IR is straight-line (no branch/jump opcodes), so one abstract
    stack and initialization state per function is sufficient.
    """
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
        if type(fn.parameter_types) is not tuple or type(fn.local_types) is not tuple:
            raise IRValidationError("Function type tables must be tuples")
        if type(fn.instructions) is not tuple:
            raise IRValidationError("Function instructions must be a tuple")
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

    signatures = {
        fn.name: (fn.parameter_types, fn.return_type)
        for fn in program.functions
    }

    for fn in program.functions:
        if not fn.instructions:
            raise IRValidationError(f"Function {fn.name!r} must end in RETURN")
        if type(fn.instructions[-1]) is not Instruction or fn.instructions[-1].opcode != "RETURN":
            raise IRValidationError(f"Function {fn.name!r} must end in RETURN")

        stack = []
        initialized = [True] * len(fn.parameter_types) + [False] * (
            len(fn.local_types) - len(fn.parameter_types)
        )

        for pc, instruction in enumerate(fn.instructions):
            if type(instruction) is not Instruction or type(instruction.opcode) is not str:
                raise IRValidationError(f"Malformed instruction at {fn.name!r}:{pc}")
            op, operand = instruction.opcode, instruction.operand
            if op not in _ALLOWED:
                raise IRValidationError(f"Unknown opcode {op!r}")

            if op == "CONST_INT":
                if type(operand) is not int or not INT_MIN <= operand <= INT_MAX:
                    raise IRValidationError("Invalid Int constant")
                stack.append("Int")
            elif op == "CONST_BOOL":
                if type(operand) is not bool:
                    raise IRValidationError("Invalid Bool constant")
                stack.append("Bool")
            elif op == "LOAD_LOCAL":
                if type(operand) is not int or not 0 <= operand < len(fn.local_types):
                    raise IRValidationError("Invalid local slot")
                if not initialized[operand]:
                    raise IRValidationError("Read of uninitialized local")
                stack.append(fn.local_types[operand])
            elif op == "STORE_LOCAL":
                if type(operand) is not int or not 0 <= operand < len(fn.local_types):
                    raise IRValidationError("Invalid local slot")
                if not stack:
                    raise IRValidationError("Stack underflow at STORE_LOCAL")
                actual = stack.pop()
                expected = fn.local_types[operand]
                if actual != expected:
                    raise IRValidationError(
                        f"STORE_LOCAL type mismatch: expected {expected}, got {actual}"
                    )
                initialized[operand] = True
            elif op in ("NEG", "POS"):
                if not stack:
                    raise IRValidationError(f"Stack underflow at {op}")
                if stack[-1] != "Int":
                    raise IRValidationError(f"{op} requires Int operand")
            elif op in ("ADD", "SUB", "MUL", "DIV", "MOD",
                        "EQ", "NE", "LT", "LE", "GT", "GE"):
                if len(stack) < 2:
                    raise IRValidationError(f"Stack underflow at {op}")
                right, left = stack.pop(), stack.pop()
                if left != "Int" or right != "Int":
                    raise IRValidationError(f"{op} requires Int operands")
                stack.append("Bool" if op in ("EQ", "NE", "LT", "LE", "GT", "GE") else "Int")
            elif op == "CALL":
                if (type(operand) is not tuple or len(operand) != 2
                        or type(operand[0]) is not str
                        or type(operand[1]) is not int
                        or operand[0] not in signatures):
                    raise IRValidationError("Invalid function call target or arity")
                parameter_types, return_type = signatures[operand[0]]
                count = operand[1]
                if count != len(parameter_types):
                    raise IRValidationError("Invalid function call target or arity")
                if len(stack) < count:
                    raise IRValidationError("Stack underflow at CALL")
                actual_types = stack[-count:] if count else []
                if count:
                    del stack[-count:]
                if tuple(actual_types) != parameter_types:
                    raise IRValidationError("Function call argument type mismatch")
                stack.append(return_type)
            elif op == "RETURN":
                if pc != len(fn.instructions) - 1:
                    raise IRValidationError("RETURN must be the final instruction")
                if len(stack) != 1:
                    raise IRValidationError("RETURN requires exactly one stack value")
                if stack[0] != fn.return_type:
                    raise IRValidationError("Return value has wrong type")

            _require_stack_depth(stack, fn.name)
