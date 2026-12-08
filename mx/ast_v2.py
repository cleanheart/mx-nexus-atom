"""Immutable abstract syntax tree for the experimental ATOM v0.2 core."""
from dataclasses import dataclass


@dataclass(frozen=True)
class SourceSpan:
    start_offset: int
    end_offset: int
    line: int
    column: int
    end_line: int
    end_column: int


@dataclass(frozen=True)
class TypeName:
    name: str
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Parameter:
    name: str
    type_name: TypeName
    span: SourceSpan | None = None


@dataclass(frozen=True)
class IntLiteral:
    value: int
    span: SourceSpan | None = None


@dataclass(frozen=True)
class BoolLiteral:
    value: bool
    span: SourceSpan | None = None


@dataclass(frozen=True)
class StringLiteral:
    value: str
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Name:
    identifier: str
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Unary:
    operator: str
    operand: object
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Binary:
    operator: str
    left: object
    right: object
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Call:
    function: str
    arguments: tuple[object, ...]
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Let:
    name: str
    type_name: TypeName
    value: object
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Assign:
    name: str
    value: object
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Return:
    value: object
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Block:
    statements: tuple[object, ...]
    span: SourceSpan | None = None


@dataclass(frozen=True)
class IfStatement:
    condition: object
    then_block: Block
    else_block: Block
    span: SourceSpan | None = None


@dataclass(frozen=True)
class WhileStatement:
    condition: object
    body: Block
    span: SourceSpan | None = None


@dataclass(frozen=True)
class ForStatement:
    initializer: object
    condition: object
    update: Assign
    body: Block
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Function:
    name: str
    parameters: tuple[Parameter, ...]
    return_type: TypeName
    body: tuple[object, ...]
    span: SourceSpan | None = None


@dataclass(frozen=True)
class Program:
    functions: tuple[Function, ...]
    span: SourceSpan | None = None
