"""Isolated ATOM research frontend; reuse token/span grammar, never encode MXBC."""
from dataclasses import dataclass
from types import MappingProxyType

from mx.ast_v2 import (
    Assign, Binary, BoolLiteral, Call, ForStatement, Function, IfStatement,
    IntLiteral, Let, Name, Parameter, Return, SourceSpan, StringLiteral,
    Unary, WhileStatement,
)
from mx.parser_v2 import Parser, ParseError


@dataclass(frozen=True)
class BreakStmt:
    keyword_span: SourceSpan
    span: SourceSpan


@dataclass(frozen=True)
class ContinueStmt:
    keyword_span: SourceSpan
    span: SourceSpan


@dataclass(frozen=True, order=True)
class LoopId:
    function: int
    ordinal: int


@dataclass(frozen=True, order=True)
class Binding:
    id: int
    function: int
    slot: int
    scope: int
    name: str
    type_name: str


@dataclass(frozen=True)
class BoundProgram:
    ast: object
    loops: MappingProxyType
    transfers: MappingProxyType
    bindings: MappingProxyType
    scope_bindings: MappingProxyType
    expr_types: MappingProxyType
    function_ids: MappingProxyType


class FrontendError(ValueError):
    def __init__(self, code, message, span):
        super().__init__(message)
        self.code = code
        self.category = code
        self.span = span


class PrototypeParser(Parser):
    def function(self):
        # Pinned Parser.function has an early semantic return check. Keep its
        # grammar, but defer that check until the complete syntax pass succeeds.
        start = self.current.start
        if self.identifier() != "fn":
            token = self.last
            raise ParseError("Expected function declaration keyword 'fn'", self.source, token.start, token.end)
        name = self.identifier()
        self.expect("(")
        params = []
        if not self.accept(")"):
            while True:
                pstart = self.tokens[self.index - 1].start
                pname = self.identifier()
                self.expect(":")
                ptype = self.type_name()
                params.append(self._mark(Parameter(pname, ptype), pstart, self.last.end))
                if self.accept(")"):
                    break
                self.expect(",")
        self.expect("->")
        result_type = self.type_name()
        body = self.block()
        return self._mark(Function(name, tuple(params), result_type, body.statements),
                          start, self.last.end)

    def statement(self):
        token = self.current
        if token.kind == "IDENT" and token.text in ("break", "continue"):
            nxt = self.tokens[self.index + 1]
            if nxt.kind in ("NEWLINE", "EOF") or (nxt.kind == "SYMBOL" and nxt.text in (";", "}")):
                self.advance()
                span = self._span(token.start, token.end)
                cls = BreakStmt if token.text == "break" else ContinueStmt
                return cls(span, span)
        return super().statement()


def parse(source):
    return PrototypeParser(source).parse()


