"""CFG structural verifier backed by the shared ATOM typed abstract interpreter.

The v2.0 CFG contract is acyclic. Cyclic control flow is rejected explicitly;
loop support requires a separately specified fixed-point/convergence contract.
"""
from collections import deque
from dataclasses import dataclass

from .ir_v2 import Instruction
from .typed_state_v2 import (
    INT_MIN, INT_MAX, MAX_OPERAND_STACK_DEPTH, TYPES,
    TypedStateError, transfer_instruction,
)


class CFGValidationError(ValueError):
    pass


@dataclass(frozen=True)
class BasicBlock:
    block_id: int
    instructions: tuple
    terminator: object


@dataclass(frozen=True)
class CFGFunction:
    name: str
    parameter_types: tuple[str, ...]
    return_type: str
    local_types: tuple[str, ...]
    entry_block: int
    blocks: tuple[BasicBlock, ...]


@dataclass(frozen=True)
class CFGProgram:
    version: int
    functions: tuple[CFGFunction, ...]
    entry: str


_NO_OPERAND = {
    "NEG", "POS", "ADD", "SUB", "MUL", "DIV", "MOD",
    "EQ", "NE", "LT", "LE", "GT", "GE",
}


def _fail(message):
    raise CFGValidationError(message)


def _successors(block):
    term = block.terminator
    if type(term) is not Instruction or type(term.opcode) is not str:
        _fail("Malformed CFG terminator record")
    if term.opcode == "JUMP":
        if type(term.operand) is not int:
            _fail("JUMP target must be an integer block id")
        return (term.operand,)
    if term.opcode == "BRANCH":
        if (type(term.operand) is not tuple or len(term.operand) != 2
                or any(type(x) is not int for x in term.operand)):
            _fail("BRANCH operand must be (true_block, false_block)")
        if term.operand[0] == term.operand[1]:
            _fail("BRANCH targets must be distinct")
        return term.operand
    if term.opcode == "RETURN":
        if term.operand is not None:
            _fail("RETURN has no operand")
        return ()
    _fail(f"Invalid terminator {term.opcode!r}")


def _topological_order(blocks, successors, entry):
    indegree = {bid: 0 for bid in blocks}
    for targets in successors.values():
        for target in targets:
            indegree[target] += 1
    ready = deque(sorted(bid for bid, degree in indegree.items() if degree == 0))
    order = []
    while ready:
        bid = ready.popleft()
        order.append(bid)
        for target in successors[bid]:
            indegree[target] -= 1
            if indegree[target] == 0:
                ready.append(target)
    if len(order) != len(blocks):
        _fail("CFG cycle detected; cyclic control flow is unsupported by the v2.0 verifier")
    if not order or order[0] != entry:
        _fail("Entry block must be the unique source block")
    return order


def _pop(stack, expected, where):
    if not stack:
        _fail(f"Stack underflow at {where}")
    actual = stack.pop()
    if actual != expected:
        _fail(f"Expected {expected} on stack at {where}, got {actual}")


def _transfer(ins, stack, initialized, fn, signatures, where):
    if type(ins) is not Instruction or type(ins.opcode) is not str:
        _fail(f"Malformed instruction record at {where}")
    op, operand = ins.opcode, ins.operand
    if op in ("JUMP", "BRANCH", "RETURN"):
        _fail(f"Terminator inside instruction list at {where}")
    if op in _NO_OPERAND and operand is not None:
        _fail(f"Unexpected operand for {op} at {where}")
    try:
        transfer_instruction(
            op, operand, stack, initialized, fn.local_types, signatures, where
        )
    except TypedStateError as exc:
        _fail(str(exc))


