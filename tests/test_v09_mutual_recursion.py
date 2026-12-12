"""Acceptance tests for ATOM v0.9 mutual recursion on real MXBC v2 VM."""
import unittest
from pathlib import Path

from mx.semantic_identity_v09 import (
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError
from mx.bytecode_v2 import decode_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
EVEN_ODD = (ROOT / "examples/v09_mutual_recursion/is_even_odd.atom").read_text(encoding="utf-8")
FACTORIAL = (ROOT / "examples/v09_bounded_recursion/factorial.atom").read_text(encoding="utf-8")


class MutualRecursionV09Tests(unittest.TestCase):
    def test_mutual_recursion_executes_on_real_mxbc_v2_vm(self):
        build, result = execute_source_v09(EVEN_ODD)
        self.assertEqual(result["value"], 1)
        self.assertGreater(result["instructions_executed"], 0)
        self.assertEqual(build.identity.call_edges, ((0, 1), (1, 0), (2, 0)))
        self.assertEqual(build.recursive_components, ((0, 1),))

    def test_semantic_call_graph_matches_emitted_call_opcodes(self):
        build = compile_source_v09(EVEN_ODD)
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        backend_names = tuple(fn.name for fn in decoded.functions)
        self.assertEqual(backend_names, ("$fn0", "$fn1", "$fn2"))
        emitted = set()
        for caller_index, fn in enumerate(decoded.functions):
            for block in fn.blocks:
                for ins in (*block.instructions, block.terminator):
                    if ins.opcode == "CALL":
                        target, _argc = ins.operand
                        emitted.add((caller_index, backend_names.index(target)))
        self.assertEqual(tuple(sorted(emitted)), build.identity.call_edges)
        self.assertEqual(emitted, {(0, 1), (1, 0), (2, 0)})

    def test_wrong_argument_type_is_rejected(self):
        source = EVEN_ODD.replace("return is_odd(n - 1)", "return is_odd(true)", 1)
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(source)

    def test_wrong_return_type_is_rejected(self):
        source = EVEN_ODD.replace("fn is_even(n: Int) -> Int", "fn is_even(n: Int) -> Bool", 1)
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(source)

    def test_mutual_recursion_call_depth_limit(self):
        source = (
            "fn alpha(n: Int) -> Int { return beta(n + 1) } "
            "fn beta(n: Int) -> Int { return alpha(n + 1) } "
            "fn main() -> Int { return alpha(0) }"
        )
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Maximum call depth exceeded"):
            execute_source_v09(source, max_call_depth=4)

    def test_mutual_recursion_instruction_budget(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            execute_source_v09(EVEN_ODD, max_steps=2)

    def test_factorial_direct_recursion_regression(self):
        _build, result = execute_source_v09(FACTORIAL)
        self.assertEqual(result["value"], 120)

    def test_non_recursive_function_regression(self):
        source = (
            "fn add_one(x: Int) -> Int { return x + 1 } "
            "fn main() -> Int { return add_one(41) }"
        )
        _build, result = execute_source_v09(source)
        self.assertEqual(result["value"], 42)


if __name__ == "__main__":
    unittest.main()
