"""Shared typed abstract-state transfer rules for ATOM v0.2 IR and CFG.

This module is the single authority for operand-stack limits, primitive types,
integer bounds, and instruction-level abstract interpretation.
"""
MAX_OPERAND_STACK_DEPTH = 1024
INT_MIN = -(2 ** 63)
INT_MAX = (2 ** 63) - 1
TYPES = frozenset(("Int", "Bool"))


class TypedStateError(ValueError):
    pass


def require_type(value, context):
    if type(value) is not str or value not in TYPES:
        raise TypedStateError(f"Invalid {context} type")


def transfer_instruction(op, operand, stack, initialized, local_types,
                         signatures, where):
    """Apply one typed instruction to mutable stack/init state."""
    if op == "CONST_INT":
        if type(operand) is not int or not INT_MIN <= operand <= INT_MAX:
            raise TypedStateError(f"Invalid Int constant at {where}")
        stack.append("Int")
    elif op == "CONST_BOOL":
        if type(operand) is not bool:
            raise TypedStateError(f"Invalid Bool constant at {where}")
        stack.append("Bool")
    elif op in ("LOAD_LOCAL", "STORE_LOCAL", "KILL_LOCAL"):
        if type(operand) is not int or not 0 <= operand < len(local_types):
            raise TypedStateError(f"Invalid local slot at {where}")
        expected = local_types[operand]
        if op == "LOAD_LOCAL":
            if operand not in initialized:
                raise TypedStateError(f"Read of uninitialized local at {where}")
            stack.append(expected)
        elif op == "STORE_LOCAL":
            if not stack:
                raise TypedStateError(f"Stack underflow at STORE_LOCAL at {where}")
            actual = stack.pop()
            if actual != expected:
                raise TypedStateError(
                    f"STORE_LOCAL type mismatch: expected {expected}, got {actual} at {where}"
                )
            initialized.add(operand)
        else:
            if operand not in initialized:
                raise TypedStateError(f"Kill of uninitialized local at {where}")
            initialized.remove(operand)
    elif op in ("NEG", "POS"):
        if not stack:
            raise TypedStateError(f"Stack underflow at {op} at {where}")
        if stack.pop() != "Int":
            raise TypedStateError(f"{op} requires Int operand at {where}")
        stack.append("Int")
    elif op in ("ADD", "SUB", "MUL", "DIV", "MOD"):
        if len(stack) < 2:
            raise TypedStateError(f"Stack underflow at {op} at {where}")
        right, left = stack.pop(), stack.pop()
        if left != "Int" or right != "Int":
            raise TypedStateError(f"{op} requires Int operands at {where}")
        stack.append("Int")
    elif op in ("EQ", "NE"):
        if len(stack) < 2:
            raise TypedStateError(f"Stack underflow at {op} at {where}")
        right, left = stack.pop(), stack.pop()
        if left != right or left not in TYPES:
            raise TypedStateError(
                f"Equality operands must have the same type (Int or Bool) at {where}"
            )
        stack.append("Bool")
    elif op in ("LT", "LE", "GT", "GE"):
        if len(stack) < 2:
            raise TypedStateError(f"Stack underflow at {op} at {where}")
        right, left = stack.pop(), stack.pop()
        if left != "Int" or right != "Int":
            raise TypedStateError(f"{op} requires Int operands at {where}")
        stack.append("Bool")
    elif op == "CALL":
        if (type(operand) is not tuple or len(operand) != 2
                or type(operand[0]) is not str or type(operand[1]) is not int
                or operand[0] not in signatures):
            raise TypedStateError(f"Invalid function call target or arity at {where}")
        params, result = signatures[operand[0]]
        count = operand[1]
        if count != len(params) or len(stack) < count:
            raise TypedStateError(f"Invalid function call target, arity, or stack at {where}")
        actual = stack[-count:] if count else []
        if count:
            del stack[-count:]
        if tuple(actual) != tuple(params):
            raise TypedStateError(f"Function call argument type mismatch at {where}")
        stack.append(result)
    else:
        raise TypedStateError(f"Unknown opcode {op!r} at {where}")

    if len(stack) > MAX_OPERAND_STACK_DEPTH:
        raise TypedStateError(
            f"Maximum operand stack depth {MAX_OPERAND_STACK_DEPTH} exceeded at {where}"
        )
