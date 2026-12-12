"""Three-function recursive SCC acceptance and regression tests for ATOM v0.9."""
import unittest

from mx.semantic_identity_v09 import (
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError
from mx.bytecode_v2 import decode_mxbc_v2

SOURCE = """fn cycle_a(n: Int) -> Int {
  if (n == 0) {
    return 7
  } else {
    return cycle_b(n - 1)
  }
}

fn cycle_b(n: Int) -> Int {
  if (n == 0) {
    return 8
  } else {
    return cycle_c(n - 1)
  }
}

fn cycle_c(n: Int) -> Int {
  if (n == 0) {
    return 9
  } else {
    return cycle_a(n - 1)
  }
}

fn main() -> Int {
  return cycle_a(9)
}"""


class ThreeNodeSCCV09Tests(unittest.TestCase):
    def test_three_function_cycle_executes_on_real_mxbc_v2_vm(self):
        build, result = execute_source_v09(SOURCE)
        self.assertEqual(result["value"], 7)
        self.assertGreater(result["instructions_executed"], 0)

    def test_semantic_call_graph_and_scc_are_exact(self):
        build = compile_source_v09(SOURCE)
        self.assertEqual(build.identity.call_edges, ((0, 1), (1, 2), (2, 0), (3, 0)))
        self.assertEqual(build.recursive_components, ((0, 1, 2),))
        self.assertEqual(build.graph_components, ((0, 1, 2), (3,)))

    def test_decoded_mxbc_call_targets_match_semantic_graph(self):
        build = compile_source_v09(SOURCE)
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        names = tuple(fn.name for fn in decoded.functions)
        self.assertEqual(names, ("$fn0", "$fn1", "$fn2", "$fn3"))
        emitted = set()
        for caller_index, fn in enumerate(decoded.functions):
            for block in fn.blocks:
                for ins in (*block.instructions, block.terminator):
                    if ins.opcode == "CALL":
                        target, argc = ins.operand
                        emitted.add((caller_index, names.index(target)))
                        self.assertEqual(argc, 1)
        self.assertEqual(tuple(sorted(emitted)), build.identity.call_edges)
        self.assertEqual(emitted, {(0, 1), (1, 2), (2, 0), (3, 0)})

    def test_ast_contains_four_resolved_call_nodes(self):
        build = compile_source_v09(SOURCE)
        calls = [n for n in build.core_build.semantic_model["nodes"] if n["kind"] == "Call"]
        self.assertEqual(len(calls), 4)
        self.assertTrue(all(n["semantic"]["target_function_id"] for n in calls))

    def test_wrong_argument_type_is_rejected(self):
        bad = SOURCE.replace("cycle_b(n - 1)", "cycle_b(true)", 1)
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(bad)

    def test_wrong_return_type_is_rejected(self):
        bad = SOURCE.replace("fn cycle_a(n: Int) -> Int", "fn cycle_a(n: Int) -> Bool", 1)
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(bad)

    def test_three_node_cycle_call_depth_limit(self):
        endless = SOURCE.replace("return cycle_a(9)", "return cycle_a(90)")
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Maximum call depth exceeded"):
            execute_source_v09(endless, max_call_depth=4)

    def test_three_node_cycle_instruction_budget(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            execute_source_v09(SOURCE, max_steps=2)

    def test_direct_recursion_regression(self):
        direct = "fn down(n: Int) -> Int { if (n == 0) { return 0 } else { return down(n - 1) } } fn main() -> Int { return down(5) }"
        build, result = execute_source_v09(direct)
        self.assertEqual(result["value"], 0)
        self.assertEqual(build.recursive_components, ((0,),))

    def test_two_function_mutual_recursion_regression(self):
        mutual = "fn left(n: Int) -> Int { if (n == 0) { return 1 } else { return right(n - 1) } } fn right(n: Int) -> Int { if (n == 0) { return 2 } else { return left(n - 1) } } fn main() -> Int { return left(4) }"
        build, result = execute_source_v09(mutual)
        self.assertEqual(result["value"], 1)
        self.assertEqual(build.recursive_components, ((0, 1),))

    def test_non_recursive_function_regression(self):
        plain = "fn add_one(x: Int) -> Int { return x + 1 } fn main() -> Int { return add_one(41) }"
        build, result = execute_source_v09(plain)
        self.assertEqual(result["value"], 42)
        self.assertEqual(build.recursive_components, ())


if __name__ == "__main__":
    unittest.main()
