import unittest
from pathlib import Path

from mx.semantic_core_v06 import (
    analyze_source_v06, compile_source_v06, execute_source_v06,
    SemanticCoreV06Error, TYPE_IDS,
)
from mx.runtime_mxbc_v2 import run_mxbc_v2

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = {
    "en": (ROOT / "examples/semantic_core_v06/english.atom").read_text(encoding="utf-8"),
    "bn": (ROOT / "examples/semantic_core_v06/bengali.atom").read_text(encoding="utf-8"),
    "ar": (ROOT / "examples/semantic_core_v06/arabic.atom").read_text(encoding="utf-8"),
}


class NativeSemanticCoreV06Tests(unittest.TestCase):
    def test_multilingual_corpus_has_same_node_binding_scope_type_and_artifact_identity(self):
        builds = {lang: compile_source_v06(source, lang) for lang, source in FIXTURES.items()}
        self.assertEqual(len({b.semantic_digest for b in builds.values()}), 1)
        self.assertEqual(len({b.typed_ir_digest for b in builds.values()}), 1)
        self.assertEqual(len({b.artifact_digest for b in builds.values()}), 1)
        self.assertEqual(len({tuple(x["node_id"] for x in b.semantic_model["nodes"])
                              for b in builds.values()}), 1)
        self.assertEqual(len({tuple(x["binding_id"] for x in b.semantic_model["bindings"])
                              for b in builds.values()}), 1)
        self.assertEqual(len({tuple(x["scope_id"] for x in b.semantic_model["scopes"])
                              for b in builds.values()}), 1)
        self.assertTrue(all(any(n["kind"] == "Program" for n in b.semantic_model["nodes"])
                            for b in builds.values()))
        self.assertTrue(all(any(n["kind"] == "Block" for n in b.semantic_model["nodes"])
                            for b in builds.values()))
        self.assertTrue(all(b.verified_cfg is not None for b in builds.values()))
        for build in builds.values():
            instruction_count = sum(len(block.instructions) + 1
                                     for fn in build.verified_cfg.functions for block in fn.blocks)
            self.assertEqual(len(build.source_map), instruction_count)
            self.assertEqual([item["mxbc_instruction_index"] for item in build.source_map], list(range(instruction_count)))
            self.assertTrue(all(item["source_span"] is not None for item in build.source_map))
            known_nodes = {item["node_id"] for item in build.provenance if "node_id" in item}
            self.assertTrue(all(item["node_id"] in known_nodes for item in build.source_map))
        for build in builds.values():
            nodes = build.semantic_model["nodes"]
            self.assertTrue(any(n["kind"] == "VariableDeclaration" and "initializer" in n["path"] for n in nodes))
            self.assertTrue(any(n["kind"] == "Assignment" and "update" in n["path"] for n in nodes))
            node_provenance = [p for p in build.provenance if "node_id" in p]
            self.assertEqual(len(node_provenance), len(nodes))
        for language, source in FIXTURES.items():
            build, result = execute_source_v06(source, language)
            self.assertEqual(result["value"], 7)
            self.assertEqual(build.verification, "MXBC_V2_VERIFIED")

    def test_source_spelling_is_provenance_not_semantic_identity(self):
        original = FIXTURES["en"]
        renamed = original.replace("increment", "add_one").replace("value", "operand")
        renamed = renamed.replace("main", "entry_point").replace("total", "accumulator")
        renamed = renamed.replace("index", "cursor")
        first = analyze_source_v06(original, "en")
        second = analyze_source_v06(renamed, "en")
        self.assertEqual(first["semantic_digest"], second["semantic_digest"])
        self.assertNotEqual(first["provenance_digest"], second["provenance_digest"])
        self.assertNotEqual(first["source_sha256"], second["source_sha256"])

    def test_location_changes_provenance_but_not_semantics(self):
        source = FIXTURES["en"]
        first = analyze_source_v06(source, "en")
        second = analyze_source_v06("# source location shift\n" + source, "en")
        self.assertEqual(first["semantic_digest"], second["semantic_digest"])
        self.assertNotEqual(first["provenance_digest"], second["provenance_digest"])

    def test_mixed_language_reserved_words_are_rejected(self):
        mixed = "কাজ main() -> পূর্ণসংখ্যা { return 42 }"
        with self.assertRaises(SemanticCoreV06Error):
            compile_source_v06(mixed, "bn")
        with self.assertRaises(SemanticCoreV06Error):
            compile_source_v06(FIXTURES["bn"], "en")

    def test_type_ids_are_stable_and_explicit(self):
        self.assertEqual(TYPE_IDS["Int"], analyze_source_v06(FIXTURES["en"])["semantic_model"]["types"][0]["type_id"])
        self.assertNotEqual(TYPE_IDS["Int"], TYPE_IDS["Bool"])

    def test_invalid_condition_is_rejected_before_artifact_exists(self):
        bad = """fn main() -> Int {
  if (1) { return 1 } else { return 0 }
}
"""
        with self.assertRaises(SemanticCoreV06Error):
            compile_source_v06(bad, "en")

    def test_undefined_name_and_scope_escape_are_rejected(self):
        bad = """fn main(flag: Bool) -> Int {
  if (flag) {
    let hidden: Int = 7
  } else {
    let other: Int = 0
  }
  return hidden
}
"""
        with self.assertRaises(SemanticCoreV06Error):
            compile_source_v06(bad, "en")
        missing = "fn main() -> Int { return absent }"
        with self.assertRaises(SemanticCoreV06Error):
            compile_source_v06(missing, "en")

    def test_identifier_mutation_corpus_preserves_semantic_identity(self):
        source = FIXTURES["en"]
        mutations = (
            (("increment", "add_one"), ("value", "operand"), ("main", "entry_point"),
             ("total", "accumulator"), ("index", "cursor"), ("extra", "counter")),
            (("increment", "step"), ("value", "n"), ("main", "run"),
             ("total", "result"), ("index", "i"), ("extra", "j")),
        )
        expected = analyze_source_v06(source, "en")["semantic_digest"]
        for replacements in mutations:
            mutated = source
            for old_name, new_name in replacements:
                mutated = mutated.replace(old_name, new_name)
            with self.subTest(replacements=replacements):
                self.assertEqual(analyze_source_v06(mutated, "en")["semantic_digest"], expected)

    def test_generated_identifier_property_corpus(self):
        source = FIXTURES["en"]
        expected = analyze_source_v06(source, "en")["semantic_digest"]
        for index in range(20):
            mutated = source
            replacements = (
                ("increment", f"step_{index}"),
                ("value", f"arg_{index}"),
                ("main", f"entry_{index}"),
                ("total", f"sum_{index}"),
                ("index", f"cursor_{index}"),
                ("extra", f"counter_{index}"),
            )
            for old_name, new_name in replacements:
                mutated = mutated.replace(old_name, new_name)
            with self.subTest(index=index):
                self.assertEqual(analyze_source_v06(mutated, "en")["semantic_digest"], expected)

    def test_semantic_operator_mutations_change_digest(self):
        source = FIXTURES["en"]
        changed_arithmetic = source.replace("value + 1", "value - 1")
        changed_comparison = source.replace("total == 7", "total > 7")
        expected = analyze_source_v06(source, "en")["semantic_digest"]
        self.assertNotEqual(analyze_source_v06(changed_arithmetic, "en")["semantic_digest"], expected)
        self.assertNotEqual(analyze_source_v06(changed_comparison, "en")["semantic_digest"], expected)

    def test_string_remains_unsupported_in_v06(self):
        bad = 'fn main() -> Int { let text: String = "hello" return 42 }'
        with self.assertRaises(SemanticCoreV06Error):
            compile_source_v06(bad, "en")

    def test_mutation_corpus_keeps_digests_deterministic(self):
        source = FIXTURES["en"]
        for prefix in ("", "# comment\n", "\n# another comment\n"):
            with self.subTest(prefix=prefix):
                self.assertEqual(
                    analyze_source_v06(source, "en")["semantic_digest"],
                    analyze_source_v06(prefix + source, "en")["semantic_digest"],
                )

    def test_atom_written_operator_type_checker_executes(self):
        component = (ROOT / "examples/self_hosting_v06/operator_type_checker.atom").read_text(encoding="utf-8")
        build = compile_source_v06(component, "en", entry="infer_binary_result_type")
        self.assertEqual(run_mxbc_v2(build.mxbc, args=(1, 1, 1))["value"], 1)
        self.assertEqual(run_mxbc_v2(build.mxbc, args=(1, 1, 2))["value"], 0)
        self.assertEqual(run_mxbc_v2(build.mxbc, args=(5, 1, 1))["value"], 2)
        self.assertEqual(run_mxbc_v2(build.mxbc, args=(5, 1, 2))["value"], 0)
        self.assertEqual(run_mxbc_v2(build.mxbc, args=(6, 1, 1))["value"], 2)
        self.assertEqual(run_mxbc_v2(build.mxbc, args=(9, 1, 1))["value"], 0)


if __name__ == "__main__":
    unittest.main()
