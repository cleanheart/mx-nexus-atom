"""v0.8 graph hardening error contract and iterative SCC regression.

The public error contract of mx.graph_hardening_v08 is frozen for v0.8: every
rejection is a GraphValidationError. These tests pin that contract so a
malformed graph can never surface as a built-in TypeError again.
"""
import unittest

from mx.graph_hardening_v08 import (
    GraphValidationError, normalize_graph_edges, reject_recursive_graph,
    strongly_connected_components,
)


class GraphHardeningContractV08Tests(unittest.TestCase):
    def test_malformed_edges_raise_the_declared_error_type(self):
        malformed = (
            (3, [5]),
            (3, [None]),
            (3, ["ab"]),
            (3, "ab"),
            (3, b"ab"),
            (3, None),
            (3, [(0, 9)]),
            (3, [(0, -1)]),
            (3, [(0, "a")]),
            (3, [(0, 1, 2)]),
            (3, [(0,)]),
            (3, [(0, True)]),
        )
        for vertex_count, edges in malformed:
            with self.subTest(vertex_count=vertex_count, edges=edges):
                with self.assertRaises(GraphValidationError):
                    reject_recursive_graph(vertex_count, edges)
                with self.assertRaises(GraphValidationError):
                    strongly_connected_components(vertex_count, edges)
                with self.assertRaises(GraphValidationError):
                    normalize_graph_edges(vertex_count, edges)

    def test_invalid_vertex_counts_raise_the_declared_error_type(self):
        for vertex_count in (-1, True, 1.5, "3", None):
            with self.subTest(vertex_count=vertex_count):
                with self.assertRaises(GraphValidationError):
                    reject_recursive_graph(vertex_count, [])
                with self.assertRaises(GraphValidationError):
                    strongly_connected_components(vertex_count, [])

    def test_valid_input_keeps_previous_behaviour(self):
        self.assertEqual(reject_recursive_graph(3, [(0, 1), (1, 2)]), ((0,), (1,), (2,)))
        self.assertEqual(reject_recursive_graph(0, []), ())
        self.assertEqual(reject_recursive_graph(1, []), ((0,),))
        self.assertEqual(normalize_graph_edges(3, [(0, 1), (0, 1)]), ((0, 1), (0, 1)))
        self.assertEqual(
            strongly_connected_components(3, [(0, 1), (1, 2)]), ((0,), (1,), (2,)))

    def test_direct_and_indirect_recursion_are_rejected(self):
        for edges in ([(0, 0)], [(0, 1), (1, 0)], [(0, 1), (1, 2), (2, 0)]):
            with self.subTest(edges=edges):
                with self.assertRaises(GraphValidationError):
                    reject_recursive_graph(3, edges)

    def test_large_graph_stays_iterative_and_bounded(self):
        deep = [(index, index + 1) for index in range(9999)]
        self.assertEqual(len(strongly_connected_components(10000, deep)), 10000)
        with self.assertRaises(GraphValidationError):
            strongly_connected_components(100001, [])
        with self.assertRaises(GraphValidationError):
            strongly_connected_components(10, [(0, 1)], max_edges=0)
        with self.assertRaises(GraphValidationError):
            strongly_connected_components(10, [(0, 1)], max_vertices=1)


if __name__ == "__main__":
    unittest.main()
