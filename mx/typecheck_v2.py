"""Static type and lexical-scope checker for ATOM v0.2."""
from dataclasses import dataclass
from .ast_v2 import Assign, Binary, BoolLiteral, Call, IntLiteral, StringLiteral, Name, Unary, Let, Return, Block, IfStatement, WhileStatement, ForStatement


class TypeCheckError(ValueError):
    def __init__(self, message, *, span=None, category="semantic"):
        super().__init__(message)
        self.message = message
        self.span = span
        self.category = category

    def format_diagnostic(self, source, filename="<source>"):
        if self.span is None:
            return f"{filename}: — {self.message} [{self.category}]"
        span = self.span
        lines = source.splitlines()
        fragment = lines[span.line - 1] if 0 < span.line <= len(lines) else ""
        caret_width = max(1, span.end_column - span.column) if span.end_line == span.line else 1
        return (f"{filename}:{span.line}:{span.column} — {self.message} "
                f"[{self.category}]\n{fragment}\n"
                f"{' ' * (span.column - 1)}{'^' * caret_width}")


BUILTIN_TYPES = {"Int", "Bool"}


@dataclass(frozen=True)
class FunctionType:
    parameters: tuple[str, ...]
    result: str


def check_program(program):
    signatures = {}
    for fn in program.functions:
        if fn.name in signatures:
            raise TypeCheckError(f"Duplicate function {fn.name!r}", span=fn.span)
        param_names = [p.name for p in fn.parameters]
        if len(param_names) != len(set(param_names)):
            duplicate = next(p for i, p in enumerate(fn.parameters)
                             if p.name in param_names[:i])
            raise TypeCheckError(f"Duplicate parameter {duplicate.name!r}",
                                 span=duplicate.span)
        for p in fn.parameters:
            if p.type_name.name not in BUILTIN_TYPES:
                raise TypeCheckError(f"Unknown type {p.type_name.name!r}",
                                     span=p.type_name.span, category="type")
        if fn.return_type.name not in BUILTIN_TYPES:
            raise TypeCheckError(f"Unknown return type {fn.return_type.name!r}",
                                 span=fn.return_type.span, category="type")
        signatures[fn.name] = FunctionType(tuple(p.type_name.name for p in fn.parameters),
                                           fn.return_type.name)

    for fn in program.functions:
        scope = {p.name: p.type_name.name for p in fn.parameters}
        if not _check_block(Block(tuple(fn.body), fn.span), scope,
                            signatures, fn.return_type.name):
            raise TypeCheckError(f"Function {fn.name!r} has a reachable path without return",
                                 span=fn.span)


