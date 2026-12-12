"""Independent verification of every mandatory P0-011 fixture family."""
from collections import Counter
from collections.abc import Mapping
from contextlib import contextmanager
from dataclasses import fields, is_dataclass, replace
import json
import os
import unittest

from mx.ast_v2 import StringLiteral
from mx.diagnostics_v2 import DiagnosticError
from research.p0_011_native.frontend import FrontendError, bind, parse
from research.p0_011_native.flow import (Block, Expression as E, FlowError, Function, Operation as O,
                                        Terminator as T, compile_source, run, verify_function)
from research.p0_011_native.tests.oracle import evaluate


CONTINUE = """fn main() -> Int {
let i: Int = 90;
for (i = 0; i < 3; i = i + 1) { continue; };
return i
}"""
BREAK = CONTINUE.replace("continue;", "break;")
WHILE = """fn main() -> Int {
let i: Int = 0;
while (i < 3) { i = i + 1; continue; };
return i
}"""
NESTED = """fn main() -> Int {
let s: Int = 0;
for (let i: Int = 0; i < 2; i = i + 1) {
    for (let j: Int = 0; j < 3; j = j + 1) {
        let inner: Int = 1;
        s = s + inner;
        TRANSFER;
    };
    s = s + 10;
};
return s
}"""
RETURN = """fn main() -> Int {
let outer: Int = 5;
for (let i: Int = 0; i < 2; i = i + 1) {
    while (true) { let local: Int = 7; return local + outer; };
};
return 99
}"""
LIFETIME = """fn main() -> Int {
let outside: Int = 5;
for (let i: Int = 0; i < 3; i = i + 1) {
    let body_value: Int = i;
    outside = outside + body_value;
    if (i == 1) { break; } else { continue; };
};
return outside
}"""
ZERO = """fn main() -> Int {
let x: Int = 11;
for (let i: Int = 0; false; i = i + 1) { x = 99; continue; };
return x
}"""


def transfer_routes(fn, transfer):
    blocks = {b.id: b for b in fn.blocks}
    pairs = []
    for origin in fn.blocks:
        if origin.term.transfer != transfer:
            continue
        destination = blocks[origin.term.targets[0]]
        cleanup = []
        seen = set()
        while destination.role == "cleanup":
            if destination.id in seen:
                raise AssertionError("cycle in cleanup route")
            seen.add(destination.id)
            cleanup.extend(op.slot for op in destination.ops if op.kind == "KILL")
            destination = blocks[destination.term.targets[0]]
        pairs.append((origin, destination, cleanup))
    return pairs


def diamond():
    value = E("literal", "Int", 7)
    condition = E("literal", "Bool", True)
    blocks = (
        Block(0, "entry", None, (), T("BRANCH", (1, 2), condition)),
        Block(1, "left", None, (O("STORE", 0, value),), T("JUMP", (3,))),
        Block(2, "right", None, (), T("JUMP", (3,))),
        Block(3, "join", None, (), T("RETURN", (), value)),
    )
    return Function("main", (), "Int", ("Int",), blocks)


