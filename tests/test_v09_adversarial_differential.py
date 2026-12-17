import unittest

from mx.semantic_oracle_v09 import differential_execute_v09, independent_semantic_model


class AdversarialDifferentialV09Tests(unittest.TestCase):
    def test_declaration_order_permutation(self):
        a = """
fn helper() -> Int { return 5 }
fn main() -> Int { return helper() + 2 }
"""
        b = """
fn main() -> Int { return helper() + 2 }
fn helper() -> Int { return 5 }
"""
        ra = differential_execute_v09(a, entry="main")
        rb = differential_execute_v09(b, entry="main")
        self.assertEqual(ra["reference"]["value"], rb["reference"]["value"])
        self.assertEqual(ra["semantic_model"]["function_identities"],
                         rb["semantic_model"]["function_identities"])

    def test_body_substitution_changes_semantics_and_source_digest(self):
        a = "fn main() -> Int { return 101 }\n"
        b = "fn main() -> Int { return 102 }\n"
        ra = differential_execute_v09(a, entry="main")
        rb = differential_execute_v09(b, entry="main")
        self.assertEqual(ra["reference"]["value"], 101)
        self.assertEqual(rb["reference"]["value"], 102)
        self.assertNotEqual(ra["source_sha256"], rb["source_sha256"])

    def test_duplicate_call_occurrences_and_graph_edge(self):
        source = """
fn helper(n: Int) -> Int { return n + 1 }
fn main() -> Int { return helper(1) + helper(2) }
"""
        model = independent_semantic_model(source, entry="main")
        self.assertEqual(len(model["model"]["call_occurrences"]), 2)
        self.assertEqual(len(model["call_edges"]), 1)
        result = differential_execute_v09(source, entry="main")
        self.assertEqual(result["reference"]["value"], 5)

    def test_multi_scc_cross_edge_and_disconnected_function(self):
        from tests.test_v09_multi_scc import SOURCE
        model = independent_semantic_model(SOURCE, entry="main")
        ids = model["function_identities"]
        self.assertEqual(
            set(map(frozenset, model["recursive_components"])),
            {frozenset((ids["alpha"], ids["beta"])),
             frozenset((ids["cycle_x"], ids["cycle_y"], ids["cycle_z"]))},
        )
        self.assertIn((ids["beta"], ids["cycle_x"]), model["call_edges"])
        self.assertIn((ids["isolated"],), model["components"])
        result = differential_execute_v09(SOURCE, entry="main")
        self.assertEqual(result["reference"]["value"], result["vm"]["value"])

    def test_instruction_and_recursion_budgets(self):
        deep = """
fn down(n: Int) -> Int {
  if (n == 0) { return 0 } else { return down(n - 1) }
}
fn main() -> Int { return down(100) }
"""
        with self.assertRaises(Exception):
            differential_execute_v09(deep, entry="main", max_call_depth=8)


if __name__ == "__main__":
    unittest.main()
