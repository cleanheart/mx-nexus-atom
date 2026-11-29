"""Typed bootstrap IR; only the existing SUM_EVEN semantics are supported."""
from dataclasses import dataclass
from enum import Enum
from .native import MXProgram, MXError, parse, SAFE_IDENT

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

def validate(atom: AtomIR) -> None:
    """Validate structural IR invariants; this does not establish provenance."""
    if type(atom) is not AtomIR:
        raise MXError("Expected AtomIR")
    if (atom.operation is not Operation.SUM_EVEN
            or atom.input_type is not ValueType.LIST_INT
            or atom.result_type is not ValueType.INT
            or type(atom.claimed_judgment) is not Judgment):
        raise MXError("Unsupported or invalid atomic semantics")
    for name in (atom.input_name, atom.reference):
        if type(name) is not str or len(name) > 4096 or not SAFE_IDENT.fullmatch(name):
            raise MXError("Invalid IR identifier")

def lower(program: MXProgram) -> AtomIR:
    if type(program) is not MXProgram or parse(program.source) != program:
        raise MXError("Program must match validated source")
    return AtomIR(Operation.SUM_EVEN, program.input_name, ValueType.LIST_INT,
                  ValueType.INT, program.reference, Judgment(program.status))
