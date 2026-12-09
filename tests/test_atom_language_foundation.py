import unittest

from mx.lexer_v2 import lex_v2, LexError
from mx.parser_v2 import parse_v2
from mx.typecheck_v2 import check_program
from mx.compiler_v2 import compile_v2
from mx.runtime_v2 import run_ir_v2


class ATOMUnicodeIdentifierFoundationTests(unittest.TestCase):
    def test_bengali_and_arabic_combining_marks_survive_full_pipeline(self):
        source = """fn بِسْم(x: Int) -> Int {
  return x + 1
}

fn যোগফল(x: Int) -> Int {
  return بِسْم(x)
}
"""
        tokens = lex_v2(source)
        identifiers = {token.text for token in tokens if token.kind == "IDENT"}
        self.assertIn("بِسْم", identifiers)
        self.assertIn("যোগফল", identifiers)
        for token in tokens:
            if token.kind != "EOF":
                self.assertEqual(source[token.start:token.end], token.text)

        program = parse_v2(source)
        check_program(program)
        compiled = compile_v2(program, entry="যোগফল")
        result = run_ir_v2(compiled, [41])
        self.assertEqual(result["value"], 42)

    def test_combining_mark_cannot_start_identifier(self):
        with self.assertRaises(LexError):
            lex_v2("fn ِname() -> Int { return 1 }")

    def test_bidi_override_remains_rejected(self):
        with self.assertRaises(LexError):
            lex_v2("fn safe\u202ename() -> Int { return 1 }")


if __name__ == "__main__":
    unittest.main()
