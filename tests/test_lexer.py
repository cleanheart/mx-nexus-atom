import unittest
from mx.lexer import lex, LexError
from mx.native import EXAMPLE

class LexerTests(unittest.TestCase):
    def test_example(self):
        tokens = lex(EXAMPLE)
        self.assertEqual(tokens[0].kind, "KEYWORD")
        self.assertEqual(tokens[-1].kind, "EOF")
        self.assertIn("==", [t.text for t in tokens])
        for t in tokens:
            self.assertEqual(EXAMPLE[t.start:t.end], t.text)
    def test_crlf(self):
        source = "# comment\r\n\tجذر SUM_EVEN"
        tokens = lex(source)
        self.assertEqual(tokens[0].text, "\r\n")
        self.assertEqual((tokens[1].line, tokens[1].column), (2, 2))
        self.assertEqual(source[tokens[1].start:tokens[1].end], "جذر")
    def test_invalid(self):
        for source in ("جذر @", "جذر\u202e", "#\x00", "e\u0301", "جذر\r", "مجهول", "جذر # inline"):
            with self.subTest(source=source), self.assertRaises(LexError):
                lex(source)
    def test_deterministic(self):
        self.assertEqual(lex(EXAMPLE), lex(EXAMPLE))
    def test_bounds(self):
        with self.assertRaises(LexError): lex("a"*4097)
        with self.assertRaises(LexError): lex("")
    def test_token_kinds(self):
        self.assertEqual([t.kind for t in lex("item % 2 == 0")], ["IDENT","SYMBOL","INT","SYMBOL","INT","EOF"])