def verify_cfg(program):
    """Validate CFG structure and exact typed-state agreement at every join."""
    if (type(program) is not CFGProgram or type(program.version) is not int
            or program.version != 2):
        _fail("Expected CFGProgram version 2")
    if (type(program.functions) is not tuple or not program.functions
            or type(program.entry) is not str or not program.entry):
        _fail("Malformed CFG program record")

    names = []
    for fn in program.functions:
        if type(fn) is not CFGFunction:
            _fail("Malformed CFG function record")
        if (type(fn.name) is not str or not fn.name
                or type(fn.parameter_types) is not tuple
                or type(fn.local_types) is not tuple
                or type(fn.blocks) is not tuple
                or type(fn.entry_block) is not int):
            _fail("Malformed CFG function fields")
        if type(fn.return_type) is not str or fn.return_type not in TYPES:
            _fail(f"Invalid return type in {fn.name}")
        if any(type(t) is not str or t not in TYPES
               for t in fn.parameter_types + fn.local_types):
            _fail(f"Unknown parameter/local type in {fn.name}")
        if len(fn.local_types) < len(fn.parameter_types):
            _fail(f"Missing parameter locals in {fn.name}")
        if tuple(fn.local_types[:len(fn.parameter_types)]) != tuple(fn.parameter_types):
            _fail(f"Parameter/local type mismatch in {fn.name}")
        if not fn.blocks:
            _fail(f"Function {fn.name} has no basic blocks")
        names.append(fn.name)

    if len(names) != len(set(names)) or program.entry not in names:
        _fail("Duplicate functions or missing entry function")
    signatures = {
        fn.name: (tuple(fn.parameter_types), fn.return_type)
        for fn in program.functions
    }

    for fn in program.functions:
        blocks = {}
        for block in fn.blocks:
            if type(block) is not BasicBlock:
                _fail(f"Malformed basic block in {fn.name}")
            if (type(block.block_id) is not int or block.block_id < 0
                    or type(block.instructions) is not tuple):
                _fail(f"Malformed block fields in {fn.name}")
            if block.block_id in blocks:
                _fail(f"Duplicate block id {block.block_id} in {fn.name}")
            blocks[block.block_id] = block
        if fn.entry_block not in blocks:
            _fail(f"Missing entry block in {fn.name}")

        successors = {}
        predecessors = {bid: [] for bid in blocks}
        for bid, block in blocks.items():
            for index, ins in enumerate(block.instructions):
                _transfer_shape_only(ins, f"{fn.name}:{bid}:{index}")
            targets = _successors(block)
            successors[bid] = targets
            for target in targets:
                if target not in blocks:
                    _fail(f"Missing target block {target} in {fn.name}")
                predecessors[target].append(bid)

        reachable = set()
        pending = [fn.entry_block]
        while pending:
            bid = pending.pop()
            if bid in reachable:
                continue
            reachable.add(bid)
            pending.extend(successors[bid])
        if reachable != set(blocks):
            _fail(f"Unreachable block in {fn.name}")
        if predecessors[fn.entry_block]:
            _fail(f"Entry block has predecessors in {fn.name}")
        order = _topological_order(blocks, successors, fn.entry_block)

        # One canonical abstract state: (operand stack types, initialized locals).
        incoming = {
            fn.entry_block: ((), frozenset(range(len(fn.parameter_types))))
        }
        for bid in order:
            if bid not in incoming:
                _fail(f"Missing incoming state for block {bid}")
            stack_in, init_in = incoming[bid]
            stack, initialized = list(stack_in), set(init_in)
            block = blocks[bid]
            for index, ins in enumerate(block.instructions):
                _transfer(ins, stack, initialized, fn, signatures,
                          f"{fn.name}:{bid}:{index}")
            term = block.terminator
            if term.opcode == "BRANCH":
                _pop(stack, "Bool", f"{fn.name}:{bid}:BRANCH")
            elif term.opcode == "RETURN":
                if len(stack) != 1 or stack[0] != fn.return_type:
                    _fail(f"RETURN stack/result mismatch in {fn.name}:{bid}")
                stack.clear()
            if len(stack) > MAX_OPERAND_STACK_DEPTH:
                _fail(
                    f"Maximum operand stack depth {MAX_OPERAND_STACK_DEPTH} "
                    f"exceeded at {fn.name}:{bid}"
                )
            state = (tuple(stack), frozenset(initialized))
            for target in successors[bid]:
                previous = incoming.get(target)
                if previous is None:
                    incoming[target] = state
                elif previous != state:
                    _fail(f"Incompatible stack/local state at join {fn.name}:{target}")

        if any(blocks[bid].terminator.opcode != "RETURN" and not successors[bid]
               for bid in blocks):
            _fail(f"Reachable path does not return in {fn.name}")
    return True


def _transfer_shape_only(ins, where):
    if type(ins) is not Instruction or type(ins.opcode) is not str:
        _fail(f"Malformed instruction record at {where}")
    if ins.opcode in ("JUMP", "BRANCH", "RETURN"):
        _fail(f"Terminator inside instruction list at {where}")
    if ins.opcode in _NO_OPERAND and ins.operand is not None:
        _fail(f"Unexpected operand for {ins.opcode} at {where}")
