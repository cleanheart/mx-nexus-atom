"""Deterministic MXBC v1 virtual machine; no file, network, or process access."""
from dataclasses import dataclass

from .bytecode import decode, BytecodeError


MAX_ITEMS = 10_000
MAX_ABS_INT = 10**15
INSTRUCTION_BUDGET = 2


class RuntimeErrorMX(ValueError):
    """Invalid VM input or execution failure."""


@dataclass(frozen=True)
class VMResult:
    value: int
    selected: tuple[int, ...]
    instructions_executed: int


def run_bytecode(artifact: bytes, values: list[int]) -> VMResult:
    program = decode(artifact)
    if type(values) is not list or len(values) > MAX_ITEMS:
        raise RuntimeErrorMX("Input must be a bounded exact List<Int>")
    if any(type(value) is not int or abs(value) > MAX_ABS_INT for value in values):
        raise RuntimeErrorMX("Only bounded integers are supported; bool is forbidden")

    # The decoder admits exactly SUM_EVEN followed by HALT. No opcode can
    # request host I/O, import code, allocate arbitrary memory, or call a host.
    if len(program.instructions) != INSTRUCTION_BUDGET:
        raise RuntimeErrorMX("Instruction budget exceeded")
    selected = tuple(value for value in values if value % 2 == 0)
    return VMResult(sum(selected), selected, INSTRUCTION_BUDGET)
