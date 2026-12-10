import unittest

from mx.semantic_core_v05 import (
    compile_source, execute_source, SemanticCoreV05Error,
)

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "bn": (ROOT / "examples/semantic_core_v05/bengali.atom").read_text(encoding="utf-8"),
    "ar": (ROOT / "examples/semantic_core_v05/arabic.atom").read_text(encoding="utf-8"),
    "en": (ROOT / "examples/semantic_core_v05/english.atom").read_text(encoding="utf-8"),
}


class NativeSemanticCoreV05Tests(unittest.TestCase):
    def test_three_frontends_have_identical_canonical_semantics_and_execution(self):
        builds = {lang: compile_source(src, lang) for lang, src in SOURCES.items()}
        digests = {build.semantic_digest for build in builds.values()}
        self.assertEqual(len(digests), 1)
        typed_digests = {build.typed_ir_digest for build in builds.values()}
        self.assertEqual(len(typed_digests), 1)
        artifacts = {build.mxbc for build in builds.values()}
        self.assertEqual(len(artifacts), 1)
        for lang, source in SOURCES.items():
            build, result = execute_source(source, lang)
            self.assertEqual(build.verification, "MXBC_V2_VERIFIED")
            self.assertEqual(result["value"], 42)

    def test_source_comments_and_alpha_renaming_do_not_change_semantic_identity(self):
        original = SOURCES["en"]
        renamed = """# translated spelling and local names are not identity
fn sum_values(left: Int, right: Int) -> Int {
  return left + right
}
fn entry_point() -> Int {
  let answer: Int = sum_values(20, 22)
  return answer
}
"""
        self.assertEqual(compile_source(original).semantic_digest,
                         compile_source(renamed).semantic_digest)

    def test_digest_is_deterministic_and_has_no_source_location_dependency(self):
        first = compile_source(SOURCES["bn"], "bn")
        second = compile_source("# comment\n" + SOURCES["bn"], "bn")
        self.assertEqual(first.semantic_digest, second.semantic_digest)
        self.assertEqual(first.typed_ir_digest, second.typed_ir_digest)
        self.assertEqual(first.mxbc, second.mxbc)

    def test_invalid_type_program_is_rejected_before_artifact_creation(self):
        bad = """fn main() -> Int {
  let answer: Int = true
  return answer
}
"""
        with self.assertRaises(SemanticCoreV05Error):
            compile_source(bad)

    def test_semantic_error_preserves_original_source_span(self):
        bad = "fn main() -> Int {\\n    let answer: Int = true\\n    return 0\\n}\\n"
        with self.assertRaises(SemanticCoreV05Error) as caught:
            compile_source(bad, "en")
        self.assertEqual(caught.exception.category, "type")
        self.assertIsNotNone(caught.exception.span)
        self.assertEqual(caught.exception.span.line, 2)
        self.assertEqual(bad[ caught.exception.span.start_offset : caught.exception.span.end_offset ], "true")

    def test_undefined_name_is_rejected(self):
        bad = "fn main() -> Int { return missing }"
        with self.assertRaises(SemanticCoreV05Error):
            compile_source(bad)

    def test_language_mode_must_be_explicit_and_foreign_reserved_words_rejected(self):
        with self.assertRaises(SemanticCoreV05Error):
            compile_source(SOURCES["en"], "auto")
        mixed = "কাজ main() -> পূর্ণসংখ্যা { return 42 }"
        with self.assertRaises(SemanticCoreV05Error):
            compile_source(mixed, "bn")

    def test_branch_local_binding_cannot_escape_its_scope(self):
        bad = """fn main() -> Int {\n  if true {\n    let hidden: Int = 7\n    return hidden\n  } else {\n    return 0\n  }\n}\n"""
        with self.assertRaises(SemanticCoreV05Error):
            compile_source(bad, "en")

    def test_string_backend_remains_explicitly_unsupported(self):
        source = 'fn main() -> Int { let text: String = "hello"; return 42 }'
        with self.assertRaises(SemanticCoreV05Error):
            compile_source(source, "en")


if __name__ == "__main__":
    unittest.main()
