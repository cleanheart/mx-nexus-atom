"""Static type checker for ATOM v0.2's initial Int/Bool function subset."""
from dataclasses import dataclass
from .ast_v2 import Binary, BoolLiteral, Call, IntLiteral, Name, Unary, Let, Return, Block, IfStatement


class TypeCheckError(ValueError):
    pass


BUILTIN_TYPES = {"Int", "Bool"}


@dataclass(frozen=True)
class FunctionType:
    parameters: tuple[str, ...]
    result: str


def check_program(program):
    signatures = {}
    for fn in program.functions:
        if fn.name in signatures:
            raise TypeCheckError(f"Duplicate function {fn.name!r}")
        param_names = [p.name for p in fn.parameters]
        if len(param_names) != len(set(param_names)):
            raise TypeCheckError(f"Duplicate parameter in {fn.name!r}")
        for p in fn.parameters:
            if p.type_name.name not in BUILTIN_TYPES:
                raise TypeCheckError(f"Unknown type {p.type_name.name!r}")
        if fn.return_type.name not in BUILTIN_TYPES:
            raise TypeCheckError(f"Unknown return type {fn.return_type.name!r}")
        signatures[fn.name] = FunctionType(tuple(p.type_name.name for p in fn.parameters),
                                           fn.return_type.name)

    for fn in program.functions:
        scope = {p.name: p.type_name.name for p in fn.parameters}
        if not _check_block(Block(tuple(fn.body)), scope, signatures, fn.return_type.name):
            raise TypeCheckError(f"Function {fn.name!r} has a reachable path without return")


def _check_block(block, inherited_scope, signatures, return_type):
    scope = dict(inherited_scope)
    returned = False
    for statement in block.statements:
        if returned:
            raise TypeCheckError("Statement after return is unreachable")
        if isinstance(statement, Let):
            if statement.name in scope:
                raise TypeCheckError(f"Variable {statement.name!r} already declared")
            declared = statement.type_name.name
            if declared not in BUILTIN_TYPES:
                raise TypeCheckError(f"Unknown variable type {declared!r}")
            actual = _expr_type(statement.value, scope, signatures)
            if actual != declared:
                raise TypeCheckError(f"Variable {statement.name!r}: expected {declared}, got {actual}")
            scope[statement.name] = declared
        elif isinstance(statement, Return):
            actual = _expr_type(statement.value, scope, signatures)
            if actual != return_type:
                raise TypeCheckError(f"Return: expected {return_type}, got {actual}")
            returned = True
        elif isinstance(statement, IfStatement):
            condition_type = _expr_type(statement.condition, scope, signatures)
            if condition_type != "Bool":
                raise TypeCheckError(f"if condition must be Bool, got {condition_type}")
            then_returns = _check_block(statement.then_block, scope, signatures, return_type)
            else_returns = _check_block(statement.else_block, scope, signatures, return_type)
            returned = then_returns and else_returns
        else:
            raise TypeCheckError(f"Unsupported statement {type(statement).__name__}")
    return returned


def _expr_type(expr, scope, signatures):
    if isinstance(expr, IntLiteral):
        return "Int"
    if isinstance(expr, BoolLiteral):
        return "Bool"
    if isinstance(expr, Name):
        if expr.identifier not in scope:
            raise TypeCheckError(f"Unknown variable {expr.identifier!r}")
        return scope[expr.identifier]
    if isinstance(expr, Unary):
        operand = _expr_type(expr.operand, scope, signatures)
        if operand != "Int":
            raise TypeCheckError("Unary arithmetic requires Int")
        return "Int"
    if isinstance(expr, Binary):
        left = _expr_type(expr.left, scope, signatures)
        right = _expr_type(expr.right, scope, signatures)
        if expr.operator in ("==", "!="):
            if left != right:
                raise TypeCheckError("Equality operands must have the same type")
            return "Bool"
        if left != "Int" or right != "Int":
            raise TypeCheckError("Arithmetic/ordering operands must be Int")
        return "Bool" if expr.operator in ("<", "<=", ">", ">=") else "Int"
    if isinstance(expr, Call):
        if expr.function not in signatures:
            raise TypeCheckError(f"Unknown function {expr.function!r}")
        signature = signatures[expr.function]
        actual = tuple(_expr_type(arg, scope, signatures) for arg in expr.arguments)
        if actual != signature.parameters:
            raise TypeCheckError(f"Call {expr.function!r}: expected {signature.parameters}, got {actual}")
        return signature.result
    raise TypeCheckError(f"Unsupported expression {type(expr).__name__}")
