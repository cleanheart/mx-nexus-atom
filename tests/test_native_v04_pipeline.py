import unittest
import unicodedata

from mx.native_v04_pipeline import (
    lex_sacred_v04, parse_native_v04, compile_native_v04, execute_native_v04,
    NativeV04Error, validate_alias_collisions,
)
from mx.sacred_vocabulary import load_registry, resolve_keyword


class SacredNativeFrontendV04Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = load_registry()["entries"]

    def test_all_one_hundred_aliases_are_classified_in_each_frontend(self):
        for language in ("ar", "bn", "en"):
            for entry in self.entries:
                alias = entry["aliases"][language][0]
                with self.subTest(language=language, stable_id=entry["stable_id"]):
                    tokens = lex_sacred_v04(alias, language)
                    self.assertEqual(len(tokens), 1)
                    self.assertEqual(tokens[0].kind, "SACRED_KEYWORD")
                    self.assertEqual(tokens[0].stable_id, entry["stable_id"])

    def test_parser_builds_ast_references_for_all_100_names_in_all_languages(self):
        for language in ("ar", "bn", "en"):
            for entry in self.entries:
                alias = entry["aliases"][language][0]
                source = f"fn main() -> Int:\n    {alias}\n    return 1\n"
                with self.subTest(language=language, stable_id=entry["stable_id"]):
                    ast = parse_native_v04(source, language)
                    self.assertEqual(len(ast.sacred_references), 1)
                    self.assertEqual(ast.sacred_references[0].stable_id, entry["stable_id"])

    def test_arabic_bengali_and_english_aliases_resolve_to_stable_identity(self):
        for entry in self.entries:
            for language in ("ar", "bn", "en"):
                alias = entry["aliases"][language][0]
                token = lex_sacred_v04(alias, language)[0]
                self.assertEqual(token.stable_id, entry["stable_id"])

    def test_parser_builds_sacred_reference_ast_and_executes_ordinary_program(self):
        source = 'fn main() -> Int:\n    sacred.asma_001\n    return 42\n'
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(len(result.native_ast.sacred_references), 1)
        self.assertEqual(result.native_ast.sacred_references[0].stable_id, "ATOM.SACRED.ASM-001")
        self.assertEqual(result.native_ast.sacred_references[0].location.line, 2)
        semantic_refs = result.semantic_result.semantic_ir["sacred_vocabulary_references"]
        self.assertEqual(semantic_refs[0]["stable_id"], "ATOM.SACRED.ASM-001")
        self.assertEqual(semantic_refs[0]["kind"], "SacredVocabularyReference")
        self.assertTrue(result.mxbc_v2)
        executed, value = execute_native_v04(source, "en", entry="main")
        self.assertEqual(value["value"], 42)
        self.assertEqual(executed.semantic_result.semantic_digest, result.semantic_result.semantic_digest)

    def test_compilation_result_contains_source_ast_semantic_and_artifact_integrity(self):
        source = "fn main() -> Int:\n    return 42\n"
        result = compile_native_v04(source, "en", entry="main")
        import hashlib
        self.assertEqual(result.source_sha256, hashlib.sha256(source.encode("utf-8")).hexdigest())
        self.assertEqual(len(result.canonical_ast_digest), 64)
        self.assertEqual(result.semantic_digest, result.semantic_result.semantic_digest)
        self.assertEqual(result.compiler_result, "SUCCESS")
        self.assertEqual(result.mxbc_artifact_sha256, hashlib.sha256(result.mxbc_v2).hexdigest())
        self.assertEqual(result.verification_result, "MXBC_V2_VERIFIED")
        self.assertIsNone(result.execution_result)

    def test_execution_result_is_attached_to_compilation_record(self):
        source = "fn main() -> Int:\n    return 42\n"
        result, execution = execute_native_v04(source, "en", entry="main")
        self.assertEqual(result.execution_result, execution)
        self.assertEqual(result.execution_result["value"], 42)

    def test_sacred_reference_reports_byte_and_character_columns_separately(self):
        program = parse_native_v04(
            "fn main() -> Int:\n    الرَّحْمَٰنُ\n    return 1\n", "ar"
        )
        location = program.sacred_references[0].location
        self.assertEqual(location.column, 5)
        self.assertEqual(location.character_column, 5)
        self.assertEqual(location.end_column - location.column,
                         len("الرَّحْمَٰنُ".encode("utf-8")))

    def test_parser_diagnostic_maps_to_original_unicode_source_coordinates(self):
        source = "fn main() -> Int:\n    let নাম: Int = )\n    return 0\n"
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        location = caught.exception.location
        self.assertIsNotNone(location)
        expected = source.index("= )") + 2
        self.assertEqual(location.start_char, expected)
        self.assertEqual(location.line, 2)
        self.assertEqual(location.start_utf8, len(source[:expected].encode("utf-8")))

    def test_muhammad_is_a_separate_prophetic_reference_node(self):
        source = 'fn main() -> Int:\n    مُحَمَّد\n    return 7\n'
        ast = parse_native_v04(source, "ar")
        self.assertEqual(len(ast.sacred_references), 1)
        self.assertEqual(ast.sacred_references[0].category, "PROPHET_NAME_NOT_ASMA_UL_HUSNA")
        self.assertEqual(ast.sacred_references[0].stable_id, "ATOM.SACRED.PROPHET-MUHAMMAD-001")

    def test_strings_and_comments_do_not_create_sacred_tokens(self):
        source = '"الرَّحْمَٰنُ" # sacred.asma_001\n'
        self.assertEqual(lex_sacred_v04(source, "ar"), ())
        self.assertEqual(lex_sacred_v04(source, "en"), ())

    def test_harakat_and_bengali_marks_are_not_stripped(self):
        arabic = "الرَّحْمَٰنُ"
        self.assertEqual(lex_sacred_v04(arabic, "ar")[0].text, arabic)
        bengali = "আর-রহমান"
        self.assertEqual(lex_sacred_v04(bengali, "bn")[0].text, bengali)

    def test_nfc_equivalent_alias_lookup_resolves_same_registry_entry(self):
        composed = "আর-রহমান"
        decomposed = unicodedata.normalize("NFD", composed)
        self.assertEqual(resolve_keyword("bn", composed)["stable_id"],
                         resolve_keyword("bn", decomposed)["stable_id"])

    def test_cross_language_alias_collision_is_detected_after_nfc(self):
        import copy
        registry = load_registry()
        bad = copy.deepcopy(registry)
        bad["entries"][1]["aliases"]["en"] = [bad["entries"][0]["aliases"]["ar"][0]]
        errors = validate_alias_collisions(bad)
        self.assertTrue(any("cross-language alias collision" in error for error in errors))

    def test_utf8_byte_column_mapping_for_multibyte_prefix(self):
        source = "ক " + "الرَّحْمَٰنُ"
        token = lex_sacred_v04(source, "ar")[0]
        self.assertEqual(token.column, 5)
        self.assertEqual(token.character_column, 3)
        self.assertEqual(token.start_utf8, len("ক ".encode("utf-8")))

    def test_arabic_harakat_are_not_discarded_during_matching(self):
        vocalized = "الرَّحْمَٰنُ"
        stripped = "الرحمن"
        self.assertEqual(len(lex_sacred_v04(vocalized, "ar")), 1)
        self.assertEqual(lex_sacred_v04(stripped, "ar"), ())

    def test_bidi_controls_are_rejected(self):
        with self.assertRaisesRegex(NativeV04Error, "bidirectional"):
            lex_sacred_v04("safe\u202ename", "en")

    def test_alias_embedded_in_identifier_or_expression_is_rejected(self):
        source = "fn main() -> Int:\n    let x: Int = sacred.asma_001\n    return 0\n"
        with self.assertRaisesRegex(NativeV04Error, "standalone"):
            parse_native_v04(source, "en")

    def test_for_loop_semantics_and_execution_work_in_all_three_frontends(self):
        sources = {
            "en": """fn main() -> Int:
    sacred.asma_001
    let total: Int = 0
    for (let i: Int = 0; i < 5; i = i + 1):
        total = total + i
    if total == 10:
        return total
    else:
        return 0
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    আর-রহমান
    ধরি total: পূর্ণসংখ্যা = ০
    প্রতিবার (ধরি i: পূর্ণসংখ্যা = ০; i < ৫; i = i + ১):
        total = total + i
    যদি total == ১০:
        ফেরত total
    নাহলে:
        ফেরত ০
""",
            "ar": """دالة main() -> عدد_صحيح:
    الرَّحْمَٰنُ
    متغير total: عدد_صحيح = ٠
    لكل (متغير i: عدد_صحيح = ٠; i < ٥; i = i + ١):
        total = total + i
    إذا total == ١٠:
        أرجع total
    وإلا:
        أرجع ٠
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                result, value = execute_native_v04(source, language, entry="main")
                self.assertEqual(value["value"], 10)
                self.assertEqual(len(result.native_ast.sacred_references), 1)
                loop_nodes = [node for fn in result.semantic_result.semantic_ir["functions"]
                              for node in fn["body"] if node["kind"] == "For"]
                self.assertEqual(len(loop_nodes), 1)

    def test_unannotated_int_and_bool_declarations_are_inferred_and_execute(self):
        int_source = "fn main() -> Int:\n    let answer = 40 + 2\n    return answer\n"
        result, value = execute_native_v04(int_source, "en", entry="main")
        self.assertEqual(value["value"], 42)
        self.assertEqual(result.native_ast.inferred_declarations[0]["type"], "Int")
        bool_source = "fn main() -> Int:\n    let enabled = true\n    if enabled:\n        return 42\n    else:\n        return 0\n"
        result, value = execute_native_v04(bool_source, "en", entry="main")
        self.assertEqual(value["value"], 42)
        self.assertEqual(result.native_ast.inferred_declarations[0]["type"], "Bool")

    def test_unannotated_function_call_result_is_inferred(self):
        source = """fn seed() -> Int:
    return 40
fn main() -> Int:
    let answer = seed()
    return answer
"""
        result, value = execute_native_v04(source, "en", entry="main")
        self.assertEqual(value["value"], 40)
        self.assertEqual(result.native_ast.inferred_declarations[0]["type"], "Int")

    def test_unannotated_for_initializer_is_inferred_and_executes_all_languages(self):
        sources = {
            "en": """fn main() -> Int:
    let total: Int = 0
    for (let i = 0; i < 5; i = i + 1):
        total = total + i
    return total
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি total: পূর্ণসংখ্যা = ০
    প্রতিবার (ধরি i = ০; i < ৫; i = i + ১):
        total = total + i
    ফেরত total
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير total: عدد_صحيح = ٠
    لكل (متغير i = ٠; i < ٥; i = i + ١):
        total = total + i
    أرجع total
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                result, value = execute_native_v04(source, language, entry="main")
                self.assertEqual(value["value"], 10)
                self.assertEqual(result.native_ast.inferred_declarations[0]["inference"], "for_initializer")
                self.assertEqual(result.native_ast.inferred_declarations[0]["type"], "Int")

    def test_call_result_inference_and_nested_shadowing_execute_in_all_languages(self):
        sources = {
            "en": """fn inc(x: Int) -> Int:
    return x + 1
fn main() -> Int:
    let total = inc(1)
    if true:
        let inner_total = total + 1
        return inner_total
    else:
        return 0
""",
            "bn": """কাজ inc(x: পূর্ণসংখ্যা) -> পূর্ণসংখ্যা:
    ফেরত x + 1
কাজ main() -> পূর্ণসংখ্যা:
    ধরি total = inc(1)
    যদি সত্য:
        ধরি inner_total = total + 1
        ফেরত inner_total
    নাহলে:
        ফেরত ০
""",
            "ar": """دالة inc(x: عدد_صحيح) -> عدد_صحيح:
    أرجع x + ١
دالة main() -> عدد_صحيح:
    متغير total = inc(١)
    إذا صحيح:
        متغير inner_total = total + ١
        أرجع inner_total
    وإلا:
        أرجع ٠
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                result, value = execute_native_v04(source, language, entry="main")
                self.assertEqual(value["value"], 3)
                self.assertEqual(result.native_ast.inferred_declarations[0]["type"], "Int")

    def test_nested_scope_shadowing_is_preserved_in_semantic_ir_all_languages(self):
        from mx.semantic_core_v04 import analyze_native
        sources = {
            "en": """fn main() -> Int:
    let value: Int = 1
    if true:
        let value: Int = 2
        return value
    else:
        return value
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি value: পূর্ণসংখ্যা = ১
    যদি সত্য:
        ধরি value: পূর্ণসংখ্যা = ২
        ফেরত value
    নাহলে:
        ফেরত value
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير value: عدد_صحيح = ١
    إذا صحيح:
        متغير value: عدد_صحيح = ٢
        أرجع value
    وإلا:
        أرجع value
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                native = parse_native_v04(source, language)
                semantic = analyze_native(native.executable_source, language)
                declarations = [item for item in semantic.declarations if item.name == "value"]
                self.assertEqual(len(declarations), 2)
                self.assertNotEqual(declarations[0].declaration_id,
                                    declarations[1].declaration_id)

    def test_while_loop_flow_executes_in_all_three_languages(self):
        sources = {
            "en": """fn main() -> Int:
    let total: Int = 0
    let i: Int = 0
    while i < 3:
        total = total + i
        i = i + 1
    return total
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি total: পূর্ণসংখ্যা = ০
    ধরি i: পূর্ণসংখ্যা = ০
    যতক্ষণ i < ৩:
        total = total + i
        i = i + ১
    ফেরত total
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير total: عدد_صحيح = ٠
    متغير i: عدد_صحيح = ٠
    طالما i < ٣:
        total = total + i
        i = i + ١
    أرجع total
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                _, value = execute_native_v04(source, language, entry="main")
                self.assertEqual(value["value"], 3)

    def test_multiple_semantic_errors_are_recovered_in_all_languages(self):
        sources = {
            "en": """fn main() -> Int:
    let a: Int = true
    let b: Bool = 1
    return 0
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি a: পূর্ণসংখ্যা = সত্য
    ধরি b: বুলিয়ান = ১
    ফেরত ০
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير a: عدد_صحيح = صحيح
    متغير b: منطقي = ١
    أرجع ٠
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                with self.assertRaises(NativeV04Error) as caught:
                    parse_native_v04(source, language)
                self.assertEqual(len(caught.exception.diagnostics), 2)
                self.assertEqual(
                    [item.location.line for item in caught.exception.diagnostics],
                    [2, 3],
                )

    def test_uninitialized_declarations_are_explicitly_diagnosed_all_languages(self):
        sources = {
            "en": "fn main() -> Int:\n    let missing: Int\n    return 0\n",
            "bn": "কাজ main() -> পূর্ণসংখ্যা:\n    ধরি missing: পূর্ণসংখ্যা\n    ফেরত ০\n",
            "ar": "دالة main() -> عدد_صحيح:\n    متغير missing: عدد_صحيح\n    أرجع ٠\n",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                with self.assertRaises(NativeV04Error) as caught:
                    parse_native_v04(source, language)
                self.assertEqual(caught.exception.code, "V04-FLOW-UNINITIALIZED-001")
                self.assertEqual(caught.exception.location.line, 2)

    def test_mutable_variable_update_type_conflict_is_rejected(self):
        source = """fn main() -> Int:
    let count = 1
    count = true
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        self.assertIn("V04-TYPE-ASSIGN-001",
                      {item.code for item in caught.exception.diagnostics})

    def test_unannotated_string_is_inferred_but_backend_reports_unsupported(self):
        source = 'fn main() -> Int:\n    let label = "mx"\n    return 1\n'
        ast = parse_native_v04(source, "en")
        self.assertEqual(ast.inferred_declarations[0]["type"], "String")
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertEqual(caught.exception.code, "V04-BACKEND-UNSUPPORTED")

    def test_unannotated_declaration_without_inferable_expression_is_diagnostic(self):
        source = "fn main() -> Int:\n    let value = unknown_name\n    return 1\n"
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        self.assertEqual(caught.exception.code, "V04-INFERENCE-001")

    def test_function_return_type_and_definite_return_are_validated(self):
        wrong_type = "fn main() -> Int:\n    return true\n"
        missing_return = "fn main() -> Int:\n    if true:\n        return 1\n"
        with self.assertRaises(NativeV04Error):
            parse_native_v04(wrong_type, "en")
        with self.assertRaises(NativeV04Error):
            parse_native_v04(missing_return, "en")

    def test_for_loop_rejects_immutable_initializer_update(self):
        source = """fn main() -> Int:
    const limit: Int = 3
    for (let i: Int = 0; i < limit; limit = limit + 1):
        return i
    return 0
"""
        with self.assertRaises(NativeV04Error):
            compile_native_v04(source, "en", entry="main")

    def test_sacred_names_are_metadata_not_reserved_identifiers(self):
        source = "fn main() -> Int:\n    let الرَّحْمَٰنُ: Int = 42\n    return الرَّحْمَٰنُ\n"
        # The registered alias is recognized as a sacred token in lexical
        # classification, so source use must be explicit as a reference node.
        with self.assertRaises(NativeV04Error):
            parse_native_v04(source, "ar")

    def test_semantic_pipeline_collects_multiple_independent_type_errors(self):
        source = """fn main() -> Int:
    let first: Int = true
    let second: Bool = 7
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertEqual(len(caught.exception.diagnostics), 2)
        self.assertTrue(all(item.phase == "semantic"
                            for item in caught.exception.diagnostics))

    def test_semantic_pipeline_suppresses_invalid_binding_cascade_only(self):
        source = """fn main() -> Int:
    let broken: Int = missing
    let dependent: Int = broken + 1
    let independent: Int = missing_again
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertEqual(len(caught.exception.diagnostics), 2)
        self.assertEqual([item.phase for item in caught.exception.diagnostics],
                         ["semantic", "semantic"])

    def test_parser_failure_is_exposed_as_canonical_parser_diagnostic(self):
        source = "fn main() -> Int:\n    let item: Int = )\n    return 0\n"
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        self.assertEqual(caught.exception.phase, "parser")
        self.assertEqual(len(caught.exception.diagnostics), 1)
        self.assertEqual(caught.exception.diagnostics[0].phase, "parser")

    def test_definite_assignment_merges_both_if_else_branches(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        result = 11
    else:
        result = 22
    return result
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")
        self.assertTrue(result.mxbc_v2)

    def test_definite_assignment_rejects_only_one_branch_assignment(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        result = 11
    else:
        let unused: Int = 0
    return result
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertTrue(any(item.code == "V04-FLOW-UNINITIALIZED-001"
                            for item in caught.exception.diagnostics))

    def test_definite_assignment_rejects_neither_branch_assignment(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        let left: Int = 1
    else:
        let right: Int = 2
    return result
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertTrue(any(item.code == "V04-FLOW-UNINITIALIZED-001"
                            for item in caught.exception.diagnostics))

    def test_nested_if_else_assignment_is_merged_conservatively(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        if false:
            result = 1
        else:
            result = 2
    else:
        result = 3
    return result
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")

    def test_zero_iteration_while_does_not_prove_assignment(self):
        source = """fn main() -> Int:
    let result: Int
    while false:
        result = 9
    return result
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertTrue(any(item.code == "V04-FLOW-UNINITIALIZED-001"
                            for item in caught.exception.diagnostics))

    def test_uninitialized_declaration_is_preserved_in_typed_ast(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        result = 1
    else:
        result = 2
    return result
"""
        parsed = parse_native_v04(source, "en")
        declaration = parsed.canonical_program.functions[0].body[0]
        self.assertIsNone(declaration.value)

    def test_branch_definite_assignment_executes_in_english_bengali_and_arabic(self):
        sources = {
            "en": """fn main() -> Int:
    let result: Int
    if 1 == 1:
        result = 11
    else:
        result = 22
    return result
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি result: পূর্ণসংখ্যা
    যদি ১ == ১:
        result = ১১
    নাহলে:
        result = ২২
    ফেরত result
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير result: عدد_صحيح
    إذا ١ == ١:
        result = ١١
    وإلا:
        result = ٢٢
    أرجع result
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                result = compile_native_v04(source, language, entry="main")
                self.assertEqual(result.compiler_result, "SUCCESS")
                self.assertEqual(result.verification_result, "MXBC_V2_VERIFIED")

    def test_parser_error_after_arabic_sacred_reference_maps_to_original_source(self):
        source = """fn main() -> Int:
    الرَّحْمَٰنُ
    let total = 1
    let broken: Int = )
    return total
"""
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "ar")
        location = caught.exception.location
        expected = source.index("= )") + 2
        self.assertEqual(location.start_char, expected)
        self.assertEqual(location.start_utf8, len(source[:expected].encode("utf-8")))
        self.assertEqual(location.line, 4)

    def test_semantic_diagnostic_maps_through_inference_and_arabic_source(self):
        source = """fn main() -> Int:
    الرَّحْمَٰنُ
    let inferred = 1
    let broken: Int = true
    return inferred
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "ar", entry="main")
        diagnostic = next(item for item in caught.exception.diagnostics
                          if item.code == "V04-TYPE-DECLARATION-001")
        expected = source.index("let broken")
        self.assertEqual(diagnostic.location.start_char, expected)
        self.assertEqual(diagnostic.location.start_utf8,
                         len(source[:expected].encode("utf-8")))
        self.assertEqual(diagnostic.location.line, 4)

    def test_nfd_bengali_source_normalizes_and_preserves_original_offsets(self):
        decomposed_comment = unicodedata.normalize("NFD", "বাংলা কিঁ")
        source = ("fn main() -> Int:\n    # " + decomposed_comment +
                  "\n    let broken: Int = true\n    return 0\n")
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        diagnostic = next(item for item in caught.exception.diagnostics
                          if item.code == "V04-TYPE-DECLARATION-001")
        expected = source.index("let broken")
        self.assertEqual(diagnostic.location.start_char, expected)
        self.assertEqual(diagnostic.location.start_utf8,
                         len(source[:expected].encode("utf-8")))
        self.assertEqual(diagnostic.location.line, 3)

    def test_function_without_return_is_rejected_by_parser_return_analysis(self):
        source = """fn main() -> Int:
    let value: Int = 2
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertEqual(caught.exception.phase, "parser")
        self.assertEqual(caught.exception.code, "V04-PARSE-002")

    def test_unreachable_statement_after_return_is_diagnosed(self):
        source = """fn main() -> Int:
    return 1
    let unreachable: Int = 2
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertIn("V04-FLOW-UNREACHABLE-001",
                      {item.code for item in caught.exception.diagnostics})

    def test_both_if_else_branches_return_completes_function(self):
        source = """fn main() -> Int:
    if true:
        return 1
    else:
        return 2
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")

    def test_inference_and_semantic_phases_share_one_canonical_collector(self):
        from mx.ast_v2 import Program, Function, Let, TypeName, IntLiteral, BoolLiteral, Return
        from mx.ast_v2 import SourceSpan
        from mx.diagnostics_v04 import DiagnosticBagV04
        from mx.semantic_diagnostics_v04 import collect_semantic_diagnostics_v04
        from mx.source_map_v04 import SourceMapV04

        span = SourceSpan(0, 1, 1, 1, 1, 2)
        program = Program((Function(
            "main", (), TypeName("Int", span),
            (Let("bad", TypeName("Int", span), BoolLiteral(True, span), span),
             Return(IntLiteral(0, span), span)), span),), span)
        bag = DiagnosticBagV04()
        bag.add("V04-PARSE-002", "syntax", "independent parser failure",
                phase="parser")
        bag.add("V04-INFERENCE-001", "inference", "independent inference failure",
                phase="inference")
        diagnostics = collect_semantic_diagnostics_v04(
            program, SourceMapV04.identity("x"), diagnostic_bag=bag
        )
        self.assertEqual({item.phase for item in diagnostics},
                         {"parser", "inference", "semantic"})

    def test_repeated_identifiers_do_not_shift_semantic_original_location(self):
        source = """fn main() -> Int:
    let repeated = 1
    let second = repeated
    let third = repeated
    let broken: Int = true
    return repeated
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        diagnostic = next(item for item in caught.exception.diagnostics
                          if item.code == "V04-TYPE-DECLARATION-001")
        expected = source.index("let broken")
        self.assertEqual(diagnostic.location.start_char, expected)
        self.assertEqual(diagnostic.location.line, 5)

    def test_lowering_error_at_source_beginning_maps_to_original_offset_zero(self):
        source = "@fn main() -> Int:\n    return 1\n"
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        self.assertEqual(caught.exception.phase, "parser")
        self.assertIsNotNone(caught.exception.location)
        self.assertEqual(caught.exception.location.start_char, 0)
        self.assertEqual(caught.exception.location.start_utf8, 0)

    def test_parser_error_at_source_end_maps_to_original_end(self):
        source = "fn main() -> Int:\n    let value: Int ="
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        self.assertEqual(caught.exception.phase, "parser")
        self.assertIsNotNone(caught.exception.location)
        self.assertEqual(caught.exception.location.start_char, len(source))
        self.assertEqual(caught.exception.location.start_utf8,
                         len(source.encode("utf-8")))

    def test_statically_true_for_condition_proves_one_body_assignment(self):
        source = """fn main() -> Int:
    let result: Int
    for (let index: Int = 0; index < 1; index = index + 1):
        result = 42
    return result
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")

    def test_statically_false_for_condition_does_not_prove_assignment(self):
        source = """fn main() -> Int:
    let result: Int
    for (let index: Int = 0; index < 0; index = index + 1):
        result = 42
    return result
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertIn("V04-FLOW-UNINITIALIZED-001",
                      {item.code for item in caught.exception.diagnostics})

    def test_branch_type_conflict_reports_primary_error_without_uninitialized_cascade(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        result = 1
    else:
        result = true
    return result
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        codes = [item.code for item in caught.exception.diagnostics]
        self.assertIn("V04-TYPE-ASSIGN-001", codes)
        self.assertNotIn("V04-FLOW-UNINITIALIZED-001", codes)

    def test_untyped_late_declaration_infers_from_consistent_branch_assignments(self):
        source = """fn main() -> Int:
    let result
    if true:
        result = 11
    else:
        result = 22
    return result
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")
        self.assertTrue(any(item["name"] == "result"
                            and item["type"] == "Int"
                            and item["inference"] == "branch_assignments"
                            for item in result.native_ast.inferred_declarations))

    def test_untyped_late_declaration_rejects_branch_type_conflict(self):
        source = """fn main() -> Int:
    let result
    if true:
        result = 11
    else:
        result = true
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertIn("V04-INFERENCE-BRANCH-CONFLICT-001",
                      {item.code for item in caught.exception.diagnostics})

    def test_untyped_late_declaration_with_one_missing_branch_is_not_definitely_assigned(self):
        source = """fn main() -> Int:
    let result
    if true:
        result = 11
    else:
        let other: Int = 2
    return result
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertIn("V04-FLOW-UNINITIALIZED-001",
                      {item.code for item in caught.exception.diagnostics})

    def test_untyped_late_declaration_infers_function_result_from_forward_signature(self):
        source = """fn main() -> Int:
    let result
    if true:
        result = make_value()
    else:
        result = 2
    return result
fn make_value() -> Int:
    return 9
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")

    def test_untyped_late_declaration_supports_mutable_update_inference(self):
        source = """fn main() -> Int:
    let value
    value = 1
    value = value + 1
    return value
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")

    def test_conditional_expression_infers_common_branch_type_and_executes(self):
        true_source = """fn main() -> Int:
    let value = true ? 11 : 22
    return value
"""
        false_source = """fn main() -> Int:
    let value = false ? 11 : 22
    return value
"""
        true_result, true_execution = execute_native_v04(true_source, "en", entry="main")
        false_result, false_execution = execute_native_v04(false_source, "en", entry="main")
        self.assertEqual(true_execution["value"], 11)
        self.assertEqual(false_execution["value"], 22)
        self.assertTrue(any(item["name"] == "value"
                            and item["inference"] == "branch_assignments"
                            for item in true_result.native_ast.inferred_declarations))

    def test_conditional_expression_rejects_incompatible_branch_types(self):
        source = """fn main() -> Int:
    let value = true ? 11 : false
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertIn("V04-INFERENCE-BRANCH-CONFLICT-001",
                      {item.code for item in caught.exception.diagnostics})

    def test_conditional_inference_diagnostic_maps_to_original_false_branch(self):
        source = """fn main() -> Int:
    let value = true ? 1 : false
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        diagnostic = next(item for item in caught.exception.diagnostics
                          if item.code == "V04-INFERENCE-BRANCH-CONFLICT-001")
        self.assertEqual(diagnostic.location.start_char, source.index("false"))
        self.assertEqual(diagnostic.location.start_utf8,
                         len(source[:source.index("false")].encode("utf-8")))

    def test_same_multiple_semantic_errors_are_collected_in_all_three_languages(self):
        sources = {
            "en": """fn main() -> Int:
    let first: Int = "one"
    let second: Int = "two"
    return 0
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি first: পূর্ণসংখ্যা = "one"
    ধরি second: পূর্ণসংখ্যা = "two"
    ফেরত 0
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير first: عدد_صحيح = "one"
    متغير second: عدد_صحيح = "two"
    أرجع 0
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                with self.assertRaises(NativeV04Error) as caught:
                    parse_native_v04(source, language)
                self.assertEqual(len(caught.exception.diagnostics), 2)
                self.assertTrue(all(item.phase == "semantic"
                                    for item in caught.exception.diagnostics))

    def test_conditional_expression_type_inference_runs_in_all_three_languages(self):
        sources = {
            "en": """fn main() -> Int:
    let value = 1 == 1 ? 11 : 22
    return value
""",
            "bn": """কাজ main() -> পূর্ণসংখ্যা:
    ধরি value = ১ == ১ ? ১১ : ২২
    ফেরত value
""",
            "ar": """دالة main() -> عدد_صحيح:
    متغير value = ١ == ١ ? ١١ : ٢٢
    أرجع value
""",
        }
        for language, source in sources.items():
            with self.subTest(language=language):
                result = compile_native_v04(source, language, entry="main")
                self.assertEqual(result.compiler_result, "SUCCESS")

    def test_guaranteed_for_loop_body_return_makes_following_statement_unreachable(self):
        source = """fn main() -> Int:
    for (let index: Int = 0; index < 1; index = index + 1):
        return 42
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertIn("V04-FLOW-UNREACHABLE-001",
                      {item.code for item in caught.exception.diagnostics})


    def test_definite_assignment_ignores_if_branch_that_returns_before_join(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        return 1
    else:
        result = 2
    return result
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")

    def test_definite_assignment_ignores_else_branch_that_returns_before_join(self):
        source = """fn main() -> Int:
    let result: Int
    if true:
        result = 2
    else:
        return 1
    return result
"""
        result = compile_native_v04(source, "en", entry="main")
        self.assertEqual(result.compiler_result, "SUCCESS")


    def test_parser_recovers_and_collects_two_independent_statement_errors(self):
        source = """fn main() -> Int:
    let first: Int = )
    let second: Int = (
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            parse_native_v04(source, "en")
        parser_diagnostics = [
            item for item in caught.exception.diagnostics
            if item.phase == "parser"
        ]
        self.assertEqual(len(parser_diagnostics), 2)
        self.assertEqual(
            [item.location.line for item in parser_diagnostics],
            [2, 3],
        )

    def test_parser_and_semantic_diagnostics_share_one_pipeline_result(self):
        source = """fn main() -> Int:
    let malformed: Int = )
    let wrong: Int = true
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        phases = {item.phase for item in caught.exception.diagnostics}
        self.assertIn("parser", phases)
        self.assertIn("semantic", phases)
        self.assertIn("V04-TYPE-DECLARATION-001",
                      {item.code for item in caught.exception.diagnostics})


    def test_inference_reports_three_independent_unknown_declarations(self):
        source = """fn main() -> Int:
    let first = missing_first
    let second = missing_second
    let third = missing_third
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        inference_diagnostics = [
            item for item in caught.exception.diagnostics
            if item.phase == "inference"
        ]
        self.assertEqual(len(inference_diagnostics), 3)
        self.assertEqual(
            {item.symbol for item in inference_diagnostics},
            {"first", "second", "third"},
        )

    def test_inference_suppresses_dependent_unknown_type_cascade(self):
        source = """fn main() -> Int:
    let root = missing_value
    let dependent = root
    return 0
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        inference_diagnostics = [
            item for item in caught.exception.diagnostics
            if item.phase == "inference"
        ]
        self.assertEqual(len(inference_diagnostics), 1)
        self.assertEqual(inference_diagnostics[0].symbol, "root")


    def test_one_invalid_inference_does_not_hide_valid_declarations_or_emit_artifact(self):
        source = """fn main() -> Int:
    let invalid = missing_value
    let valid = 42
    return valid
"""
        with self.assertRaises(NativeV04Error) as caught:
            compile_native_v04(source, "en", entry="main")
        self.assertEqual(caught.exception.phase, "inference")
        self.assertEqual(
            [item.symbol for item in caught.exception.diagnostics
             if item.phase == "inference"],
            ["invalid"],
        )
        self.assertFalse(hasattr(caught.exception, "mxbc_v2"))


if __name__ == "__main__":
    unittest.main()