def _check_block(block, inherited_scope, signatures, return_type):
    # Each lexical block owns a fresh name table. Parent bindings are visible,
    # but declarations in this block never mutate the parent or sibling branch.
    scope = dict(inherited_scope)
    returned = False
    for statement in block.statements:
        if returned:
            raise TypeCheckError("Statement after return is unreachable",
                                 span=statement.span, category="control-flow")
        if isinstance(statement, Let):
            if statement.name in scope:
                raise TypeCheckError(f"Variable {statement.name!r} already declared",
                                     span=statement.span, category="scope")
            declared = statement.type_name.name
            if declared not in BUILTIN_TYPES:
                raise TypeCheckError(f"Unknown variable type {declared!r}",
                                     span=statement.type_name.span, category="type")
            actual = _expr_type(statement.value, scope, signatures)
            if actual != declared:
                raise TypeCheckError(f"Variable {statement.name!r}: expected {declared}, got {actual}",
                                     span=statement.value.span, category="type")
            scope[statement.name] = declared
        elif isinstance(statement, Assign):
            if statement.name not in scope:
                raise TypeCheckError(f"Unknown local {statement.name!r}",
                                     span=statement.span, category="scope")
            actual = _expr_type(statement.value, scope, signatures)
            expected = scope[statement.name]
            if actual != expected:
                raise TypeCheckError(
                    f"Assignment to {statement.name!r}: expected {expected}, got {actual}",
                    span=statement.value.span, category="type")
        elif isinstance(statement, Return):
            actual = _expr_type(statement.value, scope, signatures)
            if actual != return_type:
                raise TypeCheckError(f"Return: expected {return_type}, got {actual}",
                                     span=statement.value.span, category="type")
            returned = True
        elif isinstance(statement, ForStatement):
            # Initializer, condition, update and body share a loop-owned scope.
            # The body itself receives a nested block scope.
            loop_scope = dict(scope)
            initializer = statement.initializer
            if isinstance(initializer, Let):
                if initializer.name in loop_scope:
                    raise TypeCheckError(f"Variable {initializer.name!r} already declared",
                                         span=initializer.span, category="scope")
                declared = initializer.type_name.name
                if declared not in BUILTIN_TYPES:
                    raise TypeCheckError(f"Unknown variable type {declared!r}",
                                         span=initializer.type_name.span, category="type")
                actual = _expr_type(initializer.value, loop_scope, signatures)
                if actual != declared:
                    raise TypeCheckError(f"Variable {initializer.name!r}: expected {declared}, got {actual}",
                                         span=initializer.value.span, category="type")
                loop_scope[initializer.name] = declared
            elif isinstance(initializer, Assign):
                if initializer.name not in loop_scope:
                    raise TypeCheckError(f"Unknown local {initializer.name!r}",
                                         span=initializer.span, category="scope")
                actual = _expr_type(initializer.value, loop_scope, signatures)
                expected = loop_scope[initializer.name]
                if actual != expected:
                    raise TypeCheckError(f"Assignment to {initializer.name!r}: expected {expected}, got {actual}",
                                         span=initializer.value.span, category="type")
            else:
                raise TypeCheckError("for initializer must be a declaration or assignment",
                                     span=statement.span, category="syntax")
            condition_type = _expr_type(statement.condition, loop_scope, signatures)
            if condition_type != "Bool":
                raise TypeCheckError(f"for condition must be Bool, got {condition_type}",
                                     span=statement.condition.span, category="type")
            update = statement.update
            if update.name not in loop_scope:
                raise TypeCheckError(f"Unknown local {update.name!r}",
                                     span=update.span, category="scope")
            update_type = _expr_type(update.value, loop_scope, signatures)
            expected = loop_scope[update.name]
            if update_type != expected:
                raise TypeCheckError(f"Assignment to {update.name!r}: expected {expected}, got {update_type}",
                                     span=update.value.span, category="type")
            _check_block(statement.body, loop_scope, signatures, return_type)
        elif isinstance(statement, WhileStatement):
            condition_type = _expr_type(statement.condition, scope, signatures)
            if condition_type != "Bool":
                raise TypeCheckError(f"while condition must be Bool, got {condition_type}",
                                     span=statement.condition.span, category="type")
            # The body has its own lexical scope. Its declarations do not escape,
            # and a loop may execute zero times, so it never proves function return.
            _check_block(statement.body, scope, signatures, return_type)
        elif isinstance(statement, IfStatement):
            condition_type = _expr_type(statement.condition, scope, signatures)
            if condition_type != "Bool":
                raise TypeCheckError(f"if condition must be Bool, got {condition_type}",
                                     span=statement.condition.span, category="type")
            then_returns = _check_block(statement.then_block, scope, signatures, return_type)
            else_returns = _check_block(statement.else_block, scope, signatures, return_type)
            returned = then_returns and else_returns
        else:
            raise TypeCheckError(f"Unsupported statement {type(statement).__name__}",
                                 span=getattr(statement, "span", None))
    return returned


def _expr_type(expr, scope, signatures):
    if isinstance(expr, IntLiteral):
        return "Int"
    if isinstance(expr, BoolLiteral):
        return "Bool"
    if isinstance(expr, StringLiteral):
        return "String"
    if isinstance(expr, Name):
        if expr.identifier not in scope:
            raise TypeCheckError(f"Unknown local {expr.identifier!r}",
                                 span=expr.span, category="scope")
        return scope[expr.identifier]
    if isinstance(expr, Unary):
        operand = _expr_type(expr.operand, scope, signatures)
        if operand != "Int":
            raise TypeCheckError("Unary arithmetic requires Int",
                                 span=expr.span, category="type")
        return "Int"
    if isinstance(expr, Binary):
        left = _expr_type(expr.left, scope, signatures)
        right = _expr_type(expr.right, scope, signatures)
        if expr.operator in ("==", "!="):
            if left != right:
                raise TypeCheckError("Equality operands must have the same type",
                                     span=expr.span, category="type")
            return "Bool"
        if expr.operator == "+" and left == right == "String":
            return "String"
        if left != "Int" or right != "Int":
            raise TypeCheckError("Arithmetic/ordering operands must be Int",
                                 span=expr.span, category="type")
        return "Bool" if expr.operator in ("<", "<=", ">", ">=") else "Int"
    if isinstance(expr, Call):
        if expr.function not in signatures:
            raise TypeCheckError(f"Unknown function {expr.function!r}",
                                 span=expr.span, category="name")
        signature = signatures[expr.function]
        actual = tuple(_expr_type(arg, scope, signatures) for arg in expr.arguments)
        if actual != signature.parameters:
            raise TypeCheckError(f"Call {expr.function!r}: expected {signature.parameters}, got {actual}",
                                 span=expr.span, category="type")
        return signature.result
    raise TypeCheckError(f"Unsupported expression {type(expr).__name__}",
                         span=getattr(expr, "span", None))
