"""Execution engine for semantically verified MXBC v2.0 CFG artifacts."""
from .bytecode_v2 import decode_mxbc_v2, MXBCV2Error
from .runtime_v2 import INT_MIN, INT_MAX
from .opcodes_v2 import MAX_CALL_DEPTH, MAX_EXECUTED_INSTRUCTIONS, MAX_OPERAND_STACK_DEPTH
from .runtime_safety_v2 import checked_local_type, validate_local_value


class MXBCV2RuntimeError(ValueError):
    pass


def _int(value):
    if type(value) is not int or not INT_MIN <= value <= INT_MAX:
        raise MXBCV2RuntimeError("Integer overflow or invalid Int")
    return value


def _matches_type(value, expected):
    if expected == "Int":
        return type(value) is int and INT_MIN <= value <= INT_MAX
    if expected == "Bool":
        return type(value) is bool
    return False


def _div(a, b):
    if b == 0:
        raise MXBCV2RuntimeError("Division by zero")
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def run_mxbc_v2(data, args=(), *, max_steps=MAX_EXECUTED_INSTRUCTIONS, max_call_depth=MAX_CALL_DEPTH):
    """Decode, verify, then execute. Raw or unverified bytecode is never executed."""
    try:
        program, _debug = decode_mxbc_v2(data)
    except MXBCV2Error:
        raise
    if type(args) not in (tuple, list):
        raise MXBCV2RuntimeError("Entry arguments must be list or tuple")
    if type(max_steps) is not int or not 1 <= max_steps <= MAX_EXECUTED_INSTRUCTIONS:
        raise MXBCV2RuntimeError("Invalid instruction budget")
    if type(max_call_depth) is not int or not 1 <= max_call_depth <= MAX_CALL_DEPTH:
        raise MXBCV2RuntimeError("Invalid call-depth limit")
    try:
        functions = {fn.name: fn for fn in program.functions}
    except (IndexError, KeyError, TypeError, AttributeError, ValueError) as exc:
        raise MXBCV2RuntimeError("Malformed MXBC function table") from exc
    steps, trace = 0, []

    def invoke(name, call_args, depth):
        nonlocal steps
        if depth > max_call_depth:
            raise MXBCV2RuntimeError("Maximum call depth exceeded")
        fn = functions[name]
        if len(call_args) != len(fn.parameter_types):
            raise MXBCV2RuntimeError(f"Wrong argument count for {name!r}")
        locals_ = [None] * len(fn.local_types)
        stack = []
        for i, (value, typ) in enumerate(zip(call_args, fn.parameter_types)):
            if not _matches_type(value, typ):
                raise MXBCV2RuntimeError(f"Argument {i} of {name!r} has wrong type")
            locals_[i] = value
        blocks = {b.block_id: b for b in fn.blocks}
        block_id = fn.entry_block
        while True:
            block = blocks[block_id]
            for pc, ins in enumerate(block.instructions):
                steps += 1
                if steps > max_steps:
                    raise MXBCV2RuntimeError("Instruction budget exceeded")
                op, arg = ins.opcode, ins.operand
                trace.append((name, block_id, pc, op))
                if op == "CONST_INT":
                    stack_value = _int(arg)
                    stack.append(stack_value)
                elif op == "CONST_BOOL":
                    if type(arg) is not bool:
                        raise MXBCV2RuntimeError("Malformed Bool constant")
                    stack.append(arg)
                elif op == "LOAD_LOCAL":
                    expected = checked_local_type(arg, fn.local_types, MXBCV2RuntimeError)
                    value = validate_local_value(
                        locals_[arg], expected, MXBCV2RuntimeError, operation="load"
                    )
                    stack.append(value)
                elif op == "STORE_LOCAL":
                    expected = checked_local_type(arg, fn.local_types, MXBCV2RuntimeError)
                    if not stack:
                        raise MXBCV2RuntimeError("Stack underflow")
                    value = validate_local_value(
                        stack[-1], expected, MXBCV2RuntimeError, operation="store"
                    )
                    stack.pop()
                    locals_[arg] = value
                elif op == "KILL_LOCAL":
                    checked_local_type(arg, fn.local_types, MXBCV2RuntimeError)
                    validate_local_value(
                        locals_[arg], fn.local_types[arg], MXBCV2RuntimeError, operation="kill"
                    )
                    locals_[arg] = None
                elif op in ("NEG", "POS"):
                    if not stack:
                        raise MXBCV2RuntimeError("Stack underflow")
                    value = stack.pop()
                    if type(value) is not int:
                        raise MXBCV2RuntimeError("Unary arithmetic requires Int")
                    stack.append(_int(-value if op == "NEG" else value))
                elif op == "CALL":
                    target, argc = arg
                    if len(stack) < argc:
                        raise MXBCV2RuntimeError("Stack underflow at CALL")
                    values = stack[-argc:] if argc else []
                    if argc:
                        del stack[-argc:]
                    stack.append(invoke(target, values, depth + 1))
                else:
                    if len(stack) < 2:
                        raise MXBCV2RuntimeError("Stack underflow")
                    right, left = stack.pop(), stack.pop()
                    if op in ("EQ", "NE"):
                        if type(left) is not type(right) or type(left) not in (int, bool):
                            raise MXBCV2RuntimeError("Equality type mismatch")
                        stack.append(left == right if op == "EQ" else left != right)
                    else:
                        if type(left) is not int or type(right) is not int:
                            raise MXBCV2RuntimeError("Arithmetic requires Int")
                        if op == "ADD": value = left + right
                        elif op == "SUB": value = left - right
                        elif op == "MUL": value = left * right
                        elif op == "DIV": value = _div(left, right)
                        elif op == "MOD": value = left - _div(left, right) * right
                        elif op == "LT": value = left < right
                        elif op == "LE": value = left <= right
                        elif op == "GT": value = left > right
                        elif op == "GE": value = left >= right
                        else: raise MXBCV2RuntimeError("Unsupported opcode")
                        stack.append(_int(value) if type(value) is int else value)
                if len(stack) > MAX_OPERAND_STACK_DEPTH:
                    raise MXBCV2RuntimeError(
                        f"Maximum operand stack depth {MAX_OPERAND_STACK_DEPTH} exceeded"
                    )
            term = block.terminator
            steps += 1
            if steps > max_steps:
                raise MXBCV2RuntimeError("Instruction budget exceeded")
            trace.append((name, block_id, len(block.instructions), term.opcode))
            if term.opcode == "BRANCH":
                if not stack:
                    raise MXBCV2RuntimeError("Stack underflow at BRANCH")
                condition = stack.pop()
                if type(condition) is not bool:
                    raise MXBCV2RuntimeError("BRANCH requires Bool")
                block_id = term.operand[0] if condition else term.operand[1]
            elif term.opcode == "JUMP":
                block_id = term.operand
            elif term.opcode == "RETURN":
                if len(stack) != 1:
                    raise MXBCV2RuntimeError("RETURN requires exactly one value")
                value = stack.pop()
                if not _matches_type(value, fn.return_type):
                    raise MXBCV2RuntimeError("Return value has wrong type")
                return _int(value) if fn.return_type == "Int" else value

    try:
        result = invoke(program.entry, tuple(args), 1)
    except MXBCV2RuntimeError:
        raise
    except (IndexError, KeyError, TypeError, AttributeError, ValueError) as exc:
        raise MXBCV2RuntimeError("Malformed verified MXBC program") from exc
    return {"value": result, "instructions_executed": steps, "trace": tuple(trace)}
