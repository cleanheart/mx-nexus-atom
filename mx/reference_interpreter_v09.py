"""Independent AST tree-walking interpreter for the supported ATOM v0.9 subset.

This module deliberately does not import the production type checker, CFG
lowerer, IR, MXBC encoder/decoder, identity verifier, or VM.
The parser/AST front-end is shared; execution semantics are independently
implemented here.
"""
from __future__ import annotations

import hashlib
import json
import unicodedata

from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, ForStatement, Function, IfStatement,
    IntLiteral, Let, Name, Return, StringLiteral, Unary, WhileStatement,
)
from .frontends_v03 import parse_multilingual

INT_MIN = -(1 << 63)
INT_MAX = (1 << 63) - 1
DEFAULT_MAX_STEPS = 1_000_000
DEFAULT_MAX_CALL_DEPTH = 64


class ReferenceSemanticError(ValueError):
    """A source-level semantic error found by the independent interpreter."""


class ReferenceTrap(RuntimeError):
    """A deterministic runtime trap in the independent execution semantics."""


class _ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _checked_int(value):
    if type(value) is not int or not INT_MIN <= value <= INT_MAX:
        raise ReferenceTrap("Int overflow or invalid Int value")
    return value


def _trunc_div(a, b):
    if b == 0:
        raise ReferenceTrap("Division by zero")
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def _function_id(fn):
    if not fn.name or unicodedata.normalize("NFC", fn.name) != fn.name:
        raise ReferenceSemanticError("Function name must be non-empty NFC text")
    type_ids = {
        t: "ATOM.TYPE.V1:" + hashlib.sha256(t.encode("ascii")).hexdigest()
        for t in ("Int", "Bool")
    }
    try:
        parameter_ids = [type_ids[p.type_name.name] for p in fn.parameters]
    except KeyError as exc:
        raise ReferenceSemanticError(f"Unsupported parameter type: {exc.args[0]}") from exc
    record = {
        "schema": "ATOM.FUNCTION.IDENTITY",
        "version": 1,
        "module_id": "ATOM.MODULE.ROOT.V1",
        "qualified_name": fn.name,
        "parameter_type_ids": parameter_ids,
    }
    return "ATOM.FN.V1:" + hashlib.sha256(_canonical(record)).hexdigest()


