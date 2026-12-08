import unittest

from mx.ast_v2 import Binary, BoolLiteral, ForStatement, StringLiteral
from mx.constant_folding_v2 import fold_string_constants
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

    def test_s1b_for_string_guard_folds_through_vm(self):
        for operator, expected in (("==", 7), ("!=", 0)):
            with self.subTest(operator=operator):
                source = f'''fn main() -> Int {{
  for (let i: Int = 0; "a" {operator} "a"; i = i + 1) {{ return 7 }}
  return 0
}}'''
                self.assertEqual(self._s1b_run(source), expected)

    def test_s1b_while_string_guard_folds_through_vm(self):
        for operator, expected in (("==", 7), ("!=", 0)):
            with self.subTest(operator=operator):
                source = f'''fn main() -> Int {{
  while ("a" {operator} "a") {{ return 7 }}
  return 0
}}'''
                self.assertEqual(self._s1b_run(source), expected)

    def test_s1b_nested_bodies_and_for_headers_fold_through_vm(self):
        for initializer in ('let active: Bool = "x" == "x"', 'active = "x" == "x"'):
            with self.subTest(initializer=initializer):
                outer = "  let active: Bool = false\n" if initializer.startswith("active =") else ""
                source = f'''fn main() -> Int {{
{outer}  let total: Int = 0
  for ({initializer}; active; active = "x" != "x") {{
    let again: Bool = true
    while (again) {{
      if ("a" + "b" == "ab") {{ total = total + 1 }} else {{ total = 99 }}
      again = "x" != "x"
    }}
  }}
  return total
}}'''
                self.assertEqual(self._s1b_run(source), 1)

    def test_s1b_call_under_unary_folds_in_initializer(self):
        source = '''fn amount(ok: Bool) -> Int {
  if (ok) { return 7 } else { return 0 }
}
fn main() -> Int {
  for (let i: Int = -amount("a" == "a"); i < 0; i = i + 1) { return i }
  return 0
}'''
        self.assertEqual(self._s1b_run(source), -7)

    def test_s1b_folded_string_limit_counts_nested_utf8_bytes(self):
        chunk = "é" * 16384
        within = f'("{chunk}" + "{chunk}")'
        def source(expr):
            return f'fn main() -> Int {{ while ({expr} == "") {{ return 1 }}; return 0 }}'
        with self.subTest(byte_limit=65536):
            self.assertEqual(self._s1b_run(source(within)), 0)
        oversized = f'({within} + "x")'
        program = parse_v2(source(oversized))
        check_program(program)
        concat_span = program.functions[0].body[0].condition.left.span
        with self.assertRaisesRegex(TypeCheckError, "65536 UTF-8 bytes") as error:
            compile_cfg_v2(program)
        self.assertEqual(error.exception.category, "constant-fold")
        self.assertEqual(error.exception.span, concat_span)

    def test_s1b_loop_fold_preserves_spans_and_original_ast(self):
        source = '''fn main() -> Int {
  for (let go: Bool = "x" == "x"; "a" != "a"; go = "x" != "x") {
    while ("c" == "c") { return 1 }
  }
  return 0
}'''
        program = parse_v2(source)
        check_program(program)
        original = program.functions[0].body[0]
        folded = fold_string_constants(program).functions[0].body[0]
        self.assertIsInstance(original.condition, Binary)
        self.assertIsInstance(original.condition.left, StringLiteral)
        self.assertEqual(folded.span, original.span)
        self.assertEqual(folded.body.span, original.body.span)
        pairs = (
            (original.initializer.value, folded.initializer.value, True),
            (original.condition, folded.condition, False),
            (original.update.value, folded.update.value, False),
            (original.body.statements[0].condition, folded.body.statements[0].condition, True),
        )
        for before, after, expected in pairs:
            self.assertIsInstance(before, Binary)
            self.assertIsInstance(after, BoolLiteral)
            self.assertIs(after.value, expected)
            self.assertEqual(after.span, before.span)

    def _s1b_run(self, source):
        program = parse_v2(source)
        check_program(program)
        cfg = compile_cfg_v2(program)
        self.assertTrue(verify_cfg(cfg))
        artifact = encode_mxbc_v2(cfg)
        decoded, _ = decode_mxbc_v2(artifact)
        self.assertTrue(verify_cfg(decoded))
        for program_ir in (cfg, decoded):
            for fn in program_ir.functions:
                types = (*fn.parameter_types, *fn.local_types, fn.return_type)
                self.assertLessEqual(set(types), {"Int", "Bool"})
                for block in fn.blocks:
                    for ins in (*block.instructions, block.terminator):
                        self.assertNotIn("STRING", ins.opcode.upper())
        return run_mxbc_v2(artifact, max_steps=500)["value"]
