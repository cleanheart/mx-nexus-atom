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
        build = compile_source_v06(source, "en", entry="validate_function_contract")
        self.assertIs(run_mxbc_v2(build.mxbc, args=(2, 2, 1, 1))["value"], True)
        self.assertIs(run_mxbc_v2(build.mxbc, args=(1, 2, 1, 1))["value"], False)
        self.assertIs(run_mxbc_v2(build.mxbc, args=(2, 2, 1, 2))["value"], False)


if __name__ == "__main__":
    unittest.main()
