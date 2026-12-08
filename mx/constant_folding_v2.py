"""Compile-time folding for bounded ATOM v0.2 String expressions.

String values are compile-time-only. Every String expression must fold away before
CFG/bytecode lowering; this module never introduces a runtime String value.
"""
from dataclasses import replace

from .ast_v2 import Binary, BoolLiteral, IfStatement, Let, Program, Return, StringLiteral
from .typecheck_v2 import TypeCheckError

MAX_FOLDED_STRING_BYTES = 65536


def _fold_expr(expr):
    if isinstance(expr, Binary):
        left = _fold_expr(expr.left)
        right = _fold_expr(expr.right)
        folded = replace(expr, left=left, right=right)
        if expr.operator == "+" and isinstance(left, StringLiteral) and isinstance(right, StringLiteral):
            value = left.value + right.value
            if len(value.encode("utf-8")) > MAX_FOLDED_STRING_BYTES:
                raise TypeCheckError("Folded String constant exceeds 65536 UTF-8 bytes",
                                     span=expr.span, category="constant-fold")
            return StringLiteral(value, expr.span)
        if expr.operator in ("==", "!=") and isinstance(left, StringLiteral) and isinstance(right, StringLiteral):
            equal = left.value == right.value
            return BoolLiteral(equal if expr.operator == "==" else not equal, expr.span)
        return folded
    return expr


def _fold_statements(statements):
    result = []
    for statement in statements:
        if isinstance(statement, Let):
            result.append(replace(statement, value=_fold_expr(statement.value)))
        elif isinstance(statement, Return):
            result.append(replace(statement, value=_fold_expr(statement.value)))
        elif isinstance(statement, IfStatement):
            result.append(replace(
                statement,
                condition=_fold_expr(statement.condition),
                then_block=replace(statement.then_block, statements=_fold_statements(statement.then_block.statements)),
                else_block=replace(statement.else_block, statements=_fold_statements(statement.else_block.statements)),
            ))
        else:
            result.append(statement)
    return tuple(result)


def fold_string_constants(program):
    """Return a new AST with constant String concatenations/equalities folded."""
    functions = tuple(replace(fn, body=_fold_statements(fn.body)) for fn in program.functions)
    return replace(program, functions=functions)