def primitive(value):
    if is_dataclass(value):
        return {f.name: primitive(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, Mapping):
        return {str(k): primitive(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [primitive(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return [primitive(v) for v in sorted(value, key=repr)]
    return value


class Acceptance(unittest.TestCase):
    def evidence(self, **record):
        if os.getenv("QA_EVIDENCE") == "1":
            print(json.dumps(primitive(dict(case=self._testMethodName, **record)),
                             ensure_ascii=False, sort_keys=True))

    @contextmanager
    def rejection(self, kind, expected, **fixture):
        with self.assertRaises(kind) as got:
            yield got
        error = got.exception
        self.evidence(**fixture, expected=expected, actual={
            "category": getattr(error, "category", type(error).__name__),
            "message": str(error), "span": getattr(error, "span", None)})

    def pair(self, source, expected, counts=None):
        program = compile_source(source)
        reference = evaluate(source)
        candidate = run(program)
        self.assertEqual(reference.value, expected)
        self.assertEqual(candidate.value, reference.value)
        if counts is not None:
            self.assertEqual(reference.counts, counts)
        actual_counts = Counter(tuple(event.role.split("."))
                                for event in candidate.trace if event.kind == "enter"
                                and event.role in ("for.init", "for.guard", "for.body", "for.update",
                                                   "while.guard", "while.body"))
        self.assertEqual(dict(actual_counts), reference.counts)
        function = program.functions[0]
        self.evidence(source=source, expected=expected, actual=candidate.value,
                      oracle=reference, observed_role_counts=actual_counts, symbolic_cfg=function,
                      initialization=verify_function(function), trace=candidate.trace)
        return function, candidate

    def edge(self, fn, transfer, role):
        routes = transfer_routes(fn, transfer)
        self.assertTrue(routes, f"no {transfer} on CFG")
        for origin, destination, kills in routes:
            with self.subTest(edge=(origin.id, destination.id)):
                self.assertEqual(destination.role, role)
                self.assertEqual(origin.term.loop_id, destination.loop_id)
                self.assertEqual(len(kills), len(set(kills)))
        return routes

    def test_01_for_continue_orders_update(self):
        fn, _ = self.pair(CONTINUE, 3, {
            ("for", "init"): 1, ("for", "guard"): 4,
            ("for", "body"): 3, ("for", "update"): 3})
        update = self.edge(fn, "continue", "for.update")[0][1]
        self.assertEqual(next(b for b in fn.blocks if b.id == update.term.targets[0]).role,
                         "for.guard")

    def test_02_first_break_bypasses_update(self):
        fn, _ = self.pair(BREAK, 0, {
            ("for", "init"): 1, ("for", "guard"): 1, ("for", "body"): 1})
        self.edge(fn, "break", "for.exit")
        self.assertFalse(any(b.role == "for.update" for b in fn.blocks))

    def test_03_while_continue_returns_to_guard(self):
        fn, _ = self.pair(WHILE, 3, {("while", "guard"): 4, ("while", "body"): 3})
        self.edge(fn, "continue", "while.guard")

    def test_04_nested_inner_break(self):
        fn, _ = self.pair(NESTED.replace("TRANSFER", "break"), 22)
        origin, target, cleanup = self.edge(fn, "break", "for.exit")[0]
        self.assertEqual(origin.term.loop_id, target.loop_id)
        self.assertTrue(cleanup)

    def test_05_nested_inner_continue(self):
        fn, _ = self.pair(NESTED.replace("TRANSFER", "continue"), 26)
        self.edge(fn, "continue", "for.update")

    def test_06_outer_scope_keeps_running_after_inner_break(self):
        s = NESTED.replace("TRANSFER", "break")
        self.pair(s, 22, {("for", "init"): 3, ("for", "guard"): 5,
                           ("for", "body"): 4, ("for", "update"): 2})

    def test_07_nested_return_bypasses_update(self):
        fn, result = self.pair(RETURN, 12,
                 {("for", "init"): 1, ("for", "guard"): 1, ("for", "body"): 1,
                  ("while", "guard"): 1, ("while", "body"): 1})
        visited = {e.block for e in result.trace if e.function == "main"}
        roles = {b.role for b in fn.blocks if b.id in visited}
        self.assertNotIn("for.update", roles)
        self.assertNotIn("for.exit", roles)
        # Return value is saved before cleanup; body, for-init, and function
        # locals are each killed exactly once on the return path.
        kills = Counter(e.slot for e in result.trace if e.kind.lower() == "kill")
        self.assertEqual(kills, Counter({0: 1, 1: 1, 2: 1}))

    def test_08_zero_trip_and_structural_false_edge(self):
        fn, result = self.pair(ZERO, 11, {("for", "init"): 1, ("for", "guard"): 1})
        guard = next(b for b in fn.blocks if b.role == "for.guard")
        self.assertEqual(len(guard.term.targets), 2)
        self.assertFalse(any(b.role == "for.body" and b.id in {e.block for e in result.trace}
                             for b in fn.blocks))
        # Actual zero-trip CFG's false edge reaches the exit without the body-only store.
        f = diamond()
        false_at_entry = replace(f.blocks[0], term=T("BRANCH", (1, 2), E("literal", "Bool", False)))
        joined_load = replace(f.blocks[-1], term=T("RETURN", (), E("local", "Int", 0)))
        zero_join = replace(f, blocks=(false_at_entry, *f.blocks[1:3], joined_load))
        with self.rejection(FlowError, "zero-trip join rejects body-only LOAD", symbolic_cfg=zero_join):
            verify_function(zero_join)

    def test_09_mixed_initialization_rejects_shared_load_and_kill(self):
        f = diamond()
        state = verify_function(f).incoming[3]
        self.assertEqual(set(state.must), set())
        self.assertEqual(set(state.may), {0})
        for operation in (O("KILL", 0), O("STORE", 0, E("local", "Int", 0))):
            mixed = replace(f, blocks=(*f.blocks[:3], replace(f.blocks[3], ops=(operation,))))
            with (self.subTest(operation=operation.kind),
                  self.rejection(FlowError, f"reject shared {operation.kind} on mixed join", symbolic_cfg=mixed)):
                verify_function(mixed)
        # Correct cleanup is confined to the initialized predecessor, before meeting.
        west = replace(f.blocks[1], ops=f.blocks[1].ops + (O("KILL", 0),))
        separate = replace(f, blocks=(f.blocks[0], west, *f.blocks[2:]))
        separate_state = verify_function(separate)
        self.assertEqual(set(separate_state.incoming[3].may), set())
        self.evidence(symbolic_cfg=separate, expected="edge-only KILL; join may-init empty",
                      actual=separate_state)

    def test_10_cleanup_on_transfer_once_and_before_join(self):
        fn, result = self.pair(LIFETIME, 6)
        routes = sum((transfer_routes(fn, t) for t in ("break", "continue")), [])
        self.assertEqual(len(routes), 2)
        self.assertFalse(any(b.role == "if.join" for b in fn.blocks))  # both arms abrupt
        for _, _, kills in routes:
            self.assertTrue(kills)
            self.assertEqual(len(kills), len(set(kills)))
        counts = Counter(e.slot for e in result.trace if e.kind.lower() == "kill")
        self.assertEqual(sorted(counts.values()), [1, 1, 2])  # function/for locals once, body local twice

    def test_11_valid_unreachable_subtree_not_bound(self):
        source = "fn main() -> Int { return 7; let a: Missing = unknown }"
        with self.rejection(FrontendError, "SRC_UNREACHABLE", source=source) as got:
            bind(source)
        self.assertEqual(got.exception.code, "SRC_UNREACHABLE")

    def test_12_malformed_dead_suffix_is_syntax_error(self):
        source = "fn main() -> Int { return 7; let a: Int = }"
        with self.rejection(DiagnosticError, "syntax", source=source) as got:
            bind(source)
        self.assertEqual(got.exception.category, "syntax")

    def test_13_quoted_transfers_are_string_literals(self):
        source = 'fn main() -> Int { if ("break" == "continue") { return 1 } else { return 2 } }'
        parsed = parse(source).functions[0].body[0].condition
        self.assertIsInstance(parsed.left, StringLiteral)
        self.assertIsInstance(parsed.right, StringLiteral)
        self.assertEqual((parsed.left.value, parsed.right.value), ("break", "continue"))
        self.pair(source, 2)
        self.pair("fn main() -> Int { let break: Int = 1; break = 7; return break }", 7)

    def test_14_unicode_and_crlf_diagnostic_span(self):
        for newline in ("\n", "\r\n"):
            source = newline.join(("fn main() -> Int {", "let λ: Int = 1;", "break;", "return λ", "}"))
            start = len(source[:source.index("break")].encode("utf-8"))
            with (self.subTest(newline=repr(newline)),
                  self.rejection(FrontendError, {"byte_span": [start, start+5], "line": 3, "column": 1},
                                 source=source) as got):
                bind(source)
            self.assertEqual(got.exception.code, "SRC_LOOP_CONTEXT")
            span = got.exception.span
            self.assertEqual((span.start_offset, span.end_offset), (start, start + 5))
            self.assertEqual((span.line, span.column), (3, 1))

    def test_15_for_initializer_lifetime_and_outer_preservation(self):
        self.pair(CONTINUE, 3)
        self.pair(LIFETIME, 6)
        escaped = LIFETIME.replace("return outside", "return i")
        with self.rejection(FrontendError, "SRC_SCOPE", source=escaped) as got:
            bind(escaped)
        self.assertEqual(got.exception.code, "SRC_SCOPE")

    def test_16_reproducible_cfg_and_function_boundary(self):
        source = NESTED.replace("TRANSFER", "continue")
        first, second = compile_source(source), compile_source(source)
        self.assertEqual(first, second)
        self.evidence(source=source, expected="identical symbolic CFG across parses", actual=first == second,
                      symbolic_cfg=first)
        bad = "fn helper() -> Int { break; return 0 }; " + CONTINUE
        with self.rejection(FrontendError, "SRC_LOOP_CONTEXT", source=bad) as got:
            bind(bad)
        self.assertEqual(got.exception.code, "SRC_LOOP_CONTEXT")

    def test_17_converged_header_invalidates_optimistic_load(self):
        lit = E("literal", "Int", 7)
        load = E("local", "Int", 0)
        blocks = (
            Block(0, "entry", None, (O("STORE", 0, lit),), T("JUMP", (1,))),
            Block(1, "header", None, (O("STORE", 1, load),),
                  T("BRANCH", (2, 3), E("literal", "Bool", True))),
            Block(2, "latch", None, (O("KILL", 0),), T("JUMP", (1,))),
            Block(3, "exit", None, (), T("RETURN", (), lit)),
        )
        fn = Function("main", (), "Int", ("Int", "Int"), blocks)
        with self.rejection(FlowError, "reject header LOAD after convergence", symbolic_cfg=fn):
            verify_function(fn)


if __name__ == "__main__":
    unittest.main()
