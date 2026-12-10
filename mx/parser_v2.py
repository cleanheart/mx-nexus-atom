"""Recursive-descent declarations + Pratt expression parser for ATOM v0.2."""
from dataclasses import replace
import re
from .lexer_v2 import lex_v2, LexError
from .diagnostics_v2 import DiagnosticError
from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, Function, IntLiteral, Let, Name, Parameter, Program,
    Return, TypeName, Unary, Block, IfStatement, WhileStatement, ForStatement, SourceSpan, StringLiteral,
)


class ParseError(DiagnosticError):
    def __init__(self, message, source="", start=0, end=None):
        super().__init__(message, category="syntax", source=source, start=start, end=end)


MAX_INTEGER_DIGITS = 128
_SYMBOLS = frozenset({"->", "==", "!=", "<", "<=", ">", ">=", "+", "-", "*", "/", "%", "=", "(", ")", ":", ",", "{", "}", ";"})


class Parser:
    def __init__(self, source: str, *, recover=False):
        try:
            self.tokens = lex_v2(source)
        except LexError:
            raise
        self.source = source
        self.index = 0
        self.last = self.tokens[0]
        self.recover = recover
        self.errors = []

    @property
    def current(self):
        return self.tokens[self.index]

    def _span(self, start, end):
        prefix = self.source[:start]
        body = self.source[start:end]
        prefix_parts = re.split(r"\r\n|\r|\n", prefix)
        body_parts = re.split(r"\r\n|\r|\n", body)
        line = len(prefix_parts)
        column = len(prefix_parts[-1]) + 1
        end_line = line + len(body_parts) - 1
        end_column = (len(body_parts[-1]) + 1 if len(body_parts) > 1
                      else column + len(body))
        return SourceSpan(
            len(self.source[:start].encode("utf-8")),
            len(self.source[:end].encode("utf-8")),
            line, column, end_line, end_column,
        )

    def _mark(self, node, start, end):
        return replace(node, span=self._span(start, end))

    def advance(self):
        token = self.current
        if token.kind != "EOF":
            self.index += 1
        self.last = token
        return token

    def accept(self, text: str) -> bool:
        expected_kind = "SYMBOL" if text in _SYMBOLS else "IDENT"
        if self.current.kind == expected_kind and self.current.text == text:
            self.advance()
            return True
        return False

    def expect(self, text: str):
        if not self.accept(text):
            token = self.current
            raise ParseError(f"Expected {text!r}", self.source, token.start, token.end)

    def identifier(self) -> str:
        token = self.current
        if token.kind != "IDENT":
            raise ParseError("Expected identifier", self.source, token.start, token.end)
        self.advance()
        return token.text

    def type_name(self) -> TypeName:
        token = self.current
        name = self.identifier()
        return self._mark(TypeName(name), token.start, self.last.end)

    def separators(self):
        while (self.current.kind == "NEWLINE"
               or (self.current.kind == "SYMBOL" and self.current.text == ";")):
            self.advance()

    def parse(self) -> Program:
        start = self.current.start
        functions = []
        self.separators()
        if self.current.kind != "EOF":
            start = self.current.start
        while self.current.kind != "EOF":
            try:
                functions.append(self.function())
            except ParseError as exc:
                if not self.recover:
                    raise
                self.errors.append(exc)
                failed_line = self.current.line
                while self.current.kind != "EOF":
                    if (self.current.kind == "IDENT" and self.current.text == "fn"
                            and self.current.column == 1
                            and self.current.line > failed_line):
                        break
                    self.advance()
                self.separators()
            self.separators()
        if not functions:
            if self.recover and self.errors:
                raise self.errors[0]
            raise ParseError("Program must declare at least one function", self.source, start, start)
        names = [fn.name for fn in functions]
        if len(names) != len(set(names)):
            raise ParseError("Duplicate function declaration", self.source, start, len(self.source))
        return self._mark(Program(tuple(functions)), start, len(self.source))

    def function(self) -> Function:
        start = self.current.start
        if self.identifier() != "fn":
            token = self.tokens[self.index - 1]
            raise ParseError("Expected function declaration keyword 'fn'", self.source, token.start, token.end)
        name = self.identifier()
        self.expect("(")
        params = []
        if not self.accept(")"):
            while True:
                param_start = self.tokens[self.index - 1].start
                param_name = self.identifier()
                self.expect(":")
                param_type = self.type_name()
                params.append(self._mark(Parameter(param_name, param_type),
                                         param_start, self.last.end))
                if self.accept(")"):
                    break
                self.expect(",")
        self.expect("->")
        result_type = self.type_name()
        body = self.block()
        if not body.statements or not _definitely_returns(body.statements):
            raise ParseError(f"Function {name!r} must end with a return on every path", self.source, start, self.last.end)
        return self._mark(Function(name, tuple(params), result_type, body.statements),
                          start, self.last.end)

    def block(self) -> Block:
        opening = self.current
        self.expect("{")
        statements = []
        self.separators()
        while not self.accept("}"):
            if self.current.kind == "EOF":
                raise ParseError("Unclosed block: expected '}'", self.source, self.current.start, self.current.end)
            try:
                statements.append(self.statement())
            except ParseError as exc:
                if not self.recover:
                    raise
                self.errors.append(exc)
                failed_index = self.index
                while (self.current.kind != "EOF"
                       and not (self.current.kind == "SYMBOL" and self.current.text == "}")):
                    if self.current.kind == "NEWLINE":
                        self.advance()
                        break
                    self.advance()
                if self.index == failed_index and self.current.kind != "EOF":
                    self.advance()
            self.separators()
        return self._mark(Block(tuple(statements)), opening.start, self.last.end)

    def statement(self):
        start = self.current.start
        if self.accept("let"):
            var_name = self.identifier()
            self.expect(":")
            var_type = self.type_name()
            self.expect("=")
            value = self.expression()
            return self._mark(Let(var_name, var_type, value), start, self.last.end)
        if (self.current.kind == "IDENT"
                and self.tokens[self.index + 1].kind == "SYMBOL"
                and self.tokens[self.index + 1].text == "="):
            name = self.advance().text
            self.expect("=")
            value = self.expression()
            return self._mark(Assign(name, value), start, self.last.end)
        if self.accept("return"):
            value = self.expression()
            return self._mark(Return(value), start, self.last.end)
        if self.accept("while"):
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            body = self.block()
            return self._mark(WhileStatement(condition, body), start, self.last.end)
        if self.accept("for"):
            self.expect("(")
            initializer_start = self.current.start
            if self.accept("let"):
                init_name = self.identifier()
                self.expect(":")
                init_type = self.type_name()
                self.expect("=")
                init_value = self.expression()
                initializer = self._mark(
                    Let(init_name, init_type, init_value),
                    initializer_start, self.last.end,
                )
            else:
                init_name = self.identifier()
                self.expect("=")
                init_value = self.expression()
                initializer = self._mark(
                    Assign(init_name, init_value),
                    initializer_start, self.last.end,
                )
            self.expect(";")
            condition = self.expression()
            self.expect(";")
            update_start = self.current.start
            update_name = self.identifier()
            self.expect("=")
            update_value = self.expression()
            update = self._mark(Assign(update_name, update_value), update_start, self.last.end)
            self.expect(")")
            body = self.block()
            return self._mark(ForStatement(initializer, condition, update, body), start, self.last.end)
        if self.accept("if"):
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            then_block = self.block()
            self.separators()
            if not self.accept("else"):
                token = self.current
                raise ParseError("Expected 'else'", self.source, token.start, token.end)
            else_block = self.block()
            return self._mark(IfStatement(condition, then_block, else_block),
                              start, self.last.end)
        token = self.current
        raise ParseError("Expected let, assignment, return, if, while, for, or }", self.source, token.start, token.end)

    _PRECEDENCE = {"==": 1, "!=": 1, "<": 1, "<=": 1, ">": 1, ">=": 1,
                   "+": 2, "-": 2, "*": 3, "/": 3, "%": 3}

    def expression(self, minimum=0):
        start = self.current.start
        left = self.prefix()
        while (self.current.kind == "SYMBOL"
               and self.current.text in self._PRECEDENCE
               and self._PRECEDENCE[self.current.text] >= minimum):
            operator = self.advance().text
            precedence = self._PRECEDENCE[operator]
            right = self.expression(precedence + 1)
            left = self._mark(Binary(operator, left, right), start, self.last.end)
        return self._mark(left, start, self.last.end)

    def prefix(self):
        if self.current.kind == "SYMBOL" and self.current.text in ("-", "+"):
            token = self.advance()
            operand = self.expression(4)
            return self._mark(Unary(token.text, operand), token.start, self.last.end)
        if self.accept("("):
            opening = self.tokens[self.index - 1]
            value = self.expression()
            self.expect(")")
            return self._mark(value, opening.start, self.last.end)
        token = self.current
        if token.kind == "STRING":
            self.advance()
            value = StringLiteral(token.text)
        elif token.kind == "INT":
            self.advance()
            if len(token.text) > MAX_INTEGER_DIGITS:
                raise ParseError(f"Integer literal exceeds {MAX_INTEGER_DIGITS} digits", self.source, token.start, token.end)
            value = IntLiteral(int(token.text))
        elif token.kind == "IDENT" and token.text in ("true", "false"):
            self.advance()
            value = BoolLiteral(token.text == "true")
        elif token.kind == "IDENT":
            name = self.advance().text
            if self.accept("("):
                args = []
                if not self.accept(")"):
                    while True:
                        args.append(self.expression())
                        if self.accept(")"):
                            break
                        self.expect(",")
                value = Call(name, tuple(args))
            else:
                value = Name(name)
        else:
            raise ParseError("Expected expression", self.source, token.start, token.end)
        return self._mark(value, token.start, self.last.end)


def parse_v2(source: str) -> Program:
    return Parser(source).parse()


def _definitely_returns(statements):
    for statement in statements:
        if isinstance(statement, Return):
            return True
        if (isinstance(statement, IfStatement)
                and _definitely_returns(statement.then_block.statements)
                and _definitely_returns(statement.else_block.statements)):
            return True
    return False



def parse_v2_recovering(source: str):
    """Return a partial AST plus independent syntax errors without changing parse_v2."""
    parser = Parser(source, recover=True)
    program = parser.parse()
    return program, tuple(parser.errors)
