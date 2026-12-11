"""Executable acceptance tests for the bounded ATOM v0.7 semantic contract."""
import unittest
from pathlib import Path

from mx.semantic_core_v07 import (
    analyze_source_v07, compile_source_v07, execute_source_v07,
    SemanticCoreV07Error,
)
from mx.runtime_mxbc_v2 import run_mxbc_v2
from mx.semantic_core_v06 import compile_source_v06

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = {
    "en": (ROOT / "examples/semantic_core_v06/english.atom").read_text(encoding="utf-8"),
    "bn": (ROOT / "examples/semantic_core_v06/bengali.atom").read_text(encoding="utf-8"),
    "ar": (ROOT / "examples/semantic_core_v06/arabic.atom").read_text(encoding="utf-8"),
}


class SemanticCoreV07Tests(unittest.TestCase):
    def test_multilingual_contract_and_artifacts_converge(self):
        models = {lang: analyze_source_v07(src, lang) for lang, src in FIXTURES.items()}
        builds = {lang: compile_source_v07(src, lang) for lang, src in FIXTURES.items()}
        self.assertEqual(len({m.semantic_contract_digest for m in models.values()}), 1)
        self.assertEqual(len({m.call_graph_digest for m in models.values()}), 1)
        self.assertEqual(len({b.core_build.artifact_digest for b in builds.values()}), 1)
        self.assertEqual({m.call_graph for m in models.values()}, {((1, 0),)})
        for lang, src in FIXTURES.items():
            build, result = execute_source_v07(src, lang)
            self.assertEqual(result["value"], 7)
            self.assertEqual(build.verification, "MXBC_V2_VERIFIED")

    def test_argument_count_rejected_before_artifact(self):
        bad = "fn add(x: Int, y: Int) -> Int { return x + y }\nfn main() -> Int { return add(1) }"
        with self.assertRaises(SemanticCoreV07Error):
            compile_source_v07(bad)

    def test_argument_type_rejected_before_artifact(self):
        bad = "fn add(x: Int) -> Int { return x + 1 }\nfn main() -> Int { return add(true) }"
        with self.assertRaises(SemanticCoreV07Error):
            compile_source_v07(bad)

    def test_return_type_mismatch_rejected(self):
        bad = "fn main() -> Int { return true }"
        with self.assertRaises(SemanticCoreV07Error):
            compile_source_v07(bad)

    def test_direct_recursion_rejected(self):
        bad = "fn recur(x: Int) -> Int { return recur(x) }"
        with self.assertRaises(SemanticCoreV07Error) as caught:
            compile_source_v07(bad)
        self.assertEqual(caught.exception.category, "unsupported-recursion")
        self.assertIsNotNone(caught.exception.span)

    def test_indirect_recursion_rejected(self):
        bad = ("fn left(x: Int) -> Int { return right(x) }\n"
               "fn right(x: Int) -> Int { return left(x) }")
        with self.assertRaises(SemanticCoreV07Error) as caught:
            compile_source_v07(bad)
        self.assertEqual(caught.exception.category, "unsupported-recursion")

    def test_non_recursive_call_graph_is_stable_under_localized_names(self):
        model = analyze_source_v07(FIXTURES["en"], "en")
        for language in ("bn", "ar"):
            other = analyze_source_v07(FIXTURES[language], language)
            self.assertEqual(other.call_graph, model.call_graph)
            self.assertEqual(other.semantic_contract_digest, model.semantic_contract_digest)

    def test_v06_and_v07_artifacts_are_byte_identical(self):
        for language, source in FIXTURES.items():
            old = compile_source_v06(source, language)
            new = compile_source_v07(source, language)
            self.assertEqual(new.core_build.mxbc, old.mxbc)

    def test_atom_written_function_contract_guard_runs_in_vm(self):
        source = (ROOT / "examples/self_hosting_v07/operator_and_function_contract_checker.atom").read_text(encoding="utf-8")
        operator_build = compile_source_v06(source, "en", entry="infer_binary_result_type")
        self.assertEqual(run_mxbc_v2(operator_build.mxbc, args=(1, 1, 1))["value"], 1)
        self.assertEqual(run_mxbc_v2(operator_build.mxbc, args=(1, 1, 2))["value"], 0)
        build = compile_source_v06(source, "en", entry="validate_function_contract")
        self.assertIs(run_mxbc_v2(build.mxbc, args=(2, 2, 1, 1))["value"], True)
        self.assertIs(run_mxbc_v2(build.mxbc, args=(1, 2, 1, 1))["value"], False)
        self.assertIs(run_mxbc_v2(build.mxbc, args=(2, 2, 1, 2))["value"], False)


    def test_duplicate_function_and_parameter_declarations_rejected(self):
        duplicate_function = ("fn same() -> Int { return 1 }\\n"
                              "fn same() -> Int { return 2 }")
        duplicate_parameter = "fn main(x: Int, x: Int) -> Int { return x }"
        for source in (duplicate_function, duplicate_parameter):
            with self.subTest(source=source), self.assertRaises(SemanticCoreV07Error):
                compile_source_v07(source)

    def test_shadowing_is_explicitly_forbidden(self):
        source = ("fn main(flag: Int) -> Int { let value: Int = 1 "
                  "if (flag == 1) { let value: Int = 2 return value } else { return value } }")
        with self.assertRaises(SemanticCoreV07Error) as caught:
            compile_source_v07(source)
        self.assertEqual(caught.exception.category, "scope")
        self.assertIsNotNone(caught.exception.span)

    def test_undefined_name_and_scope_escape_rejected(self):
        undefined = "fn main() -> Int { return missing }"
        escaped = ("fn main(flag: Int) -> Int { "
                   "if (flag == 1) { let hidden: Int = 4 } else { let other: Int = 0 } "
                   "return hidden }")
        for source in (undefined, escaped):
            with self.subTest(source=source), self.assertRaises(SemanticCoreV07Error) as caught:
                compile_source_v07(source)
            self.assertIsNotNone(caught.exception.span)

    def test_unreachable_statement_and_incomplete_return_path_rejected(self):
        unreachable = "fn main() -> Int { return 1 let later: Int = 2 }"
        incomplete = "fn main(flag: Int) -> Int { if (flag == 1) { return 1 } else { let x: Int = 0 } }"
        for source in (unreachable, incomplete):
            with self.subTest(source=source), self.assertRaises(SemanticCoreV07Error):
                compile_source_v07(source)

    def test_branch_and_loop_type_errors_rejected(self):
        bad_branch = ("fn main(flag: Int) -> Int { let value: Int = 1 "
                      "if (flag == 1) { value = true } else { value = 2 } return value }")
        bad_loop = ("fn main() -> Int { let value: Int = 0 "
                    "while (value < 1) { value = true } return value }")
        for source in (bad_branch, bad_loop):
            with self.subTest(source=source), self.assertRaises(SemanticCoreV07Error):
                compile_source_v07(source)

    def test_break_and_continue_are_rejected_before_artifact(self):
        for keyword in ("break", "continue"):
            source = f"fn main() -> Int {{ while (true) {{ {keyword} }} return 0 }}"
            with self.subTest(keyword=keyword), self.assertRaises(SemanticCoreV07Error):
                compile_source_v07(source)

    def test_source_span_and_source_map_survive_v07_pipeline(self):
        source = FIXTURES["en"]
        build = compile_source_v07(source, "en")
        self.assertTrue(build.core_build.source_map)
        self.assertEqual(
            len(build.core_build.source_map),
            sum(len(block.instructions) + 1
                for fn in build.core_build.verified_cfg.functions for block in fn.blocks),
        )


    def test_nested_scope_semantics_converge_across_three_languages(self):
        nested = {
            "en": ("fn transform(value: Int, flag: Int) -> Int { let result: Int = 0; "
                   "if (flag == 1) { if (value > 0) { let inner: Int = value; return inner } else { return 0 } "
                   "} else { return value } }; fn main() -> Int { return transform(3, 1) }"),
            "bn": ("কাজ রূপান্তর(মান: পূর্ণসংখ্যা, অবস্থা: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা { ধরি ফল: পূর্ণসংখ্যা = ০; "
                   "যদি (অবস্থা == ১) { যদি (মান > ০) { ধরি ভেতর: পূর্ণসংখ্যা = মান; ফেরত ভেতর } নাহলে { ফেরত ০ } "
                   "} নাহলে { ফেরত মান } }; কাজ প্রধান() -> পূর্ণসংখ্যা { ফেরত রূপান্তর(৩, ১) }"),
            "ar": ("دالة تحويل(قيمة: عدد_صحيح, حالة: عدد_صحيح) -> عدد_صحيح { متغير نتيجة: عدد_صحيح = ٠; "
                   "إذا (حالة == ١) { إذا (قيمة > ٠) { متغير داخل: عدد_صحيح = قيمة; أرجع داخل } وإلا { أرجع ٠ } "
                   "} وإلا { أرجع قيمة } }; دالة رئيسي() -> عدد_صحيح { أرجع تحويل(٣, ١) }"),
        }
        models = {lang: analyze_source_v07(source, lang) for lang, source in nested.items()}
        self.assertEqual(len({m.semantic_contract_digest for m in models.values()}), 1)
        for lang, source in nested.items():
            _, result = execute_source_v07(source, lang)
            self.assertEqual(result["value"], 3)

    def test_invalid_name_and_type_corpus_rejected_in_all_languages(self):
        invalid = {
            "en": ("fn main() -> Int { return missing }",
                   "fn main() -> Int { return true }"),
            "bn": ("কাজ প্রধান() -> পূর্ণসংখ্যা { ফেরত অনুপস্থিত }",
                   "কাজ প্রধান() -> পূর্ণসংখ্যা { ফেরত সত্য }"),
            "ar": ("دالة رئيسي() -> عدد_صحيح { أرجع مجهول }",
                   "دالة رئيسي() -> عدد_صحيح { أرجع صحيح }"),
        }
        for lang, (undefined, wrong_type) in invalid.items():
            with self.subTest(language=lang, case="undefined"), self.assertRaises(SemanticCoreV07Error):
                compile_source_v07(undefined, lang)
            with self.subTest(language=lang, case="type"), self.assertRaises(SemanticCoreV07Error):
                compile_source_v07(wrong_type, lang)

    def test_mixed_language_reserved_tokens_rejected(self):
        with self.assertRaises(SemanticCoreV07Error):
            compile_source_v07("fn প্রধান() -> পূর্ণসংখ্যা { ফেরত 1 }", "bn")


if __name__ == "__main__":
    unittest.main()
