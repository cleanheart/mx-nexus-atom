"""Typed bootstrap IR; only the existing SUM_EVEN semantics are supported."""
from dataclasses import dataclass
from enum import Enum
from .native import MXProgram, MXError, parse

class Operation(Enum):
    SUM_EVEN = "SUM_EVEN"

class ValueType(Enum):
    INT = "Int"
    LIST_INT = "List<Int>"

class Judgment(Enum):
    PENDING = "موقوف"
    ACCEPTED = "مقبول"
    REJECTED = "مردود"

@dataclass(frozen=True)
class AtomIR:
    operation: Operation
    input_name: str
    input_type: ValueType
    result_type: ValueType
    reference: str
    claimed_judgment: Judgment

def lower(program: MXProgram) -> AtomIR:
    if type(program) is not MXProgram or parse(program.source) != program:
        raise MXError("Program must match validated source")
    return AtomIR(Operation.SUM_EVEN, program.input_name, ValueType.LIST_INT,
                  ValueType.INT, program.reference, Judgment(program.status))
