import unittest
from pathlib import Path

from mx.lexer_v2 import lex_v2, LexError
from mx.parser_v2 import parse_v2
from mx.ast_v2 import StringLiteral, BoolLiteral
from mx.typecheck_v2 import check_program, TypeCheckError
from mx.constant_folding_v2 import fold_string_constants
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]


class P007StringConstantFoldingTests(unittest.TestCase):
    def read_example(self, name):
        return (ROOT / "examples" / name).read_text(encoding="utf-8")

    def compile_pipeline(self, source):
        ast = parse_v2(source)
        check_program(ast)
        cfg = compile_cfg_v2(ast)
        artifact = encode_mxbc_v2(cfg)
        decoded, _debug = decode_mxbc_v2(artifact)
        result = run_mxbc_v2(artifact)
        return ast, cfg, artifact, decoded, result

    def test_ascii_string_literal_folds_to_existing_bool(self):
        source = self.read_example("string_literal_p007.atom")
        ast, cfg, artifact, decoded, result = self.compile_pipeline(source)
        self.assertIsInstance(ast.functions[0].body[0].value.left, StringLiteral)
        self.assertIs(result["value"], True)
        self.assertEqual([i.opcode for b in decoded.functions[0].blocks for i in b.instructions], ["CONST_BOOL"])

    def test_utf8_unicode_literal_full_mxbc_pipeline(self):
        self.assertIs(self.compile_pipeline(self.read_example("string_literal_p007.atom"))[-1]["value"], True)

    def test_empty_string(self):
        self.assertIs(self.compile_pipeline('fn main() -> Bool { return "" == "" }')[-1]["value"], True)

    def test_escape_sequences(self):
        source = r'fn main() -> Bool { return "A\nB\"C\\D" == "A\nB\"C\\D" }'
        self.assertIs(self.compile_pipeline(source)[-1]["value"], True)

    def test_string_concatenation_constant_folding_example(self):
        source = self.read_example("string_concat_p007.atom")
        ast = parse_v2(source)
        folded = fold_string_constants(ast)
        expr = folded.functions[0].body[0].value
        self.assertIsInstance(expr, BoolLiteral)
        self.assertIs(expr.value, True)
        self.assertIs(self.compile_pipeline(source)[-1]["value"], True)

    def test_string_equality_example(self):
        self.assertIs(self.compile_pipeline(self.read_example("string_equality_p007.atom"))[-1]["value"], True)

    def test_invalid_example_has_source_located_diagnostic(self):
        source = self.read_example("invalid_string_expression_p007.atom")
        with self.assertRaises(TypeCheckError) as caught:
            check_program(parse_v2(source))
        self.assertEqual(caught.exception.category, "type")
        self.assertEqual(caught.exception.span.line, 2)
        diagnostic = caught.exception.format_diagnostic(source, "invalid_string_expression_p007.atom")
        self.assertIn("invalid_string_expression_p007.atom:2:", diagnostic)
        self.assertIn("^", diagnostic)

    def test_invalid_escape_rejected(self):
        with self.assertRaises(LexError):
            lex_v2(r'fn main() -> Bool { return "bad\q" == "badq" }')

    def test_unterminated_string_rejected(self):
        with self.assertRaises(LexError):
            lex_v2('fn main() -> Bool { return "unterminated == "x" }')

    def test_string_cannot_escape_into_runtime_return(self):
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2('fn main() -> Bool { return "runtime string" }'))

    def test_string_cannot_be_declared_as_runtime_local(self):
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2('fn main() -> Bool { let s: String = "x" return true }'))

    def test_folded_constant_size_limit(self):
        from mx.ast_v2 import StringLiteral, Binary, SourceSpan, Program, Function, TypeName, Return
        span = SourceSpan(0, 20, 1, 1, 1, 21)
        concat = Binary("+", StringLiteral("x" * 40000), StringLiteral("y" * 30000), span)
        program = Program((Function("main", (), TypeName("Bool"),
                                    (Return(Binary("==", concat, StringLiteral(""), span)),)),))
        with self.assertRaises(TypeCheckError):
            fold_string_constants(program)

    def test_existing_int_bool_pipeline_unchanged(self):
        self.assertIs(self.compile_pipeline('fn main() -> Bool { return (2 + 3) == 5 }')[-1]["value"], True)

    def test_no_string_opcode_or_type_added_to_contract_surface(self):
        from mx.opcodes_v2 import BY_MNEMONIC
        self.assertNotIn("CONST_STRING", BY_MNEMONIC)
        self.assertNotIn("CONCAT", BY_MNEMONIC)
        decoded = self.compile_pipeline('fn main() -> Bool { return "x" == "x" }')[3]
        self.assertEqual(decoded.functions[0].return_type, "Bool")


if __name__ == "__main__":
    unittest.main()
