"""Acceptance tests for semantic identity, generated execution and graph/provenance guards."""
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

from mx.semantic_identity_v08 import (
    analyze_identity_v08, canonical_deserialize, canonical_serialize,
    SemanticIdentityError,
)
from mx.semantic_core_v06 import compile_source_v06
from mx.runtime_mxbc_v2 import run_mxbc_v2
from mx.graph_hardening_v08 import (
    GraphValidationError, strongly_connected_components, reject_recursive_graph,
    validate_instruction_provenance,
)
from mx.bytecode_v2 import decode_mxbc_v2
from mx.frontends_v03 import parse_multilingual, canonical_ast

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = {
    "en": (ROOT / "examples/semantic_core_v06/english.atom").read_text(encoding="utf-8"),
    "bn": (ROOT / "examples/semantic_core_v06/bengali.atom").read_text(encoding="utf-8"),
    "ar": (ROOT / "examples/semantic_core_v06/arabic.atom").read_text(encoding="utf-8"),
}
GENERATOR_VERSION = "ATOM-PROP-V08-1"


class SemanticIdentityV08Tests(unittest.TestCase):
    def test_multilingual_and_alpha_renamed_programs_converge(self):
        identities = [analyze_identity_v08(source, language) for language, source in FIXTURES.items()]
        self.assertEqual(len({item.semantic_digest for item in identities}), 1)
        alpha = "fn sum(x: Int, y: Int) -> Int { return x + y }\nfn entry() -> Int { return sum(20, 22) }"
        original = analyze_identity_v08(FIXTURES["en"], "en")
        renamed = analyze_identity_v08(alpha, "en")
        self.assertEqual(original.semantic_digest, renamed.semantic_digest)
        self.assertNotEqual(original.provenance_digest, renamed.provenance_digest)

    def test_whitespace_comment_changes_only_provenance(self):
        source = "fn main() -> Int { return 42 }"
        changed = "# leading comment\nfn main() -> Int {  return 42  } # trailing"
        a, b = analyze_identity_v08(source), analyze_identity_v08(changed)
        self.assertEqual(a.semantic_digest, b.semantic_digest)
        self.assertNotEqual(a.provenance_digest, b.provenance_digest)

    def test_domain_separation_and_noncanonical_rejection(self):
        raw = canonical_serialize({"x": 1}, domain="Program")
        self.assertEqual(canonical_deserialize(raw, domain="Program"), {"x": 1})
        with self.assertRaises(SemanticIdentityError):
            canonical_deserialize(raw, domain="Binding")
        with self.assertRaises(SemanticIdentityError):
            canonical_deserialize(b'{"schema":"ATOM.SEMANTIC.IDENTITY","version":1,"domain":"Program","record":{"x":1}}', domain="Program")
        with self.assertRaises(SemanticIdentityError):
            canonical_serialize({"bad": float("nan")}, domain="Program")

    def test_semantic_mutation_changes_digest(self):
        a = analyze_identity_v08("fn main() -> Int { return 42 }")
        b = analyze_identity_v08("fn main() -> Int { return 43 }")
        self.assertNotEqual(a.semantic_digest, b.semantic_digest)

    def test_python_hashseed_independence(self):
        code = ("from mx.semantic_identity_v08 import analyze_identity_v08; "
                "print(analyze_identity_v08('fn main() -> Int { return 42 }').canonical.hex())")
        outputs = []
        for seed in ("1", "77", "random"):
            env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONPATH=str(ROOT))
            outputs.append(subprocess.check_output([sys.executable, "-c", code], env=env, text=True))
        self.assertEqual(len(set(outputs)), 1)

    def test_1000_seeded_generated_programs_match_reference_and_vm(self):
        rng = random.Random(20261210)
        evidence = []
        for seed in range(1000):
            value = rng.randint(-100000, 100000)
            delta = rng.randint(-1000, 1000)
            expected = value + delta
            source = f"fn main() -> Int {{ return {value} + ({delta}) }}"
            compiled = compile_source_v06(source, "en")
            actual = run_mxbc_v2(compiled.mxbc)["value"]
            reference = value + delta
            self.assertEqual(actual, reference, f"seed={seed}, source={source}")
            evidence.append({
                "seed": seed, "generator_version": GENERATOR_VERSION,
                "input_program": source, "expected_result": expected,
                "actual_compiler_result": "MXBC_V2_VERIFIED",
                "vm_output": actual, "reference_output": reference,
                "minimized_counterexample": None,
            })
        target = ROOT / "artifacts" / "v08-property-campaign.jsonl"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("".join(json.dumps(item, sort_keys=True) + "\n" for item in evidence), encoding="utf-8")
        self.assertEqual(len(evidence), 1000)

    def test_invalid_program_cannot_create_artifact(self):
        for source in ("fn main() -> Int { return true }",
                       "fn main() -> Int { return missing }",
                       "fn main() -> Int { let x: Int = true return x }"):
            with self.assertRaises(Exception):
                compile_source_v06(source, "en")

    def test_iterative_scc_handles_cycles_deep_dags_and_limits(self):
        self.assertEqual(reject_recursive_graph(3, [(0, 1), (1, 2)]), ((0,), (1,), (2,)))
        for edges in ([(0, 0)], [(0, 1), (1, 0)], [(0, 1), (1, 2), (2, 0)]):
            with self.assertRaises(GraphValidationError):
                reject_recursive_graph(3, edges)
        deep = [(index, index + 1) for index in range(9999)]
        self.assertEqual(len(strongly_connected_components(10000, deep)), 10000)
        with self.assertRaises(GraphValidationError):
            strongly_connected_components(100001, [])

    def test_500_generated_graphs_and_provenance_mutations(self):
        rng = random.Random(5082026)
        for case in range(500):
            count = rng.randint(1, 30)
            edges = [(a, b) for a in range(count) for b in range(count)
                     if a != b and rng.random() < 0.025]
            components = strongly_connected_components(count, edges)
            flattened = [node for component in components for node in component]
            self.assertEqual(sorted(flattened), list(range(count)), f"cfg-seed={case}")
        instructions = ({"opcode": "CONST_INT"}, {"opcode": "RETURN"})
        good = tuple({"instruction_index": i, "opcode": item["opcode"],
                      "source_span": {"start_utf8": i, "end_utf8": i + 1},
                      "node_id": f"node-{i}"} for i, item in enumerate(instructions))
        self.assertTrue(validate_instruction_provenance(instructions, good))
        for bad in (good[:1], (good[1], good[0]),
                    (dict(good[0], opcode="TAMPERED"), good[1]),
                    (dict(good[0], instruction_index=1), good[1])):
            with self.assertRaises(GraphValidationError):
                validate_instruction_provenance(instructions, bad)


if __name__ == "__main__":
    unittest.main()
