"""Compile-time folding for bounded ATOM v0.2 String expressions.

String values are compile-time-only. Every String expression must fold away before
CFG/bytecode lowering; this module never introduces a runtime String value.
"""
from dataclasses import replace

from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, ForStatement, IfStatement, Let, Return,
    StringLiteral, Unary, WhileStatement,
)
from .typecheck_v2 import TypeCheckError

MAX_FOLDED_STRING_BYTES = 65536


def _fold_expr(expr):
    if isinstance(expr, Unary):
        return replace(expr, operand=_fold_expr(expr.operand))
    if isinstance(expr, Call):
        return replace(expr, arguments=tuple(_fold_expr(arg) for arg in expr.arguments))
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


def _fold_block(block):
    return replace(block, statements=_fold_statements(block.statements))


def _fold_statement(statement):
    if isinstance(statement, (Let, Assign, Return)):
        return replace(statement, value=_fold_expr(statement.value))
    if isinstance(statement, IfStatement):
        return replace(statement,
                       condition=_fold_expr(statement.condition),
                       then_block=_fold_block(statement.then_block),
                       else_block=_fold_block(statement.else_block))
    if isinstance(statement, WhileStatement):
        return replace(statement, condition=_fold_expr(statement.condition),
                       body=_fold_block(statement.body))
    if isinstance(statement, ForStatement):
        return replace(statement, initializer=_fold_statement(statement.initializer),
                       condition=_fold_expr(statement.condition),
                       update=_fold_statement(statement.update), body=_fold_block(statement.body))
    return statement


def _fold_statements(statements):
    return tuple(_fold_statement(statement) for statement in statements)


def fold_string_constants(program):
    """Return a new AST with constant String concatenations/equalities folded."""
    functions = tuple(replace(fn, body=_fold_statements(fn.body)) for fn in program.functions)
    return replace(program, functions=functions)
