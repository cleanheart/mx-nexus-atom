import unittest

from mx.ast_v2 import ForStatement
from mx.parser_v2 import parse_v2, ParseError, Parser
from mx.typecheck_v2 import check_program, TypeCheckError
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.control_flow_v2 import verify_cfg
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2, MXBCV2RuntimeError


class ForLoopP010Tests(unittest.TestCase):
    def compile_run(self, source, *, args=()):
        program = parse_v2(source)
        check_program(program)
        cfg = compile_cfg_v2(program)
        self.assertTrue(verify_cfg(cfg))
        artifact = encode_mxbc_v2(cfg)
        decoded, _ = decode_mxbc_v2(artifact)
        self.assertEqual(decoded.entry, "main")
        return run_mxbc_v2(artifact, args), cfg

    def test_requested_counted_loop_returns_ten(self):
        source = """fn main() -> Int {
  let total: Int = 0
  for (let index: Int = 0; index < 5; index = index + 1) {
    total = total + index
  }
  return total
}"""
        result, cfg = self.compile_run(source)
        print("P0-010 VM RESULT:", result)
        self.assertEqual(result["value"], 10)
        self.assertGreater(result["instructions_executed"], 0)
        self.assertTrue(any(b.terminator.opcode == "BRANCH" for b in cfg.functions[0].blocks))
        self.assertTrue(any(b.terminator.opcode == "JUMP" and b.terminator.operand < b.block_id
                            for b in cfg.functions[0].blocks))

    def test_zero_iteration_preserves_initial_value(self):
        source = """fn main() -> Int {
  let total: Int = 9
  for (let index: Int = 5; index < 5; index = index + 1) {
    total = total + 1
  }
  return total
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 9)

    def test_loop_initializer_declaration_is_scoped_to_for(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index < 1; index = index + 1) { }
  return index
}"""
        with self.assertRaisesRegex(TypeCheckError, "Unknown local 'index'"):
            check_program(parse_v2(source))

    def test_body_local_does_not_escape_loop(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index < 1; index = index + 1) {
    let inner: Int = index
  }
  return inner
}"""
        with self.assertRaisesRegex(TypeCheckError, "Unknown local 'inner'"):
            check_program(parse_v2(source))

    def test_non_bool_condition_is_rejected(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index; index = index + 1) { }
  return 0
}"""
        with self.assertRaisesRegex(TypeCheckError, "for condition must be Bool"):
            check_program(parse_v2(source))

    def test_initializer_type_mismatch_is_rejected(self):
        source = """fn main() -> Int {
  for (let index: Int = true; index < 1; index = index + 1) { }
  return 0
}"""
        with self.assertRaisesRegex(TypeCheckError, "expected Int, got Bool"):
            check_program(parse_v2(source))

    def test_unknown_update_target_is_rejected(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index < 1; missing = index + 1) { }
  return 0
}"""
        with self.assertRaisesRegex(TypeCheckError, "Unknown local 'missing'"):
            check_program(parse_v2(source))

    def test_update_type_mismatch_is_rejected(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index < 1; index = true) { }
  return 0
}"""
        with self.assertRaisesRegex(TypeCheckError, "expected Int, got Bool"):
            check_program(parse_v2(source))

    def test_existing_local_can_be_used_as_initializer_target(self):
        source = """fn main() -> Int {
  let index: Int = 0
  let total: Int = 0
  for (index = 1; index < 4; index = index + 1) {
    total = total + index
  }
  return total
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 6)

    def test_nested_if_in_loop_body(self):
        source = """fn main() -> Int {
  let total: Int = 0
  for (let index: Int = 0; index < 4; index = index + 1) {
    if (index % 2 == 0) { total = total + 1 } else { total = total + 2 }
  }
  return total
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 6)

    def test_return_inside_body_bypasses_update_and_exits(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index < 5; index = index + 1) {
    if (index == 2) { return 42 } else { let seen: Int = index }
  }
  return 0
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 42)

    def test_bool_condition_is_accepted(self):
        source = """fn main() -> Int {
  let keep_going: Bool = false
  for (let index: Int = 0; keep_going; index = index + 1) {
    return index
  }
  return 7
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 7)

    def test_nested_counted_loops(self):
        source = """fn main() -> Int {
  let total: Int = 0
  for (let outer: Int = 0; outer < 2; outer = outer + 1) {
    for (let inner: Int = 0; inner < 3; inner = inner + 1) {
      total = total + 1
    }
  }
  return total
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 6)

    def test_loop_local_is_killed_on_exit(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; index < 2; index = index + 1) { }
  return 3
}"""
        _, cfg = self.compile_run(source)
        opcodes = [ins.opcode for block in cfg.functions[0].blocks for ins in block.instructions]
        self.assertIn("KILL_LOCAL", opcodes)

    def test_update_runs_after_normal_body_completion(self):
        source = """fn main() -> Int {
  let total: Int = 0
  for (let index: Int = 0; index < 3; index = index + 1) {
    total = total * 10 + index
  }
  return total
}"""
        self.assertEqual(self.compile_run(source)[0]["value"], 12)

    def test_duplicate_for_initializer_diagnostic_points_to_let_token(self):
        source = """fn main() -> Int {
  let index: Int = 9
  for (let index: Int = 0; index < 1; index = index + 1) { }
  return index
}"""
        expected_offset = source.index("let index", source.index("for ("))
        expected_column = expected_offset - source.rfind("\n", 0, expected_offset)
        with self.assertRaises(TypeCheckError) as caught:
            check_program(parse_v2(source))
        self.assertEqual(caught.exception.span.start_offset, len(source[:expected_offset].encode("utf-8")))
        self.assertEqual(caught.exception.span.column, expected_column)
        diagnostic = caught.exception.format_diagnostic(source)
        print("P0-010-R1 DUPLICATE DIAGNOSTIC AFTER:\\n" + diagnostic)
        self.assertIn(f":3:{expected_column} — Variable 'index' already declared", diagnostic)

    def test_unknown_for_initializer_assignment_diagnostic_points_to_target(self):
        source = """fn main() -> Int {
  for (missing = 0; true; missing = missing + 1) { }
  return 0
}"""
        expected_offset = source.index("missing", source.index("for ("))
        expected_column = expected_offset - source.rfind("\n", 0, expected_offset)
        with self.assertRaises(TypeCheckError) as caught:
            check_program(parse_v2(source))
        self.assertEqual(caught.exception.span.start_offset, len(source[:expected_offset].encode("utf-8")))
        self.assertEqual(caught.exception.span.column, expected_column)
        diagnostic = caught.exception.format_diagnostic(source)
        print("P0-010-R1 UNKNOWN-INITIALIZER DIAGNOSTIC AFTER:\\n" + diagnostic)
        self.assertIn(f":2:{expected_column} — Unknown local 'missing'", diagnostic)

    def test_infinite_counted_for_stops_at_instruction_budget(self):
        source = """fn main() -> Int {
  for (let index: Int = 0; true; index = index + 1) { }
  return 0
}"""
        program = parse_v2(source)
        check_program(program)
        cfg = compile_cfg_v2(program)
        self.assertTrue(verify_cfg(cfg))
        artifact = encode_mxbc_v2(cfg)
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            run_mxbc_v2(artifact, max_steps=40)

    def test_header_requires_both_semicolon_delimiters(self):
        source = "fn main() -> Int { for (let i: Int = 0 i < 2; i = i + 1) { } return 0 }"
        with self.assertRaises(ParseError):
            parse_v2(source)

    def test_parser_builds_for_statement_node(self):
        source = "fn main() -> Int { for (let i: Int = 0; i < 1; i = i + 1) { } return 0 }"
        node = parse_v2(source).functions[0].body[0]
        self.assertIsInstance(node, ForStatement)
        self.assertEqual(node.initializer.name, "i")
        self.assertEqual(node.update.name, "i")

    def test_quoted_delimiters_are_not_structural_tokens(self):
        for delimiter in ("(", ")", ";", ","):
            with self.subTest(delimiter=delimiter):
                parser = Parser(f'"{delimiter}"')
                self.assertEqual(parser.current.kind, "STRING")
                self.assertFalse(parser.accept(delimiter))
                with self.assertRaises(ParseError):
                    parser.expect(delimiter)
                self.assertEqual(parser.current.kind, "STRING")

    def test_quoted_punctuation_remains_a_string_literal(self):
        for punctuation in ("(", ")", ";", ","):
            with self.subTest(punctuation=punctuation):
                program = parse_v2(f'fn main() -> String {{ return "{punctuation}" }}')
                self.assertEqual(program.functions[0].body[0].value.value, punctuation)

    def test_initializer_diagnostic_span_with_unicode_and_line_endings(self):
        for newline in ("\n", "\r\n"):
            with self.subTest(newline=repr(newline)):
                source = newline.join((
                    "# বাংলা comment",
                    "fn main() -> Int {",
                    "  for (missing = 0; true; missing = missing + 1) { }",
                    "  return 0",
                    "}",
                ))
                expected_offset = source.index("missing")
                with self.assertRaises(TypeCheckError) as caught:
                    check_program(parse_v2(source))
                self.assertEqual(
                    caught.exception.span.start_offset,
                    len(source[:expected_offset].encode("utf-8")),
                )
                self.assertEqual(caught.exception.span.line, 3)
                self.assertEqual(caught.exception.span.column, 8)

    def test_quoted_for_header_delimiters_rejected_with_exact_utf8_spans(self):
        cases = (
            ("opening-parenthesis", 'for "(" let café: Int=0; café<1; café=café+1) {}'),
            ("first-semicolon", 'for (let café: Int=0 ";" café<1; café=café+1) {}'),
            ("second-semicolon", 'for (let café: Int=0; café<1 ";" café=café+1) {}'),
            ("closing-parenthesis", 'for (let café: Int=0; café<1; café=café+1 ")" {}'),
        )
        for newline in ("\\n", "\\r\\n"):
            for label, header in cases:
                with self.subTest(newline=repr(newline), delimiter=label):
                    source = newline.join((
                        "fn main() -> Int {",
                        "  " + header,
                        "  return 0",
                        "}",
                    ))
                    token_start = source.index('"')
                    line_start = source.rfind("\\n", 0, token_start) + 1
                    expected = (
                        len(source[:token_start].encode("utf-8")),
                        len(source[:token_start + 3].encode("utf-8")),
                        2,
                        token_start - line_start + 1,
                        2,
                        token_start - line_start + 4,
                    )
                    with self.assertRaises(ParseError) as caught:
                        parse_v2(source)
                    span = caught.exception.span
                    actual = (
                        span.start_offset, span.end_offset, span.line,
                        span.column, span.end_line, span.end_column,
                    )
                    self.assertEqual(actual, expected)

    def test_quoted_punctuation_cannot_replace_grammar_tokens(self):
        invalid_sources = (
            'fn add(a: Int \",\" b: Int) -> Int { return a }',
            'fn add(a: Int, b: Int) -> Int { return a }\\n'
            'fn main() -> Int { return add(1 \",\" 2) }',
            'fn main() -> Int { \"return\" 1 }',
            'fn main() -> Int { let a: Int = 1 \";\" return a }',
            'fn main() -> Int { let a: Int = 1; a \"=\" 2; return a }',
            'fn main() -> Int { return 1 \"+\" 2 }',
            'fn main() -> Int { return \"(\" 2) }',
        )
        for source in invalid_sources:
            with self.subTest(source=source):
                with self.assertRaises(ParseError):
                    parse_v2(source)