class ReferenceInterpreterV09:
    """Tree-walking evaluator with lexical scopes, independent checks and budgets."""

    def __init__(self, program, *, entry=None, max_steps=DEFAULT_MAX_STEPS,
                 max_call_depth=DEFAULT_MAX_CALL_DEPTH):
        if type(max_steps) is not int or max_steps < 1:
            raise ReferenceSemanticError("Invalid reference instruction budget")
        if type(max_call_depth) is not int or max_call_depth < 1:
            raise ReferenceSemanticError("Invalid reference call-depth limit")
        if len(program.functions) > 4096:
            raise ReferenceSemanticError("Function count exceeds reference limit")
        self.program = program
        self.functions = {}
        self.signatures = {}
        self.identities = {}
        self.entry = entry or (program.functions[-1].name if program.functions else None)
        self.max_steps = max_steps
        self.max_call_depth = max_call_depth
        self.steps = 0
        self.call_trace = []
        self.branch_trace = []
        self._validate_program()

    @classmethod
    def from_source(cls, source, language="en", **kwargs):
        try:
            program = parse_multilingual(source, language)
        except Exception as exc:
            raise ReferenceSemanticError(f"Source parse rejected: {exc}") from exc
        return cls(program, **kwargs)

    def _validate_program(self):
        if not self.program.functions:
            raise ReferenceSemanticError("Program has no functions")
        for fn in self.program.functions:
            if fn.name in self.functions:
                raise ReferenceSemanticError(f"Duplicate function {fn.name!r}")
            params = tuple(p.type_name.name for p in fn.parameters)
            result = fn.return_type.name
            if any(t not in ("Int", "Bool") for t in params + (result,)):
                raise ReferenceSemanticError("Only Int and Bool are supported")
            if len({p.name for p in fn.parameters}) != len(fn.parameters):
                raise ReferenceSemanticError(f"Duplicate parameter in {fn.name}")
            self.functions[fn.name] = fn
            self.signatures[fn.name] = (params, result)
            self.identities[fn.name] = _function_id(fn)
        if self.entry not in self.functions:
            raise ReferenceSemanticError(f"Unknown entry function {self.entry!r}")
        for fn in self.program.functions:
            env = {p.name: p.type_name.name for p in fn.parameters}
            self._check_block(fn.body, env, fn.return_type.name)

    def _check_expr(self, node, env):
        if isinstance(node, IntLiteral):
            if type(node.value) is not int:
                raise ReferenceSemanticError("Malformed Int literal")
            _checked_int(node.value)
            return "Int"
        if isinstance(node, BoolLiteral):
            if type(node.value) is not bool:
                raise ReferenceSemanticError("Malformed Bool literal")
            return "Bool"
        if isinstance(node, StringLiteral):
            raise ReferenceSemanticError("String values are unsupported by MXBC v2 v0.9 subset")
        if isinstance(node, Name):
            if node.identifier not in env:
                raise ReferenceSemanticError(f"Unknown local {node.identifier!r}")
            return env[node.identifier]
        if isinstance(node, Unary):
            if node.operator not in ("+", "-") or self._check_expr(node.operand, env) != "Int":
                raise ReferenceSemanticError("Unary arithmetic requires Int")
            return "Int"
        if isinstance(node, Binary):
            left, right = self._check_expr(node.left, env), self._check_expr(node.right, env)
            op = node.operator
            if op in ("==", "!="):
                if left != right:
                    raise ReferenceSemanticError("Equality operands must have identical types")
                return "Bool"
            if left != "Int" or right != "Int":
                raise ReferenceSemanticError("Arithmetic and ordering require Int operands")
            if op not in ("+", "-", "*", "/", "%", "<", "<=", ">", ">="):
                raise ReferenceSemanticError(f"Unsupported operator {op!r}")
            return "Bool" if op in ("<", "<=", ">", ">=") else "Int"
        if isinstance(node, Call):
            if node.function not in self.signatures:
                raise ReferenceSemanticError(f"Unknown function {node.function!r}")
            actual = tuple(self._check_expr(arg, env) for arg in node.arguments)
            params, result = self.signatures[node.function]
            if actual != params:
                raise ReferenceSemanticError(
                    f"Call {node.function!r} expects {params}, got {actual}")
            return result
        raise ReferenceSemanticError(f"Unsupported expression node {type(node).__name__}")

    def _check_block(self, statements, inherited, return_type):
        env = dict(inherited)
        definitely_returns = False
        for statement in statements:
            if definitely_returns:
                raise ReferenceSemanticError("Unreachable statement after return")
            if isinstance(statement, Let):
                if statement.name in env:
                    raise ReferenceSemanticError(f"Duplicate local {statement.name!r}")
                declared = statement.type_name.name
                if declared not in ("Int", "Bool") or self._check_expr(statement.value, env) != declared:
                    raise ReferenceSemanticError(f"Invalid declaration for {statement.name!r}")
                env[statement.name] = declared
            elif isinstance(statement, Assign):
                if statement.name not in env:
                    raise ReferenceSemanticError(f"Unknown local {statement.name!r}")
                if self._check_expr(statement.value, env) != env[statement.name]:
                    raise ReferenceSemanticError(f"Assignment type mismatch for {statement.name!r}")
            elif isinstance(statement, Return):
                if self._check_expr(statement.value, env) != return_type:
                    raise ReferenceSemanticError("Return type mismatch")
                definitely_returns = True
            elif isinstance(statement, IfStatement):
                if self._check_expr(statement.condition, env) != "Bool":
                    raise ReferenceSemanticError("if condition must be Bool")
                left = self._check_block(statement.then_block.statements, env, return_type)
                right = self._check_block(statement.else_block.statements, env, return_type)
                definitely_returns = left and right
            elif isinstance(statement, WhileStatement):
                if self._check_expr(statement.condition, env) != "Bool":
                    raise ReferenceSemanticError("while condition must be Bool")
                self._check_block(statement.body.statements, env, return_type)
            elif isinstance(statement, ForStatement):
                loop_env = dict(env)
                init = statement.initializer
                if isinstance(init, Let):
                    if init.name in loop_env:
                        raise ReferenceSemanticError(f"Duplicate loop local {init.name!r}")
                    if init.type_name.name not in ("Int", "Bool") or self._check_expr(init.value, loop_env) != init.type_name.name:
                        raise ReferenceSemanticError("Invalid for initializer")
                    loop_env[init.name] = init.type_name.name
                elif isinstance(init, Assign):
                    if init.name not in loop_env or self._check_expr(init.value, loop_env) != loop_env[init.name]:
                        raise ReferenceSemanticError("Invalid for assignment initializer")
                else:
                    raise ReferenceSemanticError("Unsupported for initializer")
                if self._check_expr(statement.condition, loop_env) != "Bool":
                    raise ReferenceSemanticError("for condition must be Bool")
                if statement.update.name not in loop_env or self._check_expr(statement.update.value, loop_env) != loop_env[statement.update.name]:
                    raise ReferenceSemanticError("Invalid for update")
                self._check_block(statement.body.statements, loop_env, return_type)
            else:
                raise ReferenceSemanticError(f"Unsupported statement node {type(statement).__name__}")
        return definitely_returns

    def _tick(self, label):
        self.steps += 1
        if self.steps > self.max_steps:
            raise ReferenceTrap("Reference instruction budget exceeded")

    def _eval(self, node, env, depth):
        self._tick(type(node).__name__)
        if isinstance(node, IntLiteral):
            return _checked_int(node.value)
        if isinstance(node, BoolLiteral):
            return node.value
        if isinstance(node, Name):
            value = self._lookup(env, node.identifier)
            if value is _UNINITIALIZED:
                raise ReferenceTrap(f"Read of uninitialized local {node.identifier!r}")
            return value
        if isinstance(node, Unary):
            value = self._eval(node.operand, env, depth)
            return _checked_int(-value if node.operator == "-" else value)
        if isinstance(node, Binary):
            left = self._eval(node.left, env, depth)
            right = self._eval(node.right, env, depth)
            op = node.operator
            if op == "==": return left == right
            if op == "!=": return left != right
            if op == "+": return _checked_int(left + right)
            if op == "-": return _checked_int(left - right)
            if op == "*": return _checked_int(left * right)
            if op == "/": return _checked_int(_trunc_div(left, right))
            if op == "%": return _checked_int(left - _trunc_div(left, right) * right)
            if op == "<": return left < right
            if op == "<=": return left <= right
            if op == ">": return left > right
            if op == ">=": return left >= right
            raise ReferenceTrap(f"Unsupported operator {op!r}")
        if isinstance(node, Call):
            args = tuple(self._eval(arg, env, depth) for arg in node.arguments)
            return self._invoke(node.function, args, depth + 1)
        raise ReferenceTrap(f"Unsupported expression node {type(node).__name__}")

    def _lookup(self, scopes, name):
        for scope in reversed(scopes):
            if name in scope:
                return scope[name]
        raise ReferenceTrap(f"Unknown local {name!r}")

    def _assign(self, scopes, name, value):
        for scope in reversed(scopes):
            if name in scope:
                scope[name] = value
                return
        raise ReferenceTrap(f"Unknown local {name!r}")

    def _exec_block(self, statements, scopes, depth):
        local = {}
        scopes.append(local)
        try:
            for statement in statements:
                self._tick(type(statement).__name__)
                if isinstance(statement, Let):
                    local[statement.name] = self._eval(statement.value, scopes, depth)
                elif isinstance(statement, Assign):
                    self._assign(scopes, statement.name, self._eval(statement.value, scopes, depth))
                elif isinstance(statement, Return):
                    raise _ReturnSignal(self._eval(statement.value, scopes, depth))
                elif isinstance(statement, IfStatement):
                    condition = self._eval(statement.condition, scopes, depth)
                    decision = bool(condition)
                    self.branch_trace.append((self.identities[self._current_fn], "if", decision))
                    branch = statement.then_block if decision else statement.else_block
                    self._exec_block(branch.statements, scopes, depth)
                elif isinstance(statement, WhileStatement):
                    iteration = 0
                    while self._eval(statement.condition, scopes, depth):
                        self.branch_trace.append((self.identities[self._current_fn], "while", True))
                        self._tick("while-iteration")
                        self._exec_block(statement.body.statements, scopes, depth)
                        iteration += 1
                    self.branch_trace.append((self.identities[self._current_fn], "while", False))
                elif isinstance(statement, ForStatement):
                    loop_scope = {}
                    scopes.append(loop_scope)
                    try:
                        init = statement.initializer
                        if isinstance(init, Let):
                            loop_scope[init.name] = self._eval(init.value, scopes, depth)
                        else:
                            self._assign(scopes, init.name, self._eval(init.value, scopes, depth))
                        while self._eval(statement.condition, scopes, depth):
                            self.branch_trace.append((self.identities[self._current_fn], "for", True))
                            self._tick("for-iteration")
                            self._exec_block(statement.body.statements, scopes, depth)
                            self._assign(scopes, statement.update.name,
                                         self._eval(statement.update.value, scopes, depth))
                        self.branch_trace.append((self.identities[self._current_fn], "for", False))
                    finally:
                        scopes.pop()
                else:
                    raise ReferenceTrap(f"Unsupported statement node {type(statement).__name__}")
        finally:
            scopes.pop()

    def _invoke(self, name, args, depth):
        if depth > self.max_call_depth:
            raise ReferenceTrap("Maximum call depth exceeded")
        fn = self.functions[name]
        if len(args) != len(fn.parameters):
            raise ReferenceTrap("Wrong argument count")
        env = {}
        for parameter, value in zip(fn.parameters, args):
            typ = parameter.type_name.name
            if typ == "Int":
                env[parameter.name] = _checked_int(value)
            elif typ == "Bool" and type(value) is bool:
                env[parameter.name] = value
            else:
                raise ReferenceTrap("Argument type mismatch")
        caller = getattr(self, "_current_fn", None)
        self.call_trace.append((
            self.identities[caller] if caller is not None else None,
            self.identities[name], tuple(args),
        ))
        previous = self._current_fn if hasattr(self, "_current_fn") else None
        self._current_fn = name
        try:
            try:
                self._exec_block(fn.body, [env], depth)
            except _ReturnSignal as signal:
                result = signal.value
            else:
                raise ReferenceTrap("Function completed without return")
            result_type = fn.return_type.name
            if result_type == "Int":
                return _checked_int(result)
            if result_type == "Bool" and type(result) is bool:
                return result
            raise ReferenceTrap("Return type mismatch")
        finally:
            if previous is None:
                try: del self._current_fn
                except AttributeError: pass
            else:
                self._current_fn = previous

    def run(self, args=()):
        if type(args) not in (tuple, list):
            raise ReferenceSemanticError("Entry arguments must be list or tuple")
        value = self._invoke(self.entry, tuple(args), 1)
        return {
            "value": value,
            "return_type": self.functions[self.entry].return_type.name,
            "call_trace": tuple(self.call_trace),
            "branch_trace": tuple(self.branch_trace),
            "reference_steps": self.steps,
            "function_identities": dict(self.identities),
        }


_UNINITIALIZED = object()


def interpret_source_v09(source, language="en", entry=None, args=(), *,
                         max_steps=DEFAULT_MAX_STEPS,
                         max_call_depth=DEFAULT_MAX_CALL_DEPTH):
    interpreter = ReferenceInterpreterV09.from_source(
        source, language, entry=entry, max_steps=max_steps,
        max_call_depth=max_call_depth)
    return interpreter, interpreter.run(args)
