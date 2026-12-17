"""Acceptance tests for ATOM v0.9 bounded recursion on the real MXBC v2 VM."""
import unittest
from pathlib import Path

from mx.semantic_identity_v08 import compile_source_v08, SemanticIdentityError as V08Error
from mx.semantic_identity_v09 import (
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError
from mx.bytecode_v2 import decode_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
FACTORIAL = (ROOT / "examples/v09_bounded_recursion/factorial.atom").read_text(encoding="utf-8")
UNBOUNDED = (ROOT / "examples/v09_bounded_recursion/unbounded_recursion.atom").read_text(encoding="utf-8")


class BoundedRecursionV09Tests(unittest.TestCase):
    def test_factorial_executes_on_real_mxbc_v2_vm(self):
        build, result = execute_source_v09(FACTORIAL)
        self.assertEqual(result["value"], 120)
        self.assertGreater(result["instructions_executed"], 0)
        self.assertEqual(build.recursion_policy, "ALLOW_BOUNDED_RECURSION_MXBC_V2")
        self.assertEqual(len(build.recursive_components), 1)

    def test_semantic_call_graph_matches_emitted_call_opcode(self):
        build = compile_source_v09(FACTORIAL)
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        call_targets = {
            instruction.operand[0]
            for function in decoded.functions
            for block in function.blocks
            for instruction in (*block.instructions, block.terminator)
            if instruction.opcode == "CALL"
        }
        factorial_symbol = next(
            item["backend_symbol"] for item in build.identity_manifest["functions"]
            if item["source_qualified_name"] == "factorial"
        )
        self.assertEqual(call_targets, {factorial_symbol})
        names = {item["stable_function_id"]: item["source_qualified_name"]
                 for item in build.identity_manifest["functions"]}
        self.assertEqual({(names[a], names[b]) for a, b in build.identity.call_edges},
                         {("factorial", "factorial"), ("main", "factorial")})

    def test_runtime_call_depth_limit_blocks_unbounded_recursion(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Maximum call depth exceeded"):
            execute_source_v09(UNBOUNDED, max_call_depth=4)

    def test_runtime_instruction_budget_is_enforced(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            execute_source_v09(FACTORIAL, max_steps=2)

    def test_v08_regression_still_rejects_recursive_source(self):
        with self.assertRaises(V08Error):
            compile_source_v08(FACTORIAL)

    def test_non_recursive_functions_remain_supported(self):
        source = (
            "fn add_one(x: Int) -> Int { return x + 1 } "
            "fn main() -> Int { return add_one(41) }"
        )
        _build, result = execute_source_v09(source)
        self.assertEqual(result["value"], 42)

    def test_invalid_recursive_call_arguments_are_rejected(self):
        source = (
            "fn recur(x: Int) -> Int { return recur(true) } "
            "fn main() -> Int { return recur(1) }"
        )
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(source)


if __name__ == "__main__":
    unittest.main()
