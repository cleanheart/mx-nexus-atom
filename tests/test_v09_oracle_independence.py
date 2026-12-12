import ast
import inspect
import unittest

import mx.reference_interpreter_v09 as reference


class OracleIndependenceTests(unittest.TestCase):
    def test_reference_module_has_no_production_backend_imports(self):
        tree = ast.parse(inspect.getsource(reference))
        forbidden = {
            "mx.control_flow_compiler_v2", "mx.control_flow_v2",
            "mx.bytecode_v2", "mx.runtime_mxbc_v2",
            "mx.identity_binding_v09", "mx.semantic_identity_v09",
            "mx.typecheck_v2",
        }
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.add(node.module if node.level == 0 else "mx." + node.module)
        self.assertFalse(forbidden & imports, forbidden & imports)

    def test_reference_source_does_not_call_compiler_or_vm(self):
        source = inspect.getsource(reference)
        for forbidden in ("compile_source_v09", "compile_cfg_v2",
                          "encode_mxbc_v2", "decode_mxbc_v2",
                          "run_mxbc_v2", "verify_identity_binding_v09"):
            self.assertNotIn(forbidden, source)

    def test_independent_identity_is_order_stable_and_rename_sensitive(self):
        from mx.semantic_oracle_v09 import independent_semantic_model
        first = "fn helper(n: Int) -> Int { return n + 1 }\nfn main() -> Int { return helper(2) }\n"
        reordered = "fn main() -> Int { return helper(2) }\nfn helper(n: Int) -> Int { return n + 1 }\n"
        renamed = "fn assist(n: Int) -> Int { return n + 1 }\nfn main() -> Int { return assist(2) }\n"
        a = independent_semantic_model(first, entry="main")
        b = independent_semantic_model(reordered, entry="main")
        c = independent_semantic_model(renamed, entry="main")
        self.assertEqual(a["function_identities"], b["function_identities"])
        self.assertNotEqual(a["function_identities"]["helper"],
                            c["function_identities"]["assist"])


if __name__ == "__main__":
    unittest.main()
