"""Recursive-descent declarations + Pratt expression parser for ATOM v0.2."""
from .lexer_v2 import lex_v2, LexError
from .ast_v2 import (
    Binary, BoolLiteral, Call, Function, IntLiteral, Let, Name, Parameter, Program,
    Return, TypeName, Unary, Block, IfStatement,
)


class ParseError(ValueError):
    pass


MAX_INTEGER_DIGITS = 128


class Parser:
    def __init__(self, source: str):
        try:
            self.tokens = lex_v2(source)
        except LexError:
            raise
        self.index = 0

    @property
    def current(self):
        return self.tokens[self.index]

    def advance(self):
        token = self.current
        if token.kind != "EOF":
            self.index += 1
        return token

    def accept(self, text: str) -> bool:
        if self.current.text == text:
            self.advance()
            return True
        return False

    def expect(self, text: str):
        if not self.accept(text):
            token = self.current
            raise ParseError(f"Expected {text!r} at line {token.line}, column {token.column}")

    def identifier(self) -> str:
        token = self.current
        if token.kind != "IDENT":
            raise ParseError(f"Expected identifier at line {token.line}, column {token.column}")
        self.advance()
        return token.text

    def type_name(self) -> TypeName:
        return TypeName(self.identifier())

    def separators(self):
        while self.current.kind == "NEWLINE" or self.current.text == ";":
            self.advance()

    def parse(self) -> Program:
        functions = []
        self.separators()
        while self.current.kind != "EOF":
            functions.append(self.function())
            self.separators()
        if not functions:
            raise ParseError("Program must declare at least one function")
        names = [fn.name for fn in functions]
        if len(names) != len(set(names)):
            raise ParseError("Duplicate function declaration")
        return Program(tuple(functions))

    def function(self) -> Function:
        if self.identifier() != "fn":
            token = self.tokens[self.index - 1]
            raise ParseError(f"Expected 'fn' at line {token.line}, column {token.column}")
        name = self.identifier()
        self.expect("(")
        params = []
        if not self.accept(")"):
            while True:
                param_name = self.identifier()
                self.expect(":")
                params.append(Parameter(param_name, self.type_name()))
                if self.accept(")"):
                    break
                self.expect(",")
        self.expect("->")
        result_type = self.type_name()
        body = self.block()
        if not body.statements or not _definitely_returns(body.statements):
            raise ParseError(f"Function {name!r} must end with a return on every path")
        return Function(name, tuple(params), result_type, body.statements)

    def block(self) -> Block:
        self.expect("{")
        statements = []
        self.separators()
        while not self.accept("}"):
            if self.current.kind == "EOF":
                raise ParseError("Unclosed block")
            statements.append(self.statement())
            self.separators()
        return Block(tuple(statements))

    def statement(self):
        if self.accept("let"):
            var_name = self.identifier()
            self.expect(":")
            var_type = self.type_name()
            self.expect("=")
            return Let(var_name, var_type, self.expression())
        if self.accept("return"):
            return Return(self.expression())
        if self.accept("if"):
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            then_block = self.block()
            self.separators()
            if not self.accept("else"):
                token = self.current
                raise ParseError(f"Expected 'else' at line {token.line}, column {token.column}")
            else_block = self.block()
            return IfStatement(condition, then_block, else_block)
        token = self.current
        raise ParseError(f"Expected let, return, if, or }} at line {token.line}, column {token.column}")

    _PRECEDENCE = {"==": 1, "!=": 1, "<": 1, "<=": 1, ">": 1, ">=": 1,
                   "+": 2, "-": 2, "*": 3, "/": 3, "%": 3}

    def expression(self, minimum=0):
        left = self.prefix()
        while self.current.text in self._PRECEDENCE and self._PRECEDENCE[self.current.text] >= minimum:
            operator = self.advance().text
            precedence = self._PRECEDENCE[operator]
            right = self.expression(precedence + 1)
            left = Binary(operator, left, right)
        return left

    def prefix(self):
        if self.current.text in ("-", "+"):
            operator = self.advance().text
            return Unary(operator, self.expression(4))
        if self.accept("("):
            value = self.expression()
            self.expect(")")
            return value
        token = self.current
        if token.kind == "INT":
            self.advance()
            if len(token.text) > MAX_INTEGER_DIGITS:
                raise ParseError(f"Integer literal exceeds {MAX_INTEGER_DIGITS} digits at line {token.line}, column {token.column}")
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
            raise ParseError(f"Expected expression at line {token.line}, column {token.column}")
        return value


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
