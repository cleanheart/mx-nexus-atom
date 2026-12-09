import unittest
from mx.frontends_v03 import parse_multilingual, canonical_ast, semantic_digest, _prepare_source
from mx.compiler_v2 import compile_v2
from mx.runtime_v2 import run_ir_v2
from mx.typecheck_v2 import check_program, TypeCheckError

ENGLISH = "fn add(a: Int, b: Int) -> Int {\n  return a + b\n}\nfn main() -> Int {\n  let result: Int = add(20, 22)\n  return result\n}\n"
BENGALI = "কাজ যোগ(ক: পূর্ণসংখ্যা, খ: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা {\n  ফেরত ক + খ\n}\nকাজ প্রধান() -> পূর্ণসংখ্যা {\n  ধরি ফল: পূর্ণসংখ্যা = যোগ(২০, ২২)\n  ফেরত ফল\n}\n"
ARABIC = "دالة جمع(أ: عدد_صحيح، ب: عدد_صحيح) -> عدد_صحيح {\n  أرجع أ + ب\n}\nدالة رئيسي() -> عدد_صحيح {\n  متغير النتيجة: عدد_صحيح = جمع(٢٠، ٢٢)\n  أرجع النتيجة\n}\n"

class MultilingualFrontendV03Tests(unittest.TestCase):
    def test_three_frontends_share_canonical_ast_and_execute_42(self):
        cases = (("en", ENGLISH, "main"), ("bn", BENGALI, "প্রধান"),
                 ("ar", ARABIC, "رئيسي"))
        programs, results = [], []
        for language, source, entry in cases:
            program = parse_multilingual(source, language)
            check_program(program)
            results.append(run_ir_v2(compile_v2(program, entry=entry))["value"])
            programs.append(program)
        self.assertEqual(results, [42, 42, 42])
        self.assertEqual(canonical_ast(programs[0]), canonical_ast(programs[1]))
        self.assertEqual(canonical_ast(programs[1]), canonical_ast(programs[2]))
        self.assertEqual(len({semantic_digest(p) for p in programs}), 1)

    def test_original_source_spans_survive_token_adaptation(self):
        for language, source in (("bn", BENGALI), ("ar", ARABIC)):
            fn = parse_multilingual(source, language).functions[0]
            self.assertGreater(fn.span.end_offset, fn.span.start_offset)
            prefix = source.encode("utf-8")[:fn.span.start_offset].decode("utf-8")
            self.assertEqual(prefix.count("\\n") + 1, fn.span.line)

    def test_unicode_decimal_digits_and_arabic_comma(self):
        bn = parse_multilingual("কাজ f() -> পূর্ণসংখ্যা { ফেরত ৪২ }", "bn")
        ar = parse_multilingual("دالة f() -> عدد_صحيح { أرجع ٤٢ }", "ar")
        self.assertEqual(run_ir_v2(compile_v2(bn, entry="f"))["value"], 42)
        self.assertEqual(run_ir_v2(compile_v2(ar, entry="f"))["value"], 42)

    def test_undefined_variable_rejected(self):
        program = parse_multilingual("কাজ f() -> পূর্ণসংখ্যা { ফেরত অজানা }", "bn")
        with self.assertRaises(TypeCheckError):
            check_program(program)

    def test_type_mismatch_rejected(self):
        source = "دالة f() -> عدد_صحيح { متغير س: عدد_صحيح = صحيح أرجع س }"
        with self.assertRaises(TypeCheckError):
            check_program(parse_multilingual(source, "ar"))

    def test_duplicate_declaration_rejected(self):
        source = "কাজ f() -> পূর্ণসংখ্যা { ধরি ক: পূর্ণসংখ্যা = 1 ধরি ক: পূর্ণসংখ্যা = 2 ফেরত ক }"
        with self.assertRaises(TypeCheckError):
            check_program(parse_multilingual(source, "bn"))

    def test_malformed_source_rejected(self):
        with self.assertRaises(Exception):
            parse_multilingual("دالة f( -> عدد_صحيح { أرجع 1 }", "ar")

    def test_unsupported_language_mode_rejected(self):
        with self.assertRaises(ValueError):
            parse_multilingual(ENGLISH, "mixed")


    def test_arabic_harakat_and_bengali_dependent_vowel_identifiers(self):
        arabic = "دالة بِسْم(س: عدد_صحيح) -> عدد_صحيح { أرجع س + 1 }"
        bengali = "কাজ যোগফল(কা: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা { ফেরত কা + ১ }"
        ar_program = parse_multilingual(arabic, "ar")
        bn_program = parse_multilingual(bengali, "bn")
        self.assertEqual(ar_program.functions[0].name, "بِسْم")
        self.assertEqual(bn_program.functions[0].name, "যোগফল")
        self.assertEqual(run_ir_v2(compile_v2(ar_program, entry="بِسْم"), [41])["value"], 42)
        self.assertEqual(run_ir_v2(compile_v2(bn_program, entry="যোগফল"), [41])["value"], 42)

    def test_invalid_identifier_and_bidi_override_rejected(self):
        from mx.lexer_v2 import LexError
        with self.assertRaises(LexError):
            parse_multilingual("دالة ِاسم() -> عدد_صحيح { أرجع 1 }", "ar")
        with self.assertRaises(LexError):
            parse_multilingual("دالة safe\\u202ename() -> عدد_صحيح { أرجع 1 }", "ar")

    def test_invalid_function_call_arity_rejected(self):
        source = "কাজ যোগ(ক: পূর্ণসংখ্যা, খ: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা { ফেরত ক + খ } কাজ প্রধান() -> পূর্ণসংখ্যা { ফেরত যোগ(৪২) }"
        with self.assertRaises(TypeCheckError):
            check_program(parse_multilingual(source, "bn"))


    def test_digit_normalization_does_not_rewrite_strings_or_comments(self):
        source = '# ٤٢\nfn f() -> Int { return ٤٢ }'
        prepared = _prepare_source(source)
        self.assertEqual(prepared, '# ٤٢\nfn f() -> Int { return 42 }')
        literal_source = 'fn f() -> Int { return "٤٢" }'
        self.assertEqual(_prepare_source(literal_source), literal_source)
\nif __name__ == "__main__":
    unittest.main()
