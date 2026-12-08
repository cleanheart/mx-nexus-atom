import unittest
from pathlib import Path

from mx.ast_v2 import SourceSpan
from mx.lexer_v2 import LexError
from mx.parser_v2 import ParseError, parse_v2
from mx.typecheck_v2 import TypeCheckError
from mx.bytecode_v2 import compile_source_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "examples" / "mx_agent_kernel_p005.atom").read_text(encoding="utf-8")


def decode_result(value):
    status = value % 100
    action = (value // 100) % 1000
    next_state = value // 100000
    return {"next_state": next_state, "action": action, "status": status}


class FirstNativeAgentP005Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifact = compile_source_mxbc_v2(SOURCE, entry="agent_step",
                                              filename="mx_agent_kernel_p005.atom")

    def test_agent_initialization_and_inspect_decision(self):
        result = run_mxbc_v2(self.artifact, [0, 1])
        self.assertEqual(decode_result(result["value"]),
                         {"next_state": 1, "action": 101, "status": 1})
        self.assertGreater(result["instructions_executed"], 0)
        self.assertTrue(result["trace"])

    def test_different_input_selects_different_action(self):
        inspect = decode_result(run_mxbc_v2(self.artifact, [0, 1])["value"])
        advance = decode_result(run_mxbc_v2(self.artifact, [0, 2])["value"])
        self.assertEqual(inspect["action"], 101)
        self.assertEqual(advance["action"], 202)
        self.assertNotEqual(inspect["action"], advance["action"])

    def test_state_transition_is_observable_on_next_step(self):
        first = decode_result(run_mxbc_v2(self.artifact, [0, 1])["value"])
        second = decode_result(run_mxbc_v2(self.artifact, [first["next_state"], 2])["value"])
        self.assertEqual(first["next_state"], 1)
        self.assertEqual(second["next_state"], 2)
        self.assertEqual(second["action"], 202)

    def test_invalid_input_is_rejected_without_state_change(self):
        result = decode_result(run_mxbc_v2(self.artifact, [7, 99])["value"])
        self.assertEqual(result, {"next_state": 7, "action": 900, "status": 0})

    def test_repeated_execution_is_deterministic(self):
        first = run_mxbc_v2(self.artifact, [3, 2])
        second = run_mxbc_v2(self.artifact, [3, 2])
        self.assertEqual(first["value"], second["value"])
        self.assertEqual(first["trace"], second["trace"])
        self.assertEqual(first["instructions_executed"], second["instructions_executed"])

    def test_source_runs_through_full_mxbc_pipeline(self):
        decoded, debug = decode_mxbc_v2(self.artifact)
        self.assertEqual(decoded.entry, "agent_step")
        self.assertEqual(run_mxbc_v2(self.artifact, [0, 1])["value"], 110101)
        self.assertTrue(decoded.functions)
        self.assertEqual(debug, ())

    def test_deterministic_compilation(self):
        second = compile_source_mxbc_v2(SOURCE, entry="agent_step")
        self.assertEqual(self.artifact, second)

    def test_invalid_token_diagnostic_has_source_span(self):
        source = "fn f() -> Int { return 1 @ }"
        with self.assertRaises(LexError) as caught:
            parse_v2(source)
        self.assertIsInstance(caught.exception.span, SourceSpan)
        self.assertEqual(caught.exception.category, "lexical")
        self.assertIn("^", caught.exception.format_diagnostic(source, "bad_token.atom"))

    def test_malformed_syntax_diagnostic_has_source_span(self):
        source = "fn f(a Int) -> Int { return a }"
        with self.assertRaises(ParseError) as caught:
            parse_v2(source)
        self.assertIsInstance(caught.exception.span, SourceSpan)
        self.assertEqual(caught.exception.category, "syntax")
        self.assertIn("bad_syntax.atom:", caught.exception.format_diagnostic(source, "bad_syntax.atom"))

    def test_missing_delimiter_diagnostic_has_eof_span(self):
        source = "fn f() -> Int { return 1"
        with self.assertRaises(ParseError) as caught:
            parse_v2(source)
        self.assertIsInstance(caught.exception.span, SourceSpan)
        self.assertEqual(caught.exception.span.start_offset, len(source.encode("utf-8")))

    def test_semantic_scope_diagnostic_remains_structured(self):
        source = "fn f() -> Int { return missing }"
        with self.assertRaises(TypeCheckError) as caught:
            compile_source_mxbc_v2(source, filename="scope.atom")
        self.assertEqual(caught.exception.category, "scope")
        self.assertIsInstance(caught.exception.span, SourceSpan)
        self.assertIn("scope.atom:", caught.exception.formatted)

    def test_lexer_diagnostic_uses_utf8_byte_offsets_after_unicode(self):
        source = "fn f() -> Int { let café: Int = 1 return @ }"
        with self.assertRaises(LexError) as caught:
            parse_v2(source)
        expected = len(source[:source.index("@")].encode("utf-8"))
        self.assertEqual(caught.exception.span.start_offset, expected)
        self.assertEqual(caught.exception.span.end_offset, expected + 1)
        self.assertEqual(caught.exception.span.column, source.index("@") + 1)

    def test_parser_diagnostic_line_mapping_handles_lf_crlf_and_cr(self):
        for newline in ("\\n", "\\r\\n", "\\r"):
            source = "fn f() -> Int {" + newline + "  return )" + newline + "}"
            with self.subTest(newline=repr(newline)):
                with self.assertRaises(ParseError) as caught:
                    parse_v2(source)
                self.assertEqual(caught.exception.span.line, 2)
                self.assertEqual(caught.exception.span.column, 10)
                expected = len(source[:source.index(")")].encode("utf-8"))
                self.assertEqual(caught.exception.span.start_offset, expected)


if __name__ == "__main__":
    unittest.main()
