import unittest

from mx.native_v04_pipeline import _infer_unannotated_declarations, NativeV04Error


class RecoverableInferenceRepairTests(unittest.TestCase):
    def test_three_independent_inference_failures_are_all_reported(self):
        source = """fn main() -> Int:
    let first = unknown_a()
    let second = unknown_b()
    let third = false + 1
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            _infer_unannotated_declarations(source, "en")
        diagnostics = caught.exception.diagnostics
        self.assertEqual(len(diagnostics), 3)
        self.assertEqual([item.code for item in diagnostics],
                         ["V04-INFERENCE-001"] * 3)
        self.assertEqual([item.location.line for item in diagnostics], [2, 3, 4])

    def test_valid_declarations_survive_independent_inference_error(self):
        source = """fn main() -> Int:
    let good = 42
    let bad = unknown()
    let also_good = true
    return good
"""
        with self.assertRaises(NativeV04Error) as caught:
            _infer_unannotated_declarations(source, "en")
        self.assertEqual(len(caught.exception.diagnostics), 1)
        self.assertEqual(caught.exception.diagnostics[0].location.line, 3)

    def test_dependent_declaration_does_not_create_cascade(self):
        source = """fn main() -> Int:
    let root = unknown()
    let dependent = root + 1
    let independent = false + 1
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            _infer_unannotated_declarations(source, "en")
        self.assertEqual(len(caught.exception.diagnostics), 2)
        self.assertEqual([item.location.line for item in caught.exception.diagnostics],
                         [2, 4])

    def test_valid_shadowed_binding_is_not_poisoned_by_outer_failed_binding(self):
        source = """fn main() -> Int:
    let item = unknown()
    if true:
        let item = 42
        let copied = item
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            _infer_unannotated_declarations(source, "en")
        self.assertEqual(len(caught.exception.diagnostics), 1)
        self.assertEqual(caught.exception.diagnostics[0].location.line, 2)

    def test_valid_shadowed_binding_uses_inner_scope_type(self):
        source = """fn main() -> Int:
    let item = 1
    if true:
        let item = true
        let copied = item
    return 0
"""
        rewritten, inferred, _ = _infer_unannotated_declarations(source, "en")
        self.assertIn("let item: Bool = true", rewritten)
        self.assertIn("let copied: Bool = item", rewritten)


if __name__ == "__main__":
    unittest.main()
