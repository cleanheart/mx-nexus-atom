"""Multi-SCC, disconnected nodes and one-way inter-component calls on ATOM v0.9."""
import unittest

from mx.semantic_identity_v09 import (
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError
from mx.bytecode_v2 import decode_mxbc_v2

SOURCE = """fn alpha(n: Int) -> Int {
  if (n == 0) {
    return 10
  } else {
    return beta(n - 1)
  }
}

fn beta(n: Int) -> Int {
  if (n == 0) {
    return cycle_x(3)
  } else {
    return alpha(n - 1)
  }
}

fn cycle_x(n: Int) -> Int {
  if (n == 0) {
    return 30
  } else {
    return cycle_y(n - 1)
  }
}

fn cycle_y(n: Int) -> Int {
  if (n == 0) {
    return 31
  } else {
    return cycle_z(n - 1)
  }
}

fn cycle_z(n: Int) -> Int {
  if (n == 0) {
    return 32
  } else {
    return cycle_x(n - 1)
  }
}

fn helper(n: Int) -> Int {
  return n + 1
}

fn isolated() -> Int {
  return 99
}

fn main() -> Int {
  return alpha(1) + helper(0)
}"""


def named_edges(build):
    names = build.identity.function_names
    return {
        (names[src], names[dst])
        for src, dst in build.identity.call_edges
    }


def named_components(build, components):
    names = build.identity.function_names
    return {frozenset(names[index] for index in component) for component in components}


class MultiSCCV09Tests(unittest.TestCase):
    def test_multi_scc_executes_on_real_mxbc_v2_vm(self):
        build, result = execute_source_v09(SOURCE)
        self.assertEqual(result["value"], 31)
        self.assertGreater(result["instructions_executed"], 0)

    def test_semantic_edges_are_exact_by_function_identity(self):
        build = compile_source_v09(SOURCE)
        self.assertEqual(named_edges(build), {
            ("alpha", "beta"),
            ("beta", "alpha"),
            ("beta", "cycle_x"),
            ("cycle_x", "cycle_y"),
            ("cycle_y", "cycle_z"),
            ("cycle_z", "cycle_x"),
            ("main", "alpha"),
            ("main", "helper"),
        })

    def test_two_recursive_sccs_remain_separate_across_one_way_call(self):
        build = compile_source_v09(SOURCE)
        expected = {
            frozenset(("alpha", "beta")),
            frozenset(("cycle_x", "cycle_y", "cycle_z")),
        }
        self.assertEqual(named_components(build, build.recursive_components), expected)
        self.assertEqual(len(build.recursive_components), 2)
        self.assertNotIn(("cycle_x", "alpha"), named_edges(build))
        self.assertNotIn(("cycle_y", "beta"), named_edges(build))

    def test_disconnected_function_is_an_isolated_graph_component(self):
        build = compile_source_v09(SOURCE)
        edges = named_edges(build)
        self.assertFalse(any("isolated" in edge for edge in edges))
        components = named_components(build, build.graph_components)
        self.assertIn(frozenset(("isolated",)), components)

    def test_helper_is_nonrecursive_and_reachable_from_main(self):
        build = compile_source_v09(SOURCE)
        recursive = named_components(build, build.recursive_components)
        self.assertNotIn(frozenset(("helper",)), recursive)
        self.assertIn(("main", "helper"), named_edges(build))

    def test_ast_call_nodes_match_all_semantic_edges(self):
        build = compile_source_v09(SOURCE)
        nodes = [node for node in build.core_build.semantic_model["nodes"] if node["kind"] == "Call"]
        self.assertEqual(len(nodes), 8)
        self.assertTrue(all(node["semantic"]["target_function_id"] for node in nodes))

    def test_decoded_mxbc_v2_calls_match_semantic_edges_by_identity(self):
        build = compile_source_v09(SOURCE)
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        source_names = build.identity.function_names
        backend_to_source = {
            fn.name: source_names[index]
            for index, fn in enumerate(decoded.functions)
        }
        emitted = set()
        for function in decoded.functions:
            for block in function.blocks:
                for instruction in (*block.instructions, block.terminator):
                    if instruction.opcode == "CALL":
                        target, _argc = instruction.operand
                        emitted.add((backend_to_source[function.name], backend_to_source[target]))
        self.assertEqual(emitted, named_edges(build))

    def test_call_depth_limit_is_enforced(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Maximum call depth exceeded"):
            execute_source_v09(SOURCE, max_call_depth=2)

    def test_instruction_budget_is_enforced(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            execute_source_v09(SOURCE, max_steps=2)

    def test_wrong_argument_type_is_rejected(self):
        bad = SOURCE.replace("return beta(n - 1)", "return beta(true)", 1)
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(bad)

    def test_wrong_return_type_is_rejected(self):
        bad = SOURCE.replace("fn alpha(n: Int) -> Int", "fn alpha(n: Int) -> Bool", 1)
        with self.assertRaises(SemanticIdentityError):
            compile_source_v09(bad)

    def test_direct_mutual_and_three_node_scc_regressions(self):
        direct = "fn down(n: Int) -> Int { if (n == 0) { return 0 } else { return down(n - 1) } } fn main() -> Int { return down(4) }"
        direct_build, direct_result = execute_source_v09(direct)
        self.assertEqual(direct_result["value"], 0)
        self.assertEqual(named_components(direct_build, direct_build.recursive_components), {frozenset(("down",))})

        mutual = "fn left(n: Int) -> Int { if (n == 0) { return 1 } else { return right(n - 1) } } fn right(n: Int) -> Int { if (n == 0) { return 2 } else { return left(n - 1) } } fn main() -> Int { return left(4) }"
        mutual_build, mutual_result = execute_source_v09(mutual)
        self.assertEqual(mutual_result["value"], 1)
        self.assertEqual(named_components(mutual_build, mutual_build.recursive_components), {frozenset(("left", "right"))})

        from tests.test_v09_three_node_scc import SOURCE as THREE_NODE_SOURCE
        three_build, three_result = execute_source_v09(THREE_NODE_SOURCE)
        self.assertEqual(three_result["value"], 7)
        self.assertEqual(named_components(three_build, three_build.recursive_components), {frozenset(("cycle_a", "cycle_b", "cycle_c"))})


if __name__ == "__main__":
    unittest.main()
