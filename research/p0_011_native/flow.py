"""Isolated symbolic control-flow prototype. It has no bytecode interfaces."""
from collections import deque
from dataclasses import asdict, dataclass
from types import MappingProxyType
import json

from mx import ast_v2 as ast
from .frontend import BreakStmt, ContinueStmt, bind


class FlowError(ValueError):
    pass


@dataclass(frozen=True)
class Expression:
    kind: str
    type_name: str
    value: object = None
    operands: tuple = ()


@dataclass(frozen=True)
class Operation:
    kind: str
    slot: int
    expr: Expression | None = None


@dataclass(frozen=True)
class Terminator:
    kind: str
    targets: tuple = ()
    expr: Expression | None = None
    transfer: str | None = None
    loop_id: object = None


@dataclass(frozen=True)
class Block:
    id: int
    role: str
    loop_id: object
    ops: tuple
    term: Terminator


@dataclass(frozen=True)
class Function:
    name: str
    parameter_types: tuple
    return_type: str
    local_types: tuple
    blocks: tuple
    entry: int = 0


@dataclass(frozen=True)
class Program:
    functions: tuple


@dataclass(frozen=True)
class Fall:
    block: int
    exited: tuple = ()


@dataclass(frozen=True)
class Break:
    block: int
    loop_id: object
    exited: tuple = ()


@dataclass(frozen=True)
class Continue:
    block: int
    loop_id: object
    exited: tuple = ()


@dataclass(frozen=True)
class Return:
    block: int
    value: Expression
    exited: tuple = ()


@dataclass(frozen=True)
class InitState:
    must: frozenset
    may: frozenset

    def join(self, other):
        return InitState(self.must & other.must, self.may | other.may)


@dataclass(frozen=True)
class Analysis:
    incoming: object
    outgoing: object


UNSEEN = object()


def _slot(fn, slot):
    if type(slot) is not int or not 0 <= slot < len(fn.local_types):
        raise FlowError(f"invalid slot {slot}")
    return fn.local_types[slot]


def _check_expr(fn, expr, must):
    if not isinstance(expr, Expression):
        raise FlowError("missing typed expression")
    if expr.kind == 'local':
        if expr.type_name != _slot(fn, expr.value):
            raise FlowError(f"LOAD type mismatch for slot {expr.value}")
        if expr.value not in must:
            raise FlowError(f"LOAD of slot {expr.value} without definite initialization")
    for operand in expr.operands:
        _check_expr(fn, operand, must)


def _step(fn, op, state, strict):
    must, may = state.must, state.may
    expected = _slot(fn, op.slot)
    if op.kind == 'STORE':
        if strict:
            _check_expr(fn, op.expr, must)
            if op.expr.type_name != expected:
                raise FlowError(f"STORE type mismatch for slot {op.slot}")
        return InitState(must | {op.slot}, may | {op.slot})
    if op.kind not in ('KILL', 'EXIT_SCOPE'):
        raise FlowError(f"invalid operation {op.kind}")
    if strict and op.slot not in must and (op.kind == 'KILL' or op.slot in may):
        raise FlowError(f"{op.kind} of slot {op.slot} without definite initialization")
    return InitState(must - {op.slot}, may - {op.slot})


def _analyze(fn, *, internal=False):
    blocks = {block.id: block for block in fn.blocks}
    if len(blocks) != len(fn.blocks) or fn.entry not in blocks:
        raise FlowError("duplicate blocks or missing entry")
    if tuple(fn.local_types[:len(fn.parameter_types)]) != fn.parameter_types:
        raise FlowError("parameter slots disagree with local types")
    for block in fn.blocks:
        arity = {'JUMP': 1, 'BRANCH': 2, 'RETURN': 0}.get(block.term.kind)
        if arity != len(block.term.targets) or any(t not in blocks or t == fn.entry for t in block.term.targets):
            raise FlowError(f"invalid terminator targets in block {block.id}")
    seed = frozenset(range(len(fn.parameter_types)))
    incoming = {fn.entry: InitState(seed, seed)}
    outgoing = {}
    queue = deque([fn.entry])
    pending = {fn.entry}
    while queue:
        bid = queue.popleft()
        pending.remove(bid)
        state = incoming[bid]
        for op in blocks[bid].ops:
            state = _step(fn, op, state, False)
        if outgoing.get(bid, UNSEEN) == state:
            continue
        outgoing[bid] = state
        for target in blocks[bid].term.targets:
            old = incoming.get(target, UNSEEN)
            new = state if old is UNSEEN else old.join(state)
            if new != old:
                incoming[target] = new
                if target not in pending:
                    pending.add(target)
                    queue.append(target)
    if incoming.keys() != blocks.keys():
        raise FlowError("unreachable symbolic block")
    if not any(block.term.kind == 'RETURN' for block in fn.blocks):
        raise FlowError("no structurally reachable return")
    for block in fn.blocks:
        state = incoming[block.id]
        for op in block.ops:
            if op.kind == 'EXIT_SCOPE' and not internal:
                raise FlowError("unmaterialized scope exit")
            state = _step(fn, op, state, True)
        term = block.term
        if term.kind != 'JUMP':
            _check_expr(fn, term.expr, state.must)
            expected = 'Bool' if term.kind == 'BRANCH' else fn.return_type
            if term.expr.type_name != expected:
                raise FlowError(f"{term.kind} expects {expected}")
    return Analysis(MappingProxyType(incoming), MappingProxyType(outgoing))


