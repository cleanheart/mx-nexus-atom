"""Independent source graph identity smoke coverage."""
import unittest

from mx.semantic_oracle_v09 import independent_semantic_model


class IndependentGraphIdentityTests(unittest.TestCase):
    def test_stable_identity_graph_uses_identity_vertices(self):
        source = """
fn left(n: Int) -> Int {
  if (n == 0) { return 1 } else { return right(n - 1) }
}
fn right(n: Int) -> Int {
  if (n == 0) { return 2 } else { return left(n - 1) }
}
fn main() -> Int { return left(2) }
"""
        model = independent_semantic_model(source, entry="main")
        ids = model["function_identities"]
        self.assertIn((ids["left"], ids["right"]), model["call_edges"])
        self.assertIn((ids["right"], ids["left"]), model["call_edges"])
        self.assertIn(tuple(sorted((ids["left"], ids["right"]))),
                      model["recursive_components"])


if __name__ == "__main__":
    unittest.main()
