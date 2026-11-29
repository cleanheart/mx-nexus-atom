"""MX-defined deterministic semantics for the first supported atomic operation.

This is a bootstrap implementation, not a general-purpose interpreter.
"""
from .ir import AtomIR, validate
from .native import MXError

MAX_ITEMS = 10000
MAX_ABS_INT = 10**15

def evaluate(atom: AtomIR, values: list[int]) -> tuple[int, tuple[int, ...]]:
    """Return (result, selected values); never trust unvalidated external input."""
    validate(atom)
    if type(values) is not list or len(values) > MAX_ITEMS:
        raise MXError("Input must be a bounded List<Int>")
    if any(type(value) is not int or abs(value) > MAX_ABS_INT for value in values):
        raise MXError("Only bounded integers are supported (bool forbidden)")
    selected = tuple(value for value in values if value % 2 == 0)
    return sum(selected), selected