def verify_function(fn):
    """Converge a must/may analysis before checking any LOAD or KILL."""
    return _analyze(fn)


from dataclasses import replace


class _Builder:
    def __init__(self, bound, fn):
        self.bound, self.fn = bound, fn
        self.blocks = []
        self.extra_local_types = []

    def new(self, role, loop_id=None):
        self.blocks.append([role, loop_id, [], None])
        return len(self.blocks) - 1

    def finish(self, bid, term):
        if self.blocks[bid][3] is not None:
            raise FlowError(f"duplicate terminator at block {bid}")
        self.blocks[bid][3] = term

    def expr(self, node):
        typ = self.bound.expr_types[id(node)]
        if isinstance(node, (ast.IntLiteral, ast.BoolLiteral, ast.StringLiteral)):
            return Expression('literal', typ, node.value)
        if isinstance(node, ast.Name):
            return Expression('local', typ, self.bound.bindings[id(node)].slot)
        if isinstance(node, ast.Unary):
            return Expression('unary', typ, node.operator, (self.expr(node.operand),))
        if isinstance(node, ast.Binary):
            return Expression('binary', typ, node.operator, (self.expr(node.left), self.expr(node.right)))
        if isinstance(node, ast.Call):
            return Expression('call', typ, node.function, tuple(map(self.expr, node.arguments)))
        raise FlowError(f"unsupported typed expression {type(node).__name__}")

    def store(self, bid, stmt):
        self.blocks[bid][2].append(Operation('STORE', self.bound.bindings[id(stmt)].slot, self.expr(stmt.value)))

    def slots(self, scope):
        return tuple(b.slot for b in reversed(self.bound.scope_bindings.get(id(scope), ())))

    def destination(self, target, exited, loop_id=None):
        if not exited:
            return target
        edge = self.new('cleanup', loop_id)
        self.blocks[edge][2].extend(Operation('EXIT_SCOPE', s) for s in exited)
        self.finish(edge, Terminator('JUMP', (target,)))
        return edge

    def route(self, outcome, target, loop_id=None):
        kind = 'break' if isinstance(outcome, Break) else 'continue' if isinstance(outcome, Continue) else None
        dest = self.destination(target, outcome.exited, loop_id)
        self.finish(outcome.block, Terminator('JUMP', (dest,), transfer=kind, loop_id=loop_id if kind else None))

    def seq(self, statements, bid):
        out = [Fall(bid)]
        for stmt in statements:
            nxt = []
            for f in out:
                if isinstance(f, Fall):
                    if f.exited:
                        raise FlowError("pending sequence cleanup")
                    nxt.extend(self.stmt(stmt, f.block))
                else:
                    nxt.append(f)
            out = nxt
        return out

    def region(self, scope, bid):
        slots = self.slots(scope)
        return [replace(f, exited=f.exited + slots) for f in self.seq(scope.statements, bid)]

    def stmt(self, stmt, bid):
        if isinstance(stmt, (ast.Let, ast.Assign)):
            self.store(bid, stmt)
            return [Fall(bid)]
        if isinstance(stmt, ast.Return):
            return [Return(bid, self.expr(stmt.value))]
        if isinstance(stmt, (BreakStmt, ContinueStmt)):
            outcome = Break if isinstance(stmt, BreakStmt) else Continue
            return [outcome(bid, self.bound.transfers[id(stmt)])]
        if isinstance(stmt, ast.IfStatement):
            yes, no = self.new('if.then'), self.new('if.else')
            self.finish(bid, Terminator('BRANCH', (yes, no), self.expr(stmt.condition)))
            outcomes = self.region(stmt.then_block, yes) + self.region(stmt.else_block, no)
            falls = [f for f in outcomes if isinstance(f, Fall)]
            abrupt = [f for f in outcomes if not isinstance(f, Fall)]
            if falls:
                join = self.new('if.join')
                for f in falls:
                    self.route(f, join)
                abrupt.append(Fall(join))
            return abrupt
        if isinstance(stmt, (ast.WhileStatement, ast.ForStatement)):
            return self.loop(stmt, bid)
        raise FlowError(f"unsupported statement {type(stmt).__name__}")

    def loop(self, stmt, bid):
        lid = self.bound.loops[id(stmt)]
        counted = isinstance(stmt, ast.ForStatement)
        kind = 'for' if counted else 'while'
        guard = self.new(kind + '.guard', lid)
        body = self.new(kind + '.body', lid)
        stop = self.new(kind + '.exit', lid)
        for_slots = self.slots(stmt) if counted else ()
        if counted:
            init = self.new('for.init', lid)
            self.finish(bid, Terminator('JUMP', (init,)))
            self.store(init, stmt.initializer)
            bid = init
        self.finish(bid, Terminator('JUMP', (guard,)))
        false_edge = self.destination(stop, for_slots, lid)
        self.finish(guard, Terminator('BRANCH', (body, false_edge), self.expr(stmt.condition)))
        normal, abrupt = [], []
        for f in self.region(stmt.body, body):
            if isinstance(f, Fall) or isinstance(f, Continue) and f.loop_id == lid:
                normal.append(f)
            elif isinstance(f, Break) and f.loop_id == lid:
                self.route(replace(f, exited=f.exited + for_slots), stop, lid)
            elif isinstance(f, Return):
                abrupt.append(replace(f, exited=f.exited + for_slots))
            else:
                abrupt.append(f)
        if normal:
            next_block = guard
            if counted:
                next_block = self.new('for.update', lid)
                self.store(next_block, stmt.update)
                self.finish(next_block, Terminator('JUMP', (guard,)))
            for f in normal:
                self.route(f, next_block, lid)
        return abrupt + [Fall(stop)]

    def build(self):
        fn = self.fn
        fid = self.bound.function_ids[id(fn)]
        locals_by_slot = {b.slot: b.type_name for b in self.bound.bindings.values() if b.function == fid}
        base_local_count = len(locals_by_slot)
        for f in self.seq(fn.body, self.new('entry')):
            if not isinstance(f, Return):
                raise FlowError("function has a non-returning structural exit")
            # Evaluate the return expression before destroying any lexical scope.
            # A hidden typed slot preserves the value across cleanup edges.
            exited = f.exited + self.slots(fn)
            return_slot = base_local_count + len(self.extra_local_types)
            self.extra_local_types.append(fn.return_type.name)
            self.blocks[f.block][2].append(Operation('STORE', return_slot, f.value))
            return_block = self.new('return')
            self.finish(return_block, Terminator(
                'RETURN', expr=Expression('local', fn.return_type.name, return_slot)))
            destination = self.destination(return_block, exited)
            self.finish(f.block, Terminator('JUMP', (destination,)))
        if any(term is None for _, _, _, term in self.blocks):
            raise FlowError("unterminated symbolic block")
        blocks = tuple(Block(i, role, lid, tuple(ops), term)
                       for i, (role, lid, ops, term) in enumerate(self.blocks))
        typed = Function(fn.name, tuple(p.type_name.name for p in fn.parameters), fn.return_type.name,
                         tuple(locals_by_slot[i] for i in range(base_local_count))
                         + tuple(self.extra_local_types), blocks)
        plan = _analyze(typed, internal=True)
        finalized = []
        for block in typed.blocks:
            state = plan.incoming[block.id]
            ops = []
            for op in block.ops:
                if op.kind != 'EXIT_SCOPE':
                    ops.append(op)
                elif op.slot in state.must:
                    ops.append(Operation('KILL', op.slot))
                state = _step(typed, op, state, True)
            finalized.append(replace(block, ops=tuple(ops)))
        result = replace(typed, blocks=tuple(finalized))
        verify_function(result)
        return result


