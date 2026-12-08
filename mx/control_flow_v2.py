"""Structured CFG and typed stack-state verifier for ATOM v0.2/v2.

This module is additive: it does not alter the legacy linear IR or MXBC v1.
"""
from collections import deque
from dataclasses import dataclass

from .runtime_v2 import INT_MIN, INT_MAX
from .ir_v2 import Instruction
from .opcodes_v2 import MAX_OPERAND_STACK_DEPTH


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


def _fail(message):
    raise CFGValidationError(message)


def _successors(block):
    term = block.terminator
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


def _reachable_blocks(successors, entry):
    reachable = set()
    pending = [entry]
    while pending:
        bid = pending.pop()
        if bid in reachable:
            continue
        reachable.add(bid)
        pending.extend(successors[bid])
    return reachable


def _pop(stack, expected, where):
    if not stack:
        _fail(f"Stack underflow at {where}")
    actual = stack.pop()
    if actual != expected:
        _fail(f"Expected {expected} on stack at {where}, got {actual}")


def _transfer(ins, stack, initialized, fn, signatures, where, *, strict=True):
    op, arg = ins.opcode, ins.operand
    binary_int = {"ADD", "SUB", "MUL", "DIV", "MOD"}
    comparisons = {"EQ", "NE", "LT", "LE", "GT", "GE"}
    if op == "CONST_INT":
        if type(arg) is not int or not INT_MIN <= arg <= INT_MAX:
            _fail(f"Invalid Int constant at {where}")
        stack.append("Int")
    elif op == "CONST_BOOL":
        if type(arg) is not bool:
            _fail(f"Invalid Bool constant at {where}")
        stack.append("Bool")
    elif op in ("LOAD_LOCAL", "STORE_LOCAL"):
        if type(arg) is not int or not 0 <= arg < len(fn.local_types):
            _fail(f"Invalid local slot at {where}")
        expected = fn.local_types[arg]
        if op == "LOAD_LOCAL":
            if strict and arg not in initialized:
                _fail(f"Read of uninitialized local at {where}")
            stack.append(expected)
        else:
            _pop(stack, expected, where)
            initialized.add(arg)
    elif op in ("NEG", "POS"):
        if arg is not None:
            _fail(f"Unexpected operand for {op} at {where}")
        _pop(stack, "Int", where)
        stack.append("Int")
    elif op in binary_int or op in comparisons:
        if arg is not None:
            _fail(f"Unexpected operand for {op} at {where}")
        if op in ("EQ", "NE"):
            if len(stack) < 2:
                _fail(f"Stack underflow at {where}")
            right = stack.pop()
            left = stack.pop()
            if left != right or left not in ("Int", "Bool"):
                _fail(f"Equality operands must have the same type (Int or Bool) at {where}")
        else:
            _pop(stack, "Int", where)
            _pop(stack, "Int", where)
        stack.append("Bool" if op in comparisons else "Int")
    elif op == "KILL_LOCAL":
        if type(arg) is not int or not 0 <= arg < len(fn.local_types):
            _fail(f"Invalid local slot at {where}")
        if strict and arg not in initialized:
            _fail(f"Kill of uninitialized local at {where}")
        initialized.discard(arg)
    elif op == "CALL":
        if (type(arg) is not tuple or len(arg) != 2
                or type(arg[0]) is not str or type(arg[1]) is not int):
            _fail(f"Malformed CALL at {where}")
        target, argc = arg
        if target not in signatures or argc != len(signatures[target][0]):
            _fail(f"Invalid CALL target/arity at {where}")
        params, result = signatures[target]
        for expected in reversed(params):
            _pop(stack, expected, where)
        stack.append(result)
    else:
        _fail(f"Unknown non-terminator opcode {op!r} at {where}")


