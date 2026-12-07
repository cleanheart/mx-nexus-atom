"""Bounded reference VM for the initial ATOM v0.2 stack-IR subset.

MXBC v1 remains untouched. Integers use checked signed 64-bit arithmetic.
"""
from .ir_v2 import validate_ir
from .opcodes_v2 import MAX_OPERAND_STACK_DEPTH, MAX_CALL_DEPTH, MAX_EXECUTED_INSTRUCTIONS
from .runtime_safety_v2 import checked_local_type, validate_local_value


class RuntimeV2Error(ValueError):
    pass


INT_MIN = -(2 ** 63)
INT_MAX = (2 ** 63) - 1
DEFAULT_MAX_STEPS = MAX_EXECUTED_INSTRUCTIONS
DEFAULT_MAX_CALL_DEPTH = MAX_CALL_DEPTH


def _checked_int(value):
    if type(value) is not int or not INT_MIN <= value <= INT_MAX:
        raise RuntimeV2Error("Integer overflow or invalid Int value")
    return value


def _matches_type(value, expected):
    if expected == "Int":
        return type(value) is int and INT_MIN <= value <= INT_MAX
    if expected == "Bool":
        return type(value) is bool
    return False


def _trunc_div(a, b):
    if b == 0:
        raise RuntimeV2Error("Division by zero")
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def run_ir_v2(program, args=(), *, max_steps=DEFAULT_MAX_STEPS,
              max_call_depth=DEFAULT_MAX_CALL_DEPTH):
    validate_ir(program)
    if type(args) not in (tuple, list):
        raise RuntimeV2Error("Entry arguments must be a list or tuple")
    if type(max_steps) is not int or not 1 <= max_steps <= MAX_EXECUTED_INSTRUCTIONS:
        raise RuntimeV2Error("Invalid instruction budget")
    if type(max_call_depth) is not int or not 1 <= max_call_depth <= MAX_CALL_DEPTH:
        raise RuntimeV2Error("Invalid call-depth limit")

    functions = {fn.name: fn for fn in program.functions}
    steps = 0
    trace = []

    def invoke(name, call_args, depth):
        nonlocal steps
        if depth > max_call_depth:
            raise RuntimeV2Error("Maximum call depth exceeded")
        fn = functions[name]
        if len(call_args) != len(fn.parameter_types):
            raise RuntimeV2Error(f"Wrong argument count for {name!r}")
        locals_ = [None] * len(fn.local_types)
        for index, (value, expected) in enumerate(zip(call_args, fn.parameter_types)):
            if not _matches_type(value, expected):
                raise RuntimeV2Error(f"Argument {index} of {name!r} has wrong type")
            locals_[index] = value

        stack = []
        for pc, ins in enumerate(fn.instructions):
            steps += 1
            if steps > max_steps:
                raise RuntimeV2Error("Instruction budget exceeded")
            op, operand = ins.opcode, ins.operand
            trace.append({"function": name, "pc": pc, "opcode": op})
            if op == "CONST_INT":
                stack.append(_checked_int(operand))
            elif op == "CONST_BOOL":
                if type(operand) is not bool:
                    raise RuntimeV2Error("Malformed Boolean constant")
                stack.append(operand)
            elif op == "LOAD_LOCAL":
                expected = checked_local_type(operand, fn.local_types, RuntimeV2Error)
                value = validate_local_value(
                    locals_[operand], expected, RuntimeV2Error, operation="load"
                )
                stack.append(value)
            elif op == "STORE_LOCAL":
                expected = checked_local_type(operand, fn.local_types, RuntimeV2Error)
                if not stack:
                    raise RuntimeV2Error("Stack underflow")
                value = validate_local_value(
                    stack[-1], expected, RuntimeV2Error, operation="store"
                )
                stack.pop()
                locals_[operand] = value
            elif op == "KILL_LOCAL":
                checked_local_type(operand, fn.local_types, RuntimeV2Error)
                validate_local_value(
                    locals_[operand], fn.local_types[operand], RuntimeV2Error, operation="kill"
                )
                locals_[operand] = None
            elif op in ("NEG", "POS"):
                if not stack:
                    raise RuntimeV2Error("Stack underflow")
                value = stack.pop()
                if type(value) is not int:
                    raise RuntimeV2Error("Unary arithmetic requires Int")
                stack.append(_checked_int(-value if op == "NEG" else value))
            elif op == "CALL":
                target, count = operand
                if len(stack) < count:
                    raise RuntimeV2Error("Stack underflow at CALL")
                call_values = stack[-count:] if count else []
                if count:
                    del stack[-count:]
                target_fn = functions[target]
                for index, (value, expected) in enumerate(
                    zip(call_values, target_fn.parameter_types)
                ):
                    if not _matches_type(value, expected):
                        raise RuntimeV2Error(
                            f"Argument {index} of {target!r} has wrong type"
                        )
                stack.append(invoke(target, call_values, depth + 1))
            elif op == "RETURN":
                if len(stack) != 1:
                    raise RuntimeV2Error("RETURN requires exactly one stack value")
                value = stack.pop()
                if not _matches_type(value, fn.return_type):
                    raise RuntimeV2Error("Return value has wrong type")
                return value
            else:
                if len(stack) < 2:
                    raise RuntimeV2Error("Stack underflow")
                right, left = stack.pop(), stack.pop()
                if op in ("EQ", "NE"):
                    if type(left) is not type(right) or type(left) not in (int, bool):
                        raise RuntimeV2Error(
                            "Equality requires two operands of the same type (Int or Bool)"
                        )
                    value = (left == right) if op == "EQ" else (left != right)
                else:
                    if type(left) is not int or type(right) is not int:
                        raise RuntimeV2Error("Binary operation requires Int operands")
                    if op == "ADD": value = left + right
                    elif op == "SUB": value = left - right
                    elif op == "MUL": value = left * right
                    elif op == "DIV": value = _trunc_div(left, right)
                    elif op == "MOD":
                        quotient = _trunc_div(left, right)
                        value = left - quotient * right
                    elif op == "LT": value = left < right
                    elif op == "LE": value = left <= right
                    elif op == "GT": value = left > right
                    elif op == "GE": value = left >= right
                    else:
                        raise RuntimeV2Error(f"Unsupported opcode {op!r}")
                stack.append(_checked_int(value) if type(value) is int else value)
            if len(stack) > MAX_OPERAND_STACK_DEPTH:
                raise RuntimeV2Error(f"Maximum operand stack depth {MAX_OPERAND_STACK_DEPTH} exceeded")
        raise RuntimeV2Error(f"Function {name!r} did not return")

    try:
        result = invoke(program.entry, tuple(args), 1)
    except RuntimeV2Error:
        raise
    except (IndexError, KeyError, TypeError, AttributeError, ValueError) as exc:
        raise RuntimeV2Error("Malformed verified IR program") from exc
    return {"value": result, "instructions_executed": steps, "trace": tuple(trace)}


