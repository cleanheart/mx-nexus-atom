"""Three-function recursive SCC acceptance and regression tests for ATOM v0.9."""
import unittest

from mx.semantic_identity_v09 import (
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError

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
        names = {item["stable_function_id"]: item["source_qualified_name"] for item in build.identity_manifest["functions"]}
        self.assertEqual({(names[a], names[b]) for a, b in build.identity.call_edges},
                         {("cycle_a", "cycle_b"), ("cycle_b", "cycle_c"),
                          ("cycle_c", "cycle_a"), ("main", "cycle_a")})
        self.assertEqual({frozenset(names[x] for x in part) for part in build.recursive_components},
                         {frozenset(("cycle_a", "cycle_b", "cycle_c"))})
        self.assertEqual({frozenset(names[x] for x in part) for part in build.graph_components},
                         {frozenset(("cycle_a", "cycle_b", "cycle_c")), frozenset(("main",))})

    def test_decoded_mxbc_call_targets_match_semantic_graph(self):
        from mx.identity_binding_v09 import verify_identity_binding_v09
        build = compile_source_v09(SOURCE)
        proof = verify_identity_binding_v09(SOURCE, build.core_build.mxbc,
                                            build.identity_manifest_bytes)
        self.assertTrue(proof["verified"])
        self.assertEqual(proof["decoded_call_occurrence_count"], 4)
        self.assertEqual(proof["unique_graph_edge_count"], 4)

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
        names = {item["stable_function_id"]: item["source_qualified_name"] for item in build.identity_manifest["functions"]}
        self.assertEqual({frozenset(names[x] for x in part) for part in build.recursive_components},
                         {frozenset(("down",))})

    def test_two_function_mutual_recursion_regression(self):
        mutual = "fn left(n: Int) -> Int { if (n == 0) { return 1 } else { return right(n - 1) } } fn right(n: Int) -> Int { if (n == 0) { return 2 } else { return left(n - 1) } } fn main() -> Int { return left(4) }"
        build, result = execute_source_v09(mutual)
        self.assertEqual(result["value"], 1)
        names = {item["stable_function_id"]: item["source_qualified_name"] for item in build.identity_manifest["functions"]}
        self.assertEqual({frozenset(names[x] for x in part) for part in build.recursive_components},
                         {frozenset(("left", "right"))})

    def test_non_recursive_function_regression(self):
        plain = "fn add_one(x: Int) -> Int { return x + 1 } fn main() -> Int { return add_one(41) }"
        build, result = execute_source_v09(plain)
        self.assertEqual(result["value"], 42)
        self.assertEqual(build.recursive_components, ())


if __name__ == "__main__":
    unittest.main()
