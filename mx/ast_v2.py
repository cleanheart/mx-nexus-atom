"""Immutable abstract syntax tree for the experimental ATOM v0.2 core."""
from dataclasses import dataclass


@dataclass(frozen=True)
class TypeName:
    name: str


@dataclass(frozen=True)
class Parameter:
    name: str
    type_name: TypeName


@dataclass(frozen=True)
class IntLiteral:
    value: int


@dataclass(frozen=True)
class BoolLiteral:
    value: bool


@dataclass(frozen=True)
class Name:
    identifier: str


@dataclass(frozen=True)
class Unary:
    operator: str
    operand: object


@dataclass(frozen=True)
class Binary:
    operator: str
    left: object
    right: object


@dataclass(frozen=True)
class Call:
    function: str
    arguments: tuple[object, ...]


@dataclass(frozen=True)
class Let:
    name: str
    type_name: TypeName
    value: object


@dataclass(frozen=True)
class Return:
    value: object


@dataclass(frozen=True)
class Block:
    statements: tuple[object, ...]


@dataclass(frozen=True)
class IfStatement:
    condition: object
    then_block: Block
    else_block: Block


@dataclass(frozen=True)
class Function:
    name: str
    parameters: tuple[Parameter, ...]
    return_type: TypeName
    body: tuple[object, ...]


@dataclass(frozen=True)
class Program:
    functions: tuple[Function, ...]