class _Binder:
    def __init__(self, ast):
        self.ast = ast
        self.loops = {}
        self.transfers = {}
        self.bindings = {}
        self.scope_bindings = {}
        self.expr_types = {}
        self.function_ids = {}
        self.signatures = {}
        self.next_scope = 0
        self.next_binding = 0

    def fail(self, code, message, node):
        raise FrontendError(code, message, node.span)

    def type(self, typ):
        if typ.name not in ("Int", "Bool"):
            self.fail("SRC_TYPE", f"Unknown type {typ.name!r}", typ)
        return typ.name

    def expect(self, value, required, env):
        actual = self.expr(value, env)
        if actual != required:
            self.fail("SRC_TYPE", f"Expected {required}, got {actual}", value)

    def lookup(self, node, name, env):
        if name not in env:
            self.fail("SRC_SCOPE", f"Unknown local {name!r}", node)
        result = env[name]
        self.bindings[id(node)] = result
        return result

    def expr(self, node, env):
        if isinstance(node, IntLiteral):
            typ = "Int"
        elif isinstance(node, BoolLiteral):
            typ = "Bool"
        elif isinstance(node, StringLiteral):
            typ = "String"
        elif isinstance(node, Name):
            typ = self.lookup(node, node.identifier, env).type_name
        elif isinstance(node, Unary):
            self.expect(node.operand, "Int", env)
            typ = "Int"
        elif isinstance(node, Binary):
            a = self.expr(node.left, env)
            b = self.expr(node.right, env)
            if node.operator in ("==", "!=") and a == b:
                typ = "Bool"
            elif node.operator == "+" and a == b == "String":
                typ = "String"
            elif a == b == "Int":
                typ = "Bool" if node.operator in ("<", "<=", ">", ">=") else "Int"
            else:
                self.fail("SRC_TYPE", f"Incompatible operands for {node.operator!r}: {a}, {b}", node)
        elif isinstance(node, Call):
            if node.function not in self.signatures:
                self.fail("SRC_SCOPE", f"Unknown function {node.function!r}", node)
            params, typ = self.signatures[node.function]
            if len(params) != len(node.arguments):
                self.fail("SRC_TYPE", f"Wrong argument count for {node.function!r}", node)
            for arg, atype in zip(node.arguments, params):
                self.expect(arg, atype, env)
        else:
            self.fail("SRC_TYPE", "Unsupported prototype expression", node)
        self.expr_types[id(node)] = typ
        return typ

    def scope(self, owner):
        sid = self.next_scope
        self.next_scope += 1
        self.scope_bindings[id(owner)] = []
        return sid

    def declare(self, node, typ, owner, sid, env):
        if node.name in env:
            self.fail("SRC_SCOPE", f"Variable {node.name!r} already declared", node)
        item = Binding(self.next_binding, self.function, self.next_slot,
                       sid, node.name, typ)
        self.next_binding += 1
        self.next_slot += 1
        env[node.name] = item
        self.bindings[id(node)] = item
        self.scope_bindings[id(owner)].append(item)
        return item

    def assignment(self, node, env):
        item = self.lookup(node, node.name, env)
        self.expect(node.value, item.type_name, env)

    def block(self, block, env, stack):
        return self.sequence(block.statements, block, self.scope(block), dict(env), stack)

    def sequence(self, statements, owner, sid, env, stack):
        falls = True
        for node in statements:
            if not falls:
                s = node.span
                # Primary locus is the first token, with the full statement as
                # related evidence. Do not resolve the dead subtree.
                tok = self.tokens_by_byte.get(s.start_offset)
                error = FrontendError("SRC_UNREACHABLE", "Unreachable statement", tok or s)
                error.statement_span = s
                raise error
            if isinstance(node, Let):
                typ = self.type(node.type_name)
                self.expect(node.value, typ, env)
                self.declare(node, typ, owner, sid, env)
            elif isinstance(node, Assign):
                self.assignment(node, env)
            elif isinstance(node, Return):
                self.expect(node.value, self.result_type, env)
                falls = False
            elif isinstance(node, (BreakStmt, ContinueStmt)):
                if not stack:
                    raise FrontendError("SRC_LOOP_CONTEXT", "No enclosing loop in this function", node.keyword_span)
                self.transfers[id(node)] = stack[-1]
                falls = False
            elif isinstance(node, IfStatement):
                self.expect(node.condition, "Bool", env)
                then_falls = self.block(node.then_block, env, stack)
                else_falls = self.block(node.else_block, env, stack)
                falls = then_falls or else_falls
            elif isinstance(node, (ForStatement, WhileStatement)):
                loop = LoopId(self.function, self.next_loop)
                self.next_loop += 1
                self.loops[id(node)] = loop
                loop_env = dict(env)
                sid_loop = self.scope(node)
                if isinstance(node, ForStatement):
                    init = node.initializer
                    if isinstance(init, Let):
                        typ = self.type(init.type_name)
                        self.expect(init.value, typ, env)
                        self.declare(init, typ, node, sid_loop, loop_env)
                    else:
                        self.assignment(init, env)
                self.expect(node.condition, "Bool", loop_env)
                if isinstance(node, ForStatement):
                    self.assignment(node.update, loop_env)
                self.block(node.body, loop_env, stack + (loop,))
                # Guard-false is always a structural path, including constant guards.
            else:
                self.fail("SRC_TYPE", "Unsupported prototype statement", node)
        return falls

    def run(self, parser):
        self.tokens_by_byte = {}
        # Compute scalar->byte boundaries once, then index each token in O(1).
        bs = [0]
        for ch in parser.source:
            bs.append(bs[-1] + len(ch.encode("utf-8")))
        for t in parser.tokens:
            if t.kind not in ("NEWLINE", "EOF"):
                self.tokens_by_byte[bs[t.start]] = SourceSpan(
                    bs[t.start], bs[t.end], t.line, t.column,
                    t.line, t.column + t.end - t.start,
                )
        # Definitions precede body binding, so forward calls are well typed.
        for ordinal, function in enumerate(self.ast.functions):
            self.function_ids[id(function)] = ordinal
            self.signatures[function.name] = (
                tuple(self.type(p.type_name) for p in function.parameters),
                self.type(function.return_type),
            )
        for function in self.ast.functions:
            self.function = self.function_ids[id(function)]
            self.next_slot = self.next_loop = 0
            ptypes, self.result_type = self.signatures[function.name]
            env = {}
            sid = self.scope(function)
            for param, typ in zip(function.parameters, ptypes):
                self.declare(param, typ, function, sid, env)
            if self.sequence(function.body, function, sid, env, ()):
                end = function.span
                close = SourceSpan(end.end_offset - 1, end.end_offset,
                                   end.end_line, end.end_column - 1,
                                   end.end_line, end.end_column)
                raise FrontendError("SRC_MISSING_RETURN", "Reachable function exit has no return", close)
        return BoundProgram(
            self.ast, MappingProxyType(self.loops), MappingProxyType(self.transfers),
            MappingProxyType(self.bindings),
            MappingProxyType({k: tuple(v) for k, v in self.scope_bindings.items()}),
            MappingProxyType(self.expr_types), MappingProxyType(self.function_ids),
        )


def bind(source):
    parser = PrototypeParser(source)
    return _Binder(parser.parse()).run(parser)