def compile_source(source):
    """Parse, bind/type, construct and verify an immutable symbolic CFG."""
    bound = bind(source)
    return Program(tuple(_Builder(bound, fn).build() for fn in bound.ast.functions))


def export(program):
    """Deterministic text diagnostics, not an executable artifact."""
    return json.dumps(asdict(program), ensure_ascii=False, sort_keys=True)


@dataclass(frozen=True)
class Event:
    function: str
    block: int
    kind: str
    role: str
    loop_id: object = None
    slot: int | None = None
    target: int | None = None
    transfer: str | None = None


@dataclass(frozen=True)
class Result:
    value: object
    trace: tuple


def _value_type(value):
    return {int: 'Int', bool: 'Bool', str: 'String'}.get(type(value))


def _checked(value):
    if type(value) is int and not -(1 << 63) <= value < (1 << 63):
        raise FlowError("symbolic Int overflow")
    return value


def _binary(op, x, y):
    if op in ('/', '%'):
        if y == 0:
            raise FlowError("symbolic division by zero")
        q = (-1 if (x < 0) != (y < 0) else 1) * (abs(x) // abs(y))
        return _checked(q if op == '/' else x - q * y)
    actions = {'+': lambda: x+y, '-': lambda: x-y, '*': lambda: x*y,
               '==': lambda: x==y, '!=': lambda: x!=y, '<': lambda: x<y,
               '>': lambda: x>y, '<=': lambda: x<=y, '>=': lambda: x>=y}
    if op not in actions:
        raise FlowError(f"unsupported symbolic operator {op}")
    return _checked(actions[op]())


def run(program, entry='main', args=(), fuel=10000):
    """Evaluate verified symbolic CFG only, with a bounded research trace."""
    if type(fuel) is not int or fuel < 1:
        raise FlowError("symbolic fuel must be a positive integer")
    functions = {fn.name: fn for fn in program.functions}
    if len(functions) != len(program.functions):
        raise FlowError("duplicate symbolic function")
    for fn in program.functions:
        verify_function(fn)
    trace = []

    def debit():
        nonlocal fuel
        if not fuel:
            raise FlowError("symbolic fuel exhausted")
        fuel -= 1

    def call(name, values, depth):
        if depth > 64 or name not in functions:
            raise FlowError("symbolic call depth exceeded or unknown function")
        fn = functions[name]
        if tuple(map(_value_type, values)) != fn.parameter_types:
            raise FlowError(f"invalid arguments for {name}")
        cells = dict(enumerate(map(_checked, values)))
        blocks = {b.id: b for b in fn.blocks}

        def evaluate(expr):
            debit()
            if expr.kind == 'literal':
                return _checked(expr.value)
            if expr.kind == 'local':
                if expr.value not in cells:
                    raise FlowError(f"uninitialized symbolic slot {expr.value}")
                return cells[expr.value]
            operands = tuple(map(evaluate, expr.operands))
            if expr.kind == 'call':
                return call(expr.value, operands, depth + 1)
            if expr.kind == 'binary':
                return _binary(expr.value, *operands)
            if expr.kind == 'unary' and expr.value in ('+', '-'):
                return _checked(operands[0] if expr.value == '+' else -operands[0])
            raise FlowError(f"unsupported symbolic expression {expr.kind}")

        bid = fn.entry
        while True:
            block = blocks[bid]
            trace.append(Event(name, bid, 'enter', block.role, block.loop_id))
            for op in block.ops:
                debit()
                if op.kind == 'STORE':
                    cells[op.slot] = evaluate(op.expr)
                elif op.kind == 'KILL':
                    if op.slot not in cells:
                        raise FlowError(f"symbolic cleanup of uninitialized slot {op.slot}")
                    del cells[op.slot]
                trace.append(Event(name, bid, op.kind.lower(), block.role, block.loop_id, op.slot))
            debit()
            term = block.term
            if term.kind == 'RETURN':
                value = evaluate(term.expr)
                trace.append(Event(name, bid, 'return', block.role, block.loop_id))
                return value
            if term.kind == 'BRANCH':
                condition = evaluate(term.expr)
                if type(condition) is not bool:
                    raise FlowError("symbolic branch requires Bool")
                target = term.targets[0 if condition else 1]
            else:
                target = term.targets[0]
            trace.append(Event(name, bid, term.kind.lower(), block.role, term.loop_id or block.loop_id,
                               target=target, transfer=term.transfer))
            bid = target

    return Result(call(entry, tuple(args), 1), tuple(trace))
