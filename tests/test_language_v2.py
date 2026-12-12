import unittest
from mx.lexer_v2 import lex_v2, LexError
from mx.parser_v2 import parse_v2, ParseError
from mx.ast_v2 import Binary, BoolLiteral, Call, Function, Let, Return
from mx.typecheck_v2 import check_program, TypeCheckError


EXAMPLE = """fn add(a: Int, b: Int) -> Int {
  let total: Int = a + b
  return total
}

fn twice(x: Int) -> Int {
  return add(x, x)
}
"""


class LexerV2Tests(unittest.TestCase):
    def test_unicode_identifiers_and_locations(self):
        tokens = lex_v2("fn جمع(x: Int) -> Int {\n return x + 2\n}")
        self.assertEqual(tokens[1].text, "جمع")
        self.assertEqual(tokens[1].line, 1)
        self.assertTrue(any(t.text == "+" for t in tokens))

    def test_crlf_and_comments(self):
        tokens = lex_v2("# comment\r\nfn main() -> Int { return 1 }")
        self.assertTrue(any(t.kind == "NEWLINE" for t in tokens))

    def test_reject_non_nfc_and_control(self):
        with self.assertRaises(LexError):
            lex_v2("fn e\u0301() -> Int { return 1 }")
        with self.assertRaises(LexError):
            lex_v2("fn main() -> Int {\x00}")

    def test_reject_unexpected_character(self):
        with self.assertRaises(LexError):
            lex_v2("fn main() -> Int { return 1.2 }")


class ParserV2Tests(unittest.TestCase):
    def test_parse_functions_variables_calls_and_precedence(self):
        program = parse_v2(EXAMPLE)
        self.assertEqual(len(program.functions), 2)
        self.assertIsInstance(program.functions[0].body[0], Let)
        self.assertIsInstance(program.functions[1].body[0], Return)
        self.assertIsInstance(program.functions[1].body[0].value, Call)
        self.assertIsInstance(program.functions[0].body[0].value, Binary)

    def test_precedence_multiplication_before_addition(self):
        program = parse_v2("fn f() -> Int { return 1 + 2 * 3 }")
        expr = program.functions[0].body[0].value
        self.assertEqual(expr.operator, "+")
        self.assertEqual(expr.right.operator, "*")

    def test_parse_boolean_literals(self):
        program = parse_v2("fn yes() -> Bool { return true }")
        literal = program.functions[0].body[0].value
        self.assertIsInstance(literal, BoolLiteral)
        self.assertIs(literal.value, True)
        check_program(program)

    def test_reject_missing_return_and_duplicate_function(self):
        with self.assertRaises(ParseError):
            parse_v2("fn f() -> Int { let x: Int = 1 }")
        with self.assertRaises(ParseError):
            parse_v2("fn f() -> Int { return 1 } fn f() -> Int { return 2 }")

    def test_reject_bad_syntax(self):
        with self.assertRaises(ParseError):
            parse_v2("fn f(a Int) -> Int { return a }")

    def test_relational_operators_and_semicolon_separator(self):
        program = parse_v2("fn less(x: Int) -> Bool { let y: Int = x; return y < 10 }")
        check_program(program)

    def test_reject_oversized_integer_literal(self):
        with self.assertRaises(ParseError):
            parse_v2("fn f() -> Int { return " + "9" * 129 + " }")


class TypeSystemV2Tests(unittest.TestCase):
    def test_valid_program_and_function_calls(self):
        check_program(parse_v2(EXAMPLE))

    def test_reject_unknown_variable_and_function(self):
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2("fn f() -> Int { return missing }"))
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2("fn f() -> Int { return absent(1) }"))

    def test_reject_type_mismatch(self):
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2("fn f() -> Int { let x: Bool = 1 return x }"))

    def test_reject_duplicate_variable_and_parameter(self):
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2("fn f(a: Int, a: Int) -> Int { return a }"))
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2("fn f() -> Int { let x: Int = 1 let x: Int = 2 return x }"))

    def test_comparison_returns_bool(self):
        check_program(parse_v2("fn f(x: Int) -> Bool { return x >= 0 }"))

    def test_reject_wrong_function_argument_type(self):
        source = "fn id(x: Int) -> Int { return x } fn bad() -> Int { return id(1 >= 0) }"
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2(source))


if __name__ == "__main__":
    unittest.main()