def run_cfg_v2(program, args=(), *, max_steps=DEFAULT_MAX_STEPS,
               max_call_depth=DEFAULT_MAX_CALL_DEPTH):
    """Execute verified acyclic CFG IR with the same defensive limits as linear IR."""
    from .control_flow_v2 import verify_cfg

    verify_cfg(program)
    if type(args) not in (tuple, list):
        raise RuntimeV2Error("Entry arguments must be a list or tuple")
    if type(max_steps) is not int or not 1 <= max_steps <= MAX_EXECUTED_INSTRUCTIONS:
        raise RuntimeV2Error("Invalid instruction budget")
    if type(max_call_depth) is not int or not 1 <= max_call_depth <= MAX_CALL_DEPTH:
        raise RuntimeV2Error("Invalid call-depth limit")

    functions = {fn.name: fn for fn in program.functions}
    steps = 0
    trace = []

    def invoke(name, call_args, depth):
        nonlocal steps
        if depth > max_call_depth:
            raise RuntimeV2Error("Maximum call depth exceeded")
        fn = functions[name]
        if len(call_args) != len(fn.parameter_types):
            raise RuntimeV2Error(f"Wrong argument count for {name!r}")
        locals_ = [None] * len(fn.local_types)
        for index, (value, expected) in enumerate(zip(call_args, fn.parameter_types)):
            if not _matches_type(value, expected):
                raise RuntimeV2Error(f"Argument {index} of {name!r} has wrong type")
            locals_[index] = value

        blocks = {block.block_id: block for block in fn.blocks}
        block_id = fn.entry_block
        stack = []
        while True:
            block = blocks[block_id]
            for pc, ins in enumerate(block.instructions):
                steps += 1
                if steps > max_steps:
                    raise RuntimeV2Error("Instruction budget exceeded")
                op, operand = ins.opcode, ins.operand
                trace.append({"function": name, "block": block_id,
                              "pc": pc, "opcode": op})
                if op == "CONST_INT":
                    stack.append(_checked_int(operand))
                elif op == "CONST_BOOL":
                    if type(operand) is not bool:
                        raise RuntimeV2Error("Malformed Boolean constant")
                    stack.append(operand)
                elif op == "LOAD_LOCAL":
                    expected = checked_local_type(operand, fn.local_types, RuntimeV2Error)
                    value = validate_local_value(
                        locals_[operand], expected, RuntimeV2Error, operation="load"
                    )
                    stack.append(value)
                elif op == "STORE_LOCAL":
                    expected = checked_local_type(operand, fn.local_types, RuntimeV2Error)
                    if not stack:
                        raise RuntimeV2Error("Stack underflow")
                    value = validate_local_value(
                        stack[-1], expected, RuntimeV2Error, operation="store"
                    )
                    stack.pop()
                    locals_[operand] = value
                elif op == "KILL_LOCAL":
                    checked_local_type(operand, fn.local_types, RuntimeV2Error)
                    validate_local_value(
                        locals_[operand], fn.local_types[operand], RuntimeV2Error, operation="kill"
                    )
                    locals_[operand] = None
                elif op in ("NEG", "POS"):
                    if not stack:
                        raise RuntimeV2Error("Stack underflow")
                    value = stack.pop()
                    if type(value) is not int:
                        raise RuntimeV2Error("Unary arithmetic requires Int")
                    stack.append(_checked_int(-value if op == "NEG" else value))
                elif op == "CALL":
                    target, count = operand
                    if len(stack) < count:
                        raise RuntimeV2Error("Stack underflow at CALL")
                    call_values = stack[-count:] if count else []
                    if count:
                        del stack[-count:]
                    target_fn = functions[target]
                    for index, (value, expected) in enumerate(
                        zip(call_values, target_fn.parameter_types)
                    ):
                        if not _matches_type(value, expected):
                            raise RuntimeV2Error(
                                f"Argument {index} of {target!r} has wrong type"
                            )
                    stack.append(invoke(target, call_values, depth + 1))
                else:
                    if len(stack) < 2:
                        raise RuntimeV2Error("Stack underflow")
                    right, left = stack.pop(), stack.pop()
                    if op in ("EQ", "NE"):
                        if type(left) is not type(right) or type(left) not in (int, bool):
                            raise RuntimeV2Error(
                                "Equality requires two operands of the same type (Int or Bool)"
                            )
                        value = (left == right) if op == "EQ" else (left != right)
                    else:
                        if type(left) is not int or type(right) is not int:
                            raise RuntimeV2Error("Binary operation requires Int operands")
                        if op == "ADD": value = left + right
                        elif op == "SUB": value = left - right
                        elif op == "MUL": value = left * right
                        elif op == "DIV": value = _trunc_div(left, right)
                        elif op == "MOD":
                            quotient = _trunc_div(left, right)
                            value = left - quotient * right
                        elif op == "LT": value = left < right
                        elif op == "LE": value = left <= right
                        elif op == "GT": value = left > right
                        elif op == "GE": value = left >= right
                        else:
                            raise RuntimeV2Error(f"Unsupported opcode {op!r}")
                    stack.append(_checked_int(value) if type(value) is int else value)
                if len(stack) > MAX_OPERAND_STACK_DEPTH:
                    raise RuntimeV2Error(
                        f"Maximum operand stack depth {MAX_OPERAND_STACK_DEPTH} exceeded"
                    )

            term = block.terminator
            steps += 1
            if steps > max_steps:
                raise RuntimeV2Error("Instruction budget exceeded")
            trace.append({"function": name, "block": block_id,
                          "pc": len(block.instructions), "opcode": term.opcode})
            if term.opcode == "JUMP":
                block_id = term.operand
                continue
            if term.opcode == "BRANCH":
                if not stack:
                    raise RuntimeV2Error("Stack underflow at BRANCH")
                condition = stack.pop()
                if type(condition) is not bool:
                    raise RuntimeV2Error("BRANCH requires Bool condition")
                block_id = term.operand[0] if condition else term.operand[1]
                continue
            if term.opcode == "RETURN":
                if len(stack) != 1:
                    raise RuntimeV2Error("RETURN requires exactly one stack value")
                value = stack.pop()
                if not _matches_type(value, fn.return_type):
                    raise RuntimeV2Error("Return value has wrong type")
                return value
            raise RuntimeV2Error(f"Unsupported terminator {term.opcode!r}")

    try:
        result = invoke(program.entry, tuple(args), 1)
    except RuntimeV2Error:
        raise
    except (IndexError, KeyError, TypeError, AttributeError, ValueError) as exc:
        raise RuntimeV2Error("Malformed verified CFG program") from exc
    return {"value": result, "instructions_executed": steps, "trace": tuple(trace)}