def verify_cfg(program):
    """Validate structure and prove exact abstract-state agreement at every join."""
    if type(program) is not CFGProgram or type(program.version) is not int or program.version != 2:
        _fail("Expected CFGProgram version 2")
    if type(program.functions) is not tuple or not program.functions:
        _fail("Functions must be a non-empty tuple")
    for fn in program.functions:
        if type(fn) is not CFGFunction:
            _fail("Malformed function record")
        if (type(fn.name) is not str or not fn.name
                or type(fn.parameter_types) is not tuple
                or type(fn.local_types) is not tuple
                or type(fn.blocks) is not tuple
                or type(fn.entry_block) is not int):
            _fail("Malformed function fields")
    names = [fn.name for fn in program.functions]
    if not names or len(names) != len(set(names)) or program.entry not in names:
        _fail("Duplicate functions or missing entry function")
    signatures = {fn.name: (fn.parameter_types, fn.return_type) for fn in program.functions}

    for fn in program.functions:
        if fn.return_type not in ("Int", "Bool"):
            _fail(f"Invalid return type in {fn.name}")
        if any(t not in ("Int", "Bool") for t in fn.parameter_types):
            _fail(f"Invalid parameter type in {fn.name}")
        if len(fn.local_types) < len(fn.parameter_types):
            _fail(f"Missing parameter locals in {fn.name}")
        if tuple(fn.local_types[:len(fn.parameter_types)]) != tuple(fn.parameter_types):
            _fail(f"Parameter/local type mismatch in {fn.name}")
        if any(t not in ("Int", "Bool") for t in fn.local_types):
            _fail(f"Unknown local type in {fn.name}")
        for block in fn.blocks:
            if (type(block) is not BasicBlock or type(block.block_id) is not int
                    or block.block_id < 0 or type(block.instructions) is not tuple
                    or type(block.terminator) is not Instruction):
                _fail(f"Malformed block record in {fn.name}")
            if any(type(ins) is not Instruction or type(ins.opcode) is not str or not ins.opcode
                   for ins in block.instructions):
                _fail(f"Malformed instruction record in {fn.name}:{block.block_id}")
            if type(block.terminator.opcode) is not str or not block.terminator.opcode:
                _fail(f"Malformed terminator record in {fn.name}:{block.block_id}")
        blocks = {b.block_id: b for b in fn.blocks}
        if len(blocks) != len(fn.blocks) or fn.entry_block not in blocks:
            _fail(f"Duplicate block or missing entry in {fn.name}")
        successors = {}
        predecessors = {bid: [] for bid in blocks}
        for bid, block in blocks.items():
            if type(bid) is not int or bid < 0 or type(block.instructions) is not tuple:
                _fail(f"Malformed block {bid!r}")
            for ins in block.instructions:
                if ins.opcode in ("JUMP", "BRANCH", "RETURN"):
                    _fail(f"Terminator inside instruction list in block {bid}")
            targets = _successors(block)
            successors[bid] = targets
            for target in targets:
                if target not in blocks:
                    _fail(f"Missing target block {target} in {fn.name}")
                predecessors[target].append(bid)
        if predecessors[fn.entry_block]:
            _fail(f"Entry block has predecessors in {fn.name}")
        reachable = _reachable_blocks(successors, fn.entry_block)
        if reachable != set(blocks):
            _fail(f"Unreachable block in {fn.name}")
        if not any(blocks[bid].terminator.opcode == "RETURN" for bid in reachable):
            _fail(f"CFG has no reachable RETURN in {fn.name}")

        # Forward must-analysis: exact stack agreement plus intersection of
        # definitely-initialized locals at every join.
        incoming = {fn.entry_block: ((), frozenset(range(len(fn.parameter_types))))}
        queue = deque([fn.entry_block])
        queued = {fn.entry_block}
        while queue:
            bid = queue.popleft()
            queued.discard(bid)
            stack_in, init_in = incoming[bid]
            stack, initialized = list(stack_in), set(init_in)
            block = blocks[bid]
            for index, ins in enumerate(block.instructions):
                _transfer(ins, stack, initialized, fn, signatures,
                          f"{fn.name}:{bid}:{index}", strict=False)
                if len(stack) > MAX_OPERAND_STACK_DEPTH:
                    _fail(f"Operand stack limit exceeded at {fn.name}:{bid}:{index}")
            term = block.terminator
            if term.opcode == "BRANCH":
                _pop(stack, "Bool", f"{fn.name}:{bid}:BRANCH")
            out_state = (tuple(stack), frozenset(initialized))
            for target in successors[bid]:
                previous = incoming.get(target)
                if previous is None:
                    merged = out_state
                else:
                    if previous[0] != out_state[0]:
                        _fail(f"Incompatible operand stack state at join {fn.name}:{target}")
                    merged = (previous[0], previous[1].intersection(out_state[1]))
                if previous != merged:
                    incoming[target] = merged
                    if target not in queued:
                        queue.append(target)
                        queued.add(target)

        # Validate local reads/kills only after all predecessors and back-edges
        # have contributed to the fixed-point state.
        for bid in sorted(reachable):
            if bid not in incoming:
                _fail(f"Missing incoming state for block {bid}")
            stack_in, init_in = incoming[bid]
            stack, initialized = list(stack_in), set(init_in)
            block = blocks[bid]
            for index, ins in enumerate(block.instructions):
                _transfer(ins, stack, initialized, fn, signatures,
                          f"{fn.name}:{bid}:{index}", strict=True)
                if len(stack) > MAX_OPERAND_STACK_DEPTH:
                    _fail(f"Operand stack limit exceeded at {fn.name}:{bid}:{index}")
            term = block.terminator
            if term.opcode == "BRANCH":
                _pop(stack, "Bool", f"{fn.name}:{bid}:BRANCH")
            elif term.opcode == "RETURN":
                if len(stack) != 1 or stack[0] != fn.return_type:
                    _fail(f"RETURN stack/result mismatch in {fn.name}:{bid}")
            elif term.opcode != "JUMP":
                _fail(f"Invalid terminator {term.opcode!r} in {fn.name}:{bid}")
        if any(blocks[bid].terminator.opcode != "RETURN" and not successors[bid]
               for bid in blocks):
            _fail(f"Reachable path does not return in {fn.name}")
    return True
