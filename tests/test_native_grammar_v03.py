import unittest

from mx.native_grammar_v03 import lower_indentation_source, parse_native, compile_native, GrammarError
from mx.bytecode_v2 import encode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2
from mx.typecheck_v2 import TypeCheckError

SOURCES = {
"en": """fn add(a: Int, b: Int) -> Int:
    return a + b
fn main() -> Int:
    const answer: Int = add(20, 22)
    if answer == 42:
        return answer
    else:
        return 0
""",
"bn": """কাজ যোগ(ক: পূর্ণসংখ্যা, খ: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা:
    ফেরত ক + খ
কাজ main() -> পূর্ণসংখ্যা:
    ধ্রুব answer: পূর্ণসংখ্যা = যোগ(২০, ২২)
    যদি answer == ৪২:
        ফেরত answer
    নাহলে:
        ফেরত ০
""",
"ar": """دالة جمع(أ: عدد_صحيح، ب: عدد_صحيح) -> عدد_صحيح:
    أرجع أ + ب
دالة main() -> عدد_صحيح:
    ثابت answer: عدد_صحيح = جمع(٢٠، ٢٢)
    إذا answer == ٤٢:
        أرجع answer
    وإلا:
        أرجع ٠
""",
}

class NativeGrammarV03Tests(unittest.TestCase):
    def test_three_native_grammars_compile_to_same_verified_result(self):
        values=[]
        for lang, source in SOURCES.items():
            cfg, source_map = compile_native(source, lang, entry="main")
            artifact=encode_mxbc_v2(cfg)
            values.append(run_mxbc_v2(artifact)["value"])
            self.assertEqual(source_map.generated_to_original_line[0], 1)
        self.assertEqual(values, [42,42,42])

    def test_const_is_immutable_in_all_three_languages(self):
        mutations={
          "en": "fn main() -> Int:\n    const x: Int = 1\n    x = 2\n    return x\n",
          "bn": "কাজ main() -> পূর্ণসংখ্যা:\n    ধ্রুব x: পূর্ণসংখ্যা = ১\n    x = ২\n    ফেরত x\n",
          "ar": "دالة main() -> عدد_صحيح:\n    ثابت x: عدد_صحيح = ١\n    x = ٢\n    أرجع x\n",
        }
        for lang, source in mutations.items():
            with self.subTest(language=lang), self.assertRaisesRegex(TypeCheckError,"immutable"):
                parse_native(source,lang)

    def test_mutable_while_loop_executes_in_all_languages(self):
        sources={
          "en":"fn main() -> Int:\n    let i: Int = 0\n    while i < 42:\n        i = i + 1\n    return i\n",
          "bn":"কাজ main() -> পূর্ণসংখ্যা:\n    ধরি i: পূর্ণসংখ্যা = ০\n    যতক্ষণ i < ৪২:\n        i = i + ১\n    ফেরত i\n",
          "ar":"دالة main() -> عدد_صحيح:\n    متغير i: عدد_صحيح = ٠\n    طالما i < ٤٢:\n        i = i + ١\n    أرجع i\n",
        }
        for lang, source in sources.items():
            cfg,_=compile_native(source,lang,entry="main")
            self.assertEqual(run_mxbc_v2(encode_mxbc_v2(cfg))["value"],42)

    def test_nested_branch_scopes_do_not_leak(self):
        source="fn main() -> Int:\n    if true:\n        let value: Int = 42\n        return value\n    else:\n        let value: Int = 7\n        return value\n"
        cfg,_=compile_native(source,"en",entry="main")
        self.assertEqual(run_mxbc_v2(encode_mxbc_v2(cfg))["value"],42)


    def test_constant_identity_is_scoped_across_sibling_branches(self):
        source="fn main() -> Int:\\n    if true:\\n        const value: Int = 42\\n        return value\\n    else:\\n        let value: Int = 7\\n        value = 8\\n        return value\\n"
        cfg,_=compile_native(source,"en",entry="main")
        self.assertEqual(run_mxbc_v2(encode_mxbc_v2(cfg))["value"],42)

    def test_bad_indentation_rejected_with_original_line(self):
        source="fn main() -> Int:\n   return 1\n"
        with self.assertRaises(GrammarError) as caught:
            lower_indentation_source(source,"en")
        self.assertEqual(caught.exception.line,2)

    def test_missing_block_rejected(self):
        with self.assertRaises(GrammarError):
            lower_indentation_source("fn main() -> Int:\nreturn 1\n","en")

    def test_undefined_variable_and_bad_call_rejected(self):
        for source in (
          "fn main() -> Int:\n    return unknown\n",
          "fn add(a: Int, b: Int) -> Int:\n    return a + b\nfn main() -> Int:\n    return add(1)\n",
        ):
            with self.assertRaises(TypeCheckError):
                parse_native(source,"en")


    def test_harakat_identifier_and_bidi_control_policy(self):
        from mx.lexer_v2 import LexError
        source="دالة بِسْم() -> عدد_صحيح:\\n    أرجع ٤٢\\n"
        cfg,_=compile_native(source,"ar",entry="بِسْم")
        self.assertEqual(run_mxbc_v2(encode_mxbc_v2(cfg))["value"],42)
        with self.assertRaises(LexError):
            parse_native("دالة safe\\u202ename() -> عدد_صحيح:\\n    أرجع 1\\n","ar")

    def test_keyword_and_digits_are_preserved_inside_comments_and_strings(self):
        from mx.native_grammar_v03 import _translate
        line='const value: Int = 42 # return ٤٢'
        self.assertEqual(_translate(line,"en"),'let value: Int = 42 # return ٤٢')
        arabic='ثابت x: عدد_صحيح = ٤٢ # ثابت ٤٢'
        self.assertEqual(_translate(arabic,"ar"),'let x: Int = 42 # ثابت ٤٢')

    def test_type_mismatch_rejected(self):
        source="fn main() -> Int:\n    let flag: Bool = 1\n    return 0\n"
        with self.assertRaises(TypeCheckError):
            parse_native(source,"en")

    def test_arabic_comma_and_digits_in_code_but_not_string(self):
        source='دالة add(أ: عدد_صحيح، ب: عدد_صحيح) -> عدد_صحيح:\n    أرجع أ + ب\nدالة main() -> عدد_صحيح:\n    ثابت answer: عدد_صحيح = add(٢٠، ٢٢)\n    أرجع answer\n'
        cfg,_=compile_native(source,"ar",entry="main")
        self.assertEqual(run_mxbc_v2(encode_mxbc_v2(cfg))["value"],42)

if __name__ == "__main__":
    unittest.main()
