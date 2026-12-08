import unittest
from pathlib import Path

from mx.ast_v2 import Name, SourceSpan
from mx.parser_v2 import parse_v2
from mx.typecheck_v2 import TypeCheckError
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.bytecode_v2 import compile_source_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"


def read_case(name):
    return (EXAMPLES / name).read_text(encoding="utf-8")


class SourceScopeAndDiagnosticP004Tests(unittest.TestCase):
    def test_case_a_nested_scope_accepts_and_executes(self):
        source = read_case("p004_case_a_nested_scope.atom")
        artifact = compile_source_mxbc_v2(source, filename="case_a.atom")
        decoded, _ = decode_mxbc_v2(artifact)
        self.assertEqual(run_mxbc_v2(artifact, [True])["value"], 42)
        self.assertEqual(run_mxbc_v2(artifact, [False])["value"], 1)
        self.assertTrue(decoded.functions)

    def test_case_b_block_local_scope_escape_rejected_with_span(self):
        source = read_case("p004_case_b_scope_escape_invalid.atom")
        with self.assertRaises(TypeCheckError) as caught:
            compile_source_mxbc_v2(source, filename="case_b.atom")
        error = caught.exception
        self.assertEqual(error.category, "scope")
        self.assertIsInstance(error.span, SourceSpan)
        self.assertEqual((error.span.line, error.span.column), (6, 12))
        self.assertTrue(error.formatted.startswith("case_b.atom:6:12"))
        self.assertIn("return secret", error.formatted)
        self.assertIn("Unknown local 'secret'", error.formatted)

    def test_case_c_sibling_branch_local_is_not_visible(self):
        source = read_case("p004_case_c_branch_isolation_invalid.atom")
        with self.assertRaises(TypeCheckError) as caught:
            compile_source_mxbc_v2(source, filename="case_c.atom")
        self.assertEqual(caught.exception.category, "scope")
        self.assertIn("Unknown local 'left'", caught.exception.message)

    def test_case_d_independent_branch_locals_accept(self):
        source = read_case("p004_case_d_independent_branch_locals.atom")
        artifact = compile_source_mxbc_v2(source)
        self.assertEqual(run_mxbc_v2(artifact, [True])["value"], 42)
        self.assertEqual(run_mxbc_v2(artifact, [False])["value"], 42)

    def test_case_e_nested_branch_lifetime_accepts(self):
        source = read_case("p004_case_e_nested_branch_lifetime.atom")
        cfg = compile_cfg_v2(parse_v2(source))
        self.assertTrue(cfg.functions[0].local_types)
        artifact = compile_source_mxbc_v2(source)
        self.assertEqual(run_mxbc_v2(artifact, [True])["value"], 42)
        self.assertEqual(run_mxbc_v2(artifact, [False])["value"], 1)

    def test_case_f_nested_local_cannot_escape_to_parent(self):
        source = read_case("p004_case_f_nested_escape_invalid.atom")
        with self.assertRaises(TypeCheckError) as caught:
            compile_source_mxbc_v2(source, filename="case_f.atom")
        self.assertEqual(caught.exception.category, "scope")
        self.assertIn("Unknown local 'nested'", caught.exception.message)
        self.assertIsNotNone(caught.exception.span)

    def test_scope_exit_emits_kill_local_ir_markers(self):
        source = """fn main(flag: Bool) -> Int {
  if (flag) { let left: Int = 1 } else { let right: Int = 2 }
  return 42
}
"""
        cfg = compile_cfg_v2(parse_v2(source))
        kills = [ins for block in cfg.functions[0].blocks
                 for ins in block.instructions if ins.opcode == "KILL_LOCAL"]
        self.assertEqual(len(kills), 2)
        self.assertEqual(run_mxbc_v2(compile_source_mxbc_v2(source), [True])["value"], 42)

    def test_return_terminates_block_without_dead_cleanup_instruction(self):
        source = """fn main() -> Int {
  let value: Int = 42
  return value
}
"""
        cfg = compile_cfg_v2(parse_v2(source))
        block = cfg.functions[0].blocks[0]
        self.assertEqual(block.terminator.opcode, "RETURN")
        self.assertFalse(any(ins.opcode == "KILL_LOCAL" for ins in block.instructions))

    def test_ast_spans_use_utf8_byte_offsets_and_codepoint_columns(self):
        source = "fn main() -> Int { let café: Int = 1 return café }"
        program = parse_v2(source)
        declaration = program.functions[0].body[0]
        returned = program.functions[0].body[1]
        self.assertIsInstance(returned.value, Name)
        self.assertIsInstance(declaration.span, SourceSpan)
        self.assertIsInstance(returned.value.span, SourceSpan)
        expected = len(source[:source.rindex("café")].encode("utf-8"))
        self.assertEqual(returned.value.span.start_offset, expected)
        self.assertEqual(returned.value.span.end_offset - expected, len("café".encode("utf-8")))
        self.assertEqual((returned.value.span.line, returned.value.span.column), (1, source.rindex("café") + 1))

    def test_source_spans_handle_lf_crlf_and_cr_line_endings(self):
        for newline in ("\n", "\r\n", "\r"):
            source = ("fn main(flag: Bool) -> Int {" + newline +
                      "  if (flag) { return 1 } else { return 0 }" + newline + "}")
            condition = parse_v2(source).functions[0].body[0].condition
            self.assertEqual((condition.span.line, condition.span.column), (2, 7))
            self.assertEqual((condition.span.end_line, condition.span.end_column), (2, 11))

    def test_emit_ast_cfg_and_diagnostic_evidence_snapshots(self):
        # CI stdout is retained as an auditable AST/Typed-CFG/diagnostic snapshot.
        for case in ("a_nested_scope", "d_independent_branch_locals",
                     "e_nested_branch_lifetime"):
            source = read_case(f"p004_case_{case}.atom")
            ast = parse_v2(source)
            cfg = compile_cfg_v2(ast)
            print(f"AST_SNAPSHOT[{case}]={ast!r}")
            print(f"TYPED_CFG_SNAPSHOT[{case}]={cfg!r}")
        for case in ("b_scope_escape_invalid", "c_branch_isolation_invalid",
                     "f_nested_escape_invalid"):
            source = read_case(f"p004_case_{case}.atom")
            ast = parse_v2(source)
            print(f"AST_SNAPSHOT[{case}]={ast!r}")
            with self.assertRaises(TypeCheckError) as caught:
                compile_source_mxbc_v2(source, filename=f"{case}.atom")
            print(f"DIAGNOSTIC_SNAPSHOT[{case}]={caught.exception.formatted}")

    def test_source_compilation_diagnostic_has_filename_fragment_and_category(self):
        source = read_case("p004_case_b_scope_escape_invalid.atom")
        with self.assertRaises(TypeCheckError) as caught:
            compile_source_mxbc_v2(source, filename="invalid_scope.atom")
        diagnostic = caught.exception.formatted
        self.assertIn("invalid_scope.atom:6:12", diagnostic)
        self.assertIn("[scope]", diagnostic)
        self.assertIn("    return secret", diagnostic)
        self.assertIn("^", diagnostic)


if __name__ == "__main__":
    unittest.main()
