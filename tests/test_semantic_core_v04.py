import unittest

from mx.semantic_core_v04 import analyze_native, SemanticCoreError


class SemanticCoreV04Tests(unittest.TestCase):
    def test_nested_scope_shadowing_has_distinct_declaration_identity(self):
        source="""fn main() -> Int:
    let value: Int = 1
    if true:
        let value: Int = 2
        return value
    else:
        return value
"""
        result=analyze_native(source)
        value_decls=[d for d in result.declarations if d.name=="value"]
        self.assertEqual(len(value_decls),2)
        self.assertNotEqual(value_decls[0].declaration_id,value_decls[1].declaration_id)
        refs=[r for r in result.references if r["name"]=="value"]
        self.assertEqual(len(refs),2)
        self.assertNotEqual(refs[0]["declaration_id"],refs[1]["declaration_id"])

    def test_first_class_immutable_binding_rejects_assignment(self):
        source="""fn main() -> Int:
    const fixed: Int = 7
    fixed = 8
    return fixed
"""
        with self.assertRaisesRegex(SemanticCoreError,"immutable"):
            analyze_native(source)

    def test_mutable_binding_accepts_assignment(self):
        source="""fn main() -> Int:
    let value: Int = 7
    value = 8
    return value
"""
        result=analyze_native(source)
        self.assertTrue(next(d for d in result.declarations if d.name=="value").mutable)

    def test_type_inference_checks_literal_and_expression_types(self):
        source="""fn main() -> Int:
    let total: Int = 20 + 22
    return total
"""
        result=analyze_native(source)
        self.assertEqual(next(d for d in result.declarations if d.name=="total").type_name,"Int")
        bad="""fn main() -> Int:
    let total: Int = true
    return 0
"""
        with self.assertRaisesRegex(SemanticCoreError,"Type mismatch"):
            analyze_native(bad)

    def test_semantic_digest_is_deterministic_and_excludes_source_spans(self):
        a=analyze_native("fn main() -> Int:\n    let x: Int = 42\n    return x\n")
        b=analyze_native("# comment before program\nfn main() -> Int:\n    let x: Int = 42\n    return x\n")
        self.assertEqual(a.semantic_digest,b.semantic_digest)

    def test_undefined_variable_is_rejected(self):
        with self.assertRaisesRegex(SemanticCoreError,"Undefined variable"):
            analyze_native("fn main() -> Int:\n    return missing\n")


if __name__ == "__main__":
    unittest.main()
