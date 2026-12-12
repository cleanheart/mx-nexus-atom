"""Independent source-tree evaluator: only the parser/AST is shared."""
from collections import Counter
from dataclasses import dataclass
import operator

from mx.ast_v2 import (Assign, Binary, BoolLiteral, Call, ForStatement,
                       IfStatement, IntLiteral, Let, Name, Return,
                       StringLiteral, Unary, WhileStatement)
from research.p0_011_native.frontend import BreakStmt, ContinueStmt, parse


@dataclass(frozen=True)
class Result:
    value: object
    counts: dict


def evaluate(source, entry="main", args=(), *, limit=1_000):
    declarations = {fn.name: fn for fn in parse(source).functions}
    counts = Counter()
    remaining = limit

    def step():
        nonlocal remaining
        remaining -= 1
        if remaining < 0:
            raise ValueError("oracle fixture exceeded step guard")

    def location(env, name):
        for scope in reversed(env):
            if name in scope:
                return scope
        raise ValueError(f"oracle missing local {name}")

    def expression(node, env):
        if isinstance(node, (BoolLiteral, IntLiteral, StringLiteral)):
            return node.value
        if isinstance(node, Name):
            return location(env, node.identifier)[node.identifier]
        if isinstance(node, Call):
            return invoke(node.function, tuple(expression(a, env) for a in node.arguments))
        if isinstance(node, Unary):
            return {"+": operator.pos, "-": operator.neg}[node.operator](expression(node.operand, env))
        if isinstance(node, Binary):
            left, right = expression(node.left, env), expression(node.right, env)
            if node.operator in ("/", "%"):
                q = abs(left) // abs(right)
                if (left < 0) != (right < 0):
                    q = -q
                return q if node.operator == "/" else left - right * q
            ops = {"+": operator.add, "-": operator.sub, "*": operator.mul,
                   "<": operator.lt, "<=": operator.le, ">": operator.gt,
                   ">=": operator.ge, "==": operator.eq, "!=": operator.ne}
            return ops[node.operator](left, right)
        raise AssertionError(type(node))

    def sequence(nodes, env):
        for node in nodes:
            step()
            if isinstance(node, Let):
                env[-1][node.name] = expression(node.value, env)
            elif isinstance(node, Assign):
                location(env, node.name)[node.name] = expression(node.value, env)
            elif isinstance(node, Return):
                return "return", expression(node.value, env)
            elif isinstance(node, BreakStmt):
                return "break", None
            elif isinstance(node, ContinueStmt):
                return "continue", None
            elif isinstance(node, IfStatement):
                arm = node.then_block if expression(node.condition, env) else node.else_block
                control = sequence(arm.statements, env + [{}])
                if control[0] != "fall":
                    return control
            elif isinstance(node, (WhileStatement, ForStatement)):
                counted = isinstance(node, ForStatement)
                label = "for" if counted else "while"
                loop_env = env + [{}] if counted else env
                if counted:
                    counts[label, "init"] += 1
                    assert sequence((node.initializer,), loop_env)[0] == "fall"
                while True:
                    step()
                    counts[label, "guard"] += 1
                    if not expression(node.condition, loop_env):
                        break
                    counts[label, "body"] += 1
                    control = sequence(node.body.statements, loop_env + [{}])
                    if control[0] == "return":
                        return control
                    if control[0] == "break":
                        break
                    # Normal fall and continue both reach counted updates.
                    if counted:
                        counts[label, "update"] += 1
                        assert sequence((node.update,), loop_env)[0] == "fall"
            else:
                raise AssertionError(type(node))
        return "fall", None

    def invoke(name, arguments):
        fn = declarations[name]
        if len(arguments) != len(fn.parameters):
            raise ValueError("oracle arity")
        control, value = sequence(fn.body, [dict(zip((p.name for p in fn.parameters), arguments))])
        if control != "return":
            raise ValueError(f"oracle function fell through: {name}")
        return value

    value = invoke(entry, args)
    return Result(value, dict(counts))
