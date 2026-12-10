"""v0.8 production path regression.

These tests pin the v0.8 compiler entry point as the shipped path of the v0.8
branch:

* the entry rejects direct and indirect recursion before any artifact is
  emitted (the backend emitter is never reached for a rejected program),
* the entry and the direct SCC API follow one and the same acceptance policy,
* the entry executes on the unchanged MXBC v2 VM,
* the typed expression validator is compiled, executed and rejected through the
  v0.8 entry point instead of a helper-level compile call.
"""
import unittest
from pathlib import Path

import mx.semantic_core_v06 as core6
from mx.semantic_core_v06 import SemanticCoreV06Error
from mx.semantic_identity_v08 import (
    SemanticIdentityError, compile_source_v08, execute_source_v08,
)
from mx.graph_hardening_v08 import GraphValidationError, reject_recursive_graph
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
TYPED_EXPRESSION_SOURCE = (
    ROOT / "examples/self_hosting_v08/typed_expression_validator.atom"
).read_text(encoding="utf-8")

# (source, vertex count, call-graph edges, expected acceptance)
POLICY_TABLE = (
    ("fn main() -> Int { return 1 }", 1, (), True),
    ("fn add(x: Int) -> Int { return x + 1 } fn main() -> Int { return add(4) }",
     2, ((1, 0),), True),
    ("fn a(x: Int) -> Int { return b(x) } fn b(x: Int) -> Int { return c(x) } "
     "fn c(x: Int) -> Int { return x } fn main() -> Int { return a(1) }",
     4, ((3, 0), (0, 1), (1, 2)), True),
    ("fn recur(x: Int) -> Int { return recur(x) }", 1, ((0, 0),), False),
    ("fn left(x: Int) -> Int { return right(x) } "
     "fn right(x: Int) -> Int { return left(x) }", 2, ((0, 1), (1, 0)), False),
    ("fn a(x: Int) -> Int { return b(x) } fn b(x: Int) -> Int { return c(x) } "
     "fn c(x: Int) -> Int { return a(x) }", 3, ((0, 1), (1, 2), (2, 0)), False),
)


class _EmitterSpy:
    """Records every call to the artifact emitter of the v0.6 backend."""

    def __init__(self):
        self.calls = []
        self._original = core6.compile_source_v06

    def __enter__(self):
        original = self._original

        def spy(*args, **kwargs):
            self.calls.append(args[0] if args else None)
            return original(*args, **kwargs)

        core6.compile_source_v06 = spy
        return self

    def __exit__(self, *exc_info):
        core6.compile_source_v06 = self._original
        return False


class V08ProductionPathTests(unittest.TestCase):
    def test_entry_rejects_direct_and_indirect_recursion(self):
        for source, _, _, accepted in POLICY_TABLE:
            if accepted:
                continue
            with self.subTest(source=source):
                with self.assertRaises(SemanticIdentityError):
                    compile_source_v08(source, "en")

    def test_no_artifact_is_emitted_when_the_entry_rejects(self):
        for source in ("fn recur(x: Int) -> Int { return recur(x) }",
                       "fn left(x: Int) -> Int { return right(x) } "
                       "fn right(x: Int) -> Int { return left(x) }"):
            with self.subTest(source=source), _EmitterSpy() as spy:
                with self.assertRaises(SemanticIdentityError):
                    compile_source_v08(source, "en")
                self.assertEqual(spy.calls, [],
                                 "the backend emitter must not be reached for a rejected program")

    def test_entry_and_direct_scc_api_follow_the_same_policy(self):
        for source, vertex_count, edges, accepted in POLICY_TABLE:
            with self.subTest(source=source):
                if accepted:
                    self.assertTrue(reject_recursive_graph(vertex_count, edges))
                    build = compile_source_v08(source, "en")
                    self.assertEqual(build.core_build.verification, "MXBC_V2_VERIFIED")
                else:
                    with self.assertRaises(GraphValidationError):
                        reject_recursive_graph(vertex_count, edges)
                    with self.assertRaises(SemanticIdentityError):
                        compile_source_v08(source, "en")

    def test_entry_executes_on_the_unchanged_mxbc_v2_vm(self):
        build, result = execute_source_v08("fn main() -> Int { return 6 * 7 }")
        self.assertEqual(result["value"], 42)
        self.assertEqual(build.core_build.verification, "MXBC_V2_VERIFIED")
        self.assertEqual(build.recursion_policy, "REJECT_DIRECT_AND_INDIRECT_RECURSION_V08")

    def test_typed_expression_validator_runs_through_the_v08_entry(self):
        first = compile_source_v08(TYPED_EXPRESSION_SOURCE, "en", "validate_typed_expression")
        second = compile_source_v08(TYPED_EXPRESSION_SOURCE, "en", "validate_typed_expression")
        self.assertEqual(first.core_build.mxbc, second.core_build.mxbc)
        self.assertEqual(first.core_build.verification, "MXBC_V2_VERIFIED")
        cases = (
            ((1, 1, 1, 1), True),
            ((2, 1, 1, 2), True),
            ((2, 2, 2, 2), True),
            ((3, 1, 1, 2), True),
            ((1, 1, 2, 1), False),
            ((2, 1, 2, 2), False),
            ((3, 2, 2, 2), False),
            ((9, 1, 1, 1), False),
            ((1, 1, 1, 2), False),
        )
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertIs(run_mxbc_v2(first.core_build.mxbc, args=args)["value"], expected)

    def test_invalid_expression_and_type_mismatch_are_rejected_by_the_entry(self):
        invalid = (
            "fn main() -> Int { return true }",
            "fn main() -> Int { return 1 + true }",
            "fn main() -> Int { let x: Int = true return x }",
            "fn f(x: Bool) -> Int { return 1 } fn main() -> Int { return f(2) }",
        )
        for source in invalid:
            with self.subTest(source=source):
                with self.assertRaises(SemanticCoreV06Error):
                    compile_source_v08(source, "en")
                with self.assertRaises(SemanticIdentityError):
                    compile_source_v08("fn recur(x: Int) -> Int { return recur(x) }", "en")


if __name__ == "__main__":
    unittest.main()
