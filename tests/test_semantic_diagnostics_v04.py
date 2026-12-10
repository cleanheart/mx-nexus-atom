import unittest

from mx.parser_v2 import parse_v2
from mx.source_map_v04 import SourceMapV04
from mx.semantic_diagnostics_v04 import collect_semantic_diagnostics_v04
from mx.native_v04_pipeline import parse_native_v04, NativeV04Error


def collect(source):
    return collect_semantic_diagnostics_v04(parse_v2(source), SourceMapV04.identity(source))


class SemanticDiagnosticsV04Tests(unittest.TestCase):
    def test_valid_scalar_program_has_no_diagnostics(self):
        source = "fn main() -> Int { let x: Int = 42; return x; }"
        self.assertEqual(collect(source), ())

    def test_valid_nested_scope_shadowing(self):
        source = "fn main() -> Int { let x: Int = 1; if (true) { let x: Int = 2; return x; } else { return x; } }"
        self.assertEqual(collect(source), ())

    def test_valid_function_call_result_type(self):
        source = "fn value() -> Int { return 42; } fn main() -> Int { let x: Int = value(); return x; }"
        self.assertEqual(collect(source), ())

    def test_valid_mutable_assignment(self):
        source = "fn main() -> Int { let x: Int = 1; x = 2; return x; }"
        self.assertEqual(collect(source), ())

    def test_valid_if_else_condition(self):
        source = "fn main() -> Int { if (true) { return 1; } else { return 0; } }"
        self.assertEqual(collect(source), ())

    def test_valid_while_condition(self):
        source = "fn main() -> Int { let x: Int = 1; while (false) { x = x + 1; } return x; }"
        self.assertEqual(collect(source), ())

    def test_valid_for_loop_scope(self):
        source = "fn main() -> Int { let sum: Int = 0; for (let i: Int = 0; i < 3; i = i + 1) { sum = sum + i; } return sum; }"
        self.assertEqual(collect(source), ())

    def test_valid_string_type_in_semantic_pass(self):
        source = 'fn main() -> Int { let label: String = "mx"; return 1; }'
        self.assertEqual(collect(source), ())

    def test_valid_nested_call_expression(self):
        source = "fn inc(x: Int) -> Int { return x + 1; } fn main() -> Int { return inc(inc(1)); }"
        self.assertEqual(collect(source), ())

    def test_valid_separate_branch_local_names(self):
        source = "fn main() -> Int { if (true) { let left: Int = 1; return left; } else { let right: Int = 2; return right; } }"
        self.assertEqual(collect(source), ())

    def test_multiple_independent_declaration_errors_are_collected(self):
        source = "fn main() -> Int { let a: Int = true; let b: Bool = 1; return 0; }"
        diagnostics = collect(source)
        self.assertEqual(len(diagnostics), 2)
        self.assertEqual({item.code for item in diagnostics}, {"V04-TYPE-DECLARATION-001"})

    def test_undefined_name_is_reported(self):
        source = "fn main() -> Int { return missing; }"
        self.assertIn("V04-NAME-001", {item.code for item in collect(source)})

    def test_invalid_declaration_cascade_is_suppressed(self):
        source = "fn main() -> Int { let broken: Int = true; return broken; }"
        diagnostics = collect(source)
        self.assertEqual(len(diagnostics), 1)
        self.assertEqual(diagnostics[0].code, "V04-TYPE-DECLARATION-001")

    def test_assignment_type_conflict_is_reported(self):
        source = "fn main() -> Int { let x: Int = 1; x = true; return x; }"
        self.assertIn("V04-TYPE-ASSIGN-001", {item.code for item in collect(source)})

    def test_undefined_function_is_reported(self):
        source = "fn main() -> Int { return absent(); }"
        self.assertIn("V04-CALL-UNDEFINED-001", {item.code for item in collect(source)})

    def test_function_call_arity_conflict_is_reported(self):
        source = "fn f(x: Int) -> Int { return x; } fn main() -> Int { return f(); }"
        self.assertIn("V04-CALL-ARITY-001", {item.code for item in collect(source)})

    def test_function_call_argument_type_conflict_is_reported(self):
        source = "fn f(x: Int) -> Int { return x; } fn main() -> Int { return f(true); }"
        self.assertIn("V04-CALL-TYPE-001", {item.code for item in collect(source)})

    def test_non_boolean_if_condition_is_reported(self):
        source = "fn main() -> Int { if (1) { return 1; } else { return 0; } }"
        self.assertIn("V04-TYPE-CONDITION-001", {item.code for item in collect(source)})

    def test_non_boolean_while_condition_is_reported(self):
        source = "fn main() -> Int { while (1) { return 1; } return 0; }"
        self.assertIn("V04-TYPE-CONDITION-002", {item.code for item in collect(source)})

    def test_return_type_conflict_is_reported(self):
        source = "fn main() -> Int { return true; }"
        self.assertIn("V04-TYPE-RETURN-001", {item.code for item in collect(source)})

    def test_unreachable_statement_is_reported(self):
        source = "fn main() -> Int { return 1; let after: Int = 2; return 3; }"
        self.assertIn("V04-FLOW-UNREACHABLE-001", {item.code for item in collect(source)})

    def test_branch_local_does_not_escape_scope(self):
        source = "fn main() -> Int { if (true) { let local: Int = 1; return local; } else { return 0; } return local; }"
        codes = {item.code for item in collect(source)}
        self.assertIn("V04-NAME-001", codes)
        self.assertIn("V04-FLOW-UNREACHABLE-001", codes)

    def test_duplicate_local_declaration_is_reported(self):
        source = "fn main() -> Int { let x: Int = 1; let x: Int = 2; return x; }"
        self.assertIn("V04-SCOPE-DUPLICATE-001", {item.code for item in collect(source)})

    def test_duplicate_parameter_is_reported(self):
        source = "fn main(x: Int, x: Int) -> Int { return x; }"
        self.assertIn("V04-PARAM-DUPLICATE-001", {item.code for item in collect(source)})

    def test_diagnostics_have_original_utf8_locations(self):
        source = "fn main() -> Int { let নাম: Int = true; return 0; }"
        diagnostic = collect(source)[0]
        expected = source.index("let নাম")
        self.assertEqual(diagnostic.location.start_char, expected)
        self.assertEqual(diagnostic.location.start_utf8, len(source[:expected].encode("utf-8")))

    def test_native_frontend_exposes_all_independent_diagnostics(self):
        source = "fn main() -> Int:\n    let a: Int = true\n    let b: Bool = 1\n    return 0\n"
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        self.assertEqual(len(caught.exception.diagnostics), 2)
        self.assertEqual(caught.exception.code, "V04-TYPE-DECLARATION-001")


if __name__ == "__main__":
    unittest.main()
