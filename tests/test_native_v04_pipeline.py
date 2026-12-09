import unittest
import unicodedata

from mx.native_v04_pipeline import (
    lex_sacred_v04, parse_native_v04, compile_native_v04, execute_native_v04,
    NativeV04Error,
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
        self.assertTrue(result.mxbc_v2)
        executed, value = execute_native_v04(source, "en", entry="main")
        self.assertEqual(value["value"], 42)
        self.assertEqual(executed.semantic_result.semantic_digest, result.semantic_result.semantic_digest)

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

    def test_bidi_controls_are_rejected(self):
        with self.assertRaisesRegex(NativeV04Error, "bidirectional"):
            lex_sacred_v04("safe\u202ename", "en")

    def test_alias_embedded_in_identifier_or_expression_is_rejected(self):
        source = "fn main() -> Int:\n    let x: Int = sacred.asma_001\n    return 0\n"
        with self.assertRaisesRegex(NativeV04Error, "standalone"):
            parse_native_v04(source, "en")

    def test_sacred_names_are_metadata_not_reserved_identifiers(self):
        source = "fn main() -> Int:\n    let الرَّحْمَٰنُ: Int = 42\n    return الرَّحْمَٰنُ\n"
        # The registered alias is recognized as a sacred token in lexical
        # classification, so source use must be explicit as a reference node.
        with self.assertRaises(NativeV04Error):
            parse_native_v04(source, "ar")


if __name__ == "__main__":
    unittest.main()
