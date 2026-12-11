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
    compile_source_v08, SemanticIdentityError,
)
from mx.semantic_core_v06 import compile_source_v06
from mx.runtime_mxbc_v2 import run_mxbc_v2
from mx.graph_hardening_v08 import (
    GraphValidationError, strongly_connected_components, reject_recursive_graph,
    validate_instruction_provenance,
)
from mx.bytecode_v2 import decode_mxbc_v2
from mx.frontends_v03 import parse_multilingual, canonical_ast
from mx.ir_v2 import Instruction
from mx.control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, verify_cfg, CFGValidationError

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = {
    "en": (ROOT / "examples/semantic_core_v06/english.atom").read_text(encoding="utf-8"),
    "bn": (ROOT / "examples/semantic_core_v06/bengali.atom").read_text(encoding="utf-8"),
    "ar": (ROOT / "examples/semantic_core_v06/arabic.atom").read_text(encoding="utf-8"),
}
GENERATOR_VERSION = "ATOM-PROP-V08-2"  # kept in sync with mx.v08_property_campaign


class SemanticIdentityV08Tests(unittest.TestCase):
    def test_multilingual_and_alpha_renamed_programs_converge(self):
        identities = [analyze_identity_v08(source, language) for language, source in FIXTURES.items()]
        self.assertEqual(len({item.semantic_digest for item in identities}), 1)
        alpha = (FIXTURES["en"].replace("increment", "increase")
                 .replace("value", "item").replace("main", "entry")
                 .replace("total", "aggregate").replace("index", "position")
                 .replace("extra", "counter"))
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
        """The campaign now carries the v0.8 identity and determinism evidence.

        Every case is compiled through the v0.8 compiler entry point twice, so
        the artifact records the canonical semantic digest, the canonical byte
        hash, the MXBC digest and the double-compile determinism verdict next to
        the input, the expected result and the actual VM result.
        """
        from mx.v08_property_campaign import RECORD_FIELDS, run_campaign
        result = run_campaign(count=1000, write_artifact=True)
        self.assertEqual(len(result.records), 1000)
        self.assertEqual(result.failures, ())
        for record in result.records:
            self.assertEqual(record["actual_result"], record["expected_result"],
                             f"seed={record['seed']}, source={record['input_program']}")
            self.assertEqual(record["status"], "PASS")
            self.assertTrue(record["canonical_semantic_digest"].startswith("ATOM.SEMANTIC.V1:"))
            self.assertTrue(record["provenance_digest"].startswith("ATOM.PROVENANCE.V1:"))
            self.assertEqual(len(record["mxbc_sha256"]), 64)
            self.assertTrue(record["determinism"]["semantic_digest_stable"])
            self.assertTrue(record["determinism"]["canonical_bytes_stable"])
            self.assertTrue(record["determinism"]["bytecode_stable"])
            self.assertTrue(record["determinism"]["vm_output_stable"])
            self.assertIsNone(record["minimized_counterexample"])
        target = ROOT / "artifacts" / "v08-property-campaign.jsonl"
        lines = target.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 1000)
        first = json.loads(lines[0])
        for field in RECORD_FIELDS:
            self.assertIn(field, first)

    def test_property_campaign_is_reproducible_and_can_minimize_a_failure(self):
        from mx.v08_property_campaign import minimize_counterexample, run_campaign
        first = run_campaign(count=25, write_artifact=False)
        second = run_campaign(count=25, write_artifact=False)
        self.assertEqual([item["input_program"] for item in first.records],
                         [item["input_program"] for item in second.records])
        self.assertEqual([item["canonical_semantic_digest"] for item in first.records],
                         [item["canonical_semantic_digest"] for item in second.records])
        self.assertEqual([item["mxbc_sha256"] for item in first.records],
                         [item["mxbc_sha256"] for item in second.records])
        from unittest.mock import patch
        from mx.v08_property_campaign import (
            _compile_and_run, make_failure_evidence, minimize_counterexample,
        )
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        smallest = "fn main() -> Int { return 7 }"
        candidates = (
            ("fn main() -> Int { return 0 + (7) }", 7),
            (smallest, 7),
        )
        calls = []
        real_compile_and_run = _compile_and_run
        def injected_vm_defect(source):
            build, actual = real_compile_and_run(source)
            calls.append(source)
            return build, actual + 1
        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=injected_vm_defect):
            minimized = minimize_counterexample(original, candidates)
        self.assertEqual(minimized["status"], "REDUCED")
        self.assertEqual(minimized["original_failure"]["expected_result"], 48)
        self.assertEqual(minimized["original_failure"]["actual_result"], 49)
        self.assertEqual(minimized["minimized_failure"]["failure_signature"],
                         ["INT_RESULT_MISMATCH", 1])
        self.assertEqual(minimized["minimized_failure"]["input_program"], smallest)
        self.assertEqual(calls.count(smallest), 2)

    def test_minimizer_rejects_different_failure_and_no_failure(self):
        from mx.v08_property_campaign import make_failure_evidence, minimize_counterexample
        original = make_failure_evidence("fn main() -> Int { return 41 + (7) }", 48, 49, 1)
        candidates = (
            ("fn main() -> Int { return 0 + (7) }", 7),
            ("fn main() -> Int { return 7 }", 7),
        )
        actuals = {candidates[0][0]: 6, candidates[1][0]: 7}
        result = minimize_counterexample(original, candidates, lambda source: actuals[source])
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])
        self.assertEqual(result["original_failure"]["failure_signature"],
                         ["INT_RESULT_MISMATCH", 1])

    def test_minimizer_is_deterministic_and_handles_empty_candidates(self):
        from mx.v08_property_campaign import make_failure_evidence, minimize_counterexample
        original = make_failure_evidence("fn main() -> Int { return 41 + (7) }", 48, 49, 1)
        candidates = (
            ("fn main() -> Int { return 0 + (7) }", 7),
            ("fn main() -> Int { return 7 + (0) }", 7),
        )
        evaluator = lambda source: 8
        first = minimize_counterexample(original, candidates, evaluator)
        second = minimize_counterexample(original, candidates, evaluator)
        self.assertEqual(first, second)
        empty = minimize_counterexample(original, (("", 0),), evaluator)
        self.assertEqual(empty["status"], "NO_REDUCTION")

    def test_original_failure_evidence_is_immutable(self):
        from dataclasses import FrozenInstanceError
        from mx.v08_property_campaign import make_failure_evidence
        original = make_failure_evidence("fn main() -> Int { return 41 + (7) }", 48, 49, 1)
        with self.assertRaises(FrozenInstanceError):
            original.actual_result = 50


    def test_semantic_call_edges_match_cfg_and_decoded_mxbc_calls(self):
        source = ("fn add(x: Int) -> Int { return x + 1 } "
                  "fn main() -> Int { return add(4) }")
        identity = analyze_identity_v08(source)
        build = compile_source_v06(source, "en")
        cfg_calls = []
        for caller_index, fn in enumerate(build.verified_cfg.functions):
            for block in fn.blocks:
                for instruction in block.instructions:
                    if instruction.opcode == "CALL":
                        cfg_calls.append((caller_index, next(
                            i for i, target in enumerate(build.verified_cfg.functions)
                            if target.name == instruction.operand[0])))
        decoded, _ = decode_mxbc_v2(build.mxbc)
        bytecode_calls = []
        for caller_index, fn in enumerate(decoded.functions):
            for block in fn.blocks:
                for instruction in block.instructions:
                    if instruction.opcode == "CALL":
                        bytecode_calls.append((caller_index, next(
                            i for i, target in enumerate(decoded.functions)
                            if target.name == instruction.operand[0])))
        self.assertEqual(tuple(sorted(cfg_calls)), identity.call_edges)
        self.assertEqual(tuple(sorted(bytecode_calls)), identity.call_edges)

    def test_invalid_program_cannot_create_artifact(self):
        for source in ("fn main() -> Int { return true }",
                       "fn main() -> Int { return missing }",
                       "fn main() -> Int { let x: Int = true return x }"):
            with self.assertRaises(Exception):
                compile_source_v06(source, "en")

    def test_compiler_entry_rejects_direct_and_indirect_recursion_before_artifact(self):
        cases = (
            "fn recur(x: Int) -> Int { return recur(x) }",
            "fn left(x: Int) -> Int { return right(x) } fn right(x: Int) -> Int { return left(x) }",
        )
        for source in cases:
            with self.subTest(source=source), self.assertRaises(SemanticIdentityError):
                compile_source_v08(source, "en")

    def test_v08_compiler_entry_emits_only_after_semantic_validation(self):
        built = compile_source_v08("fn main() -> Int { return 6 * 7 }")
        self.assertEqual(built.core_build.verification, "MXBC_V2_VERIFIED")
        self.assertEqual(built.identity.semantic_digest,
                         analyze_identity_v08("fn main() -> Int { return 6 * 7 }").semantic_digest)

    def test_iterative_scc_handles_cycles_deep_dags_and_limits(self):
        self.assertEqual(reject_recursive_graph(3, [(0, 1), (1, 2)]), ((0,), (1,), (2,)))
        for edges in ([(0, 0)], [(0, 1), (1, 0)], [(0, 1), (1, 2), (2, 0)]):
            with self.assertRaises(GraphValidationError):
                reject_recursive_graph(3, edges)
        deep = [(index, index + 1) for index in range(9999)]
        self.assertEqual(len(strongly_connected_components(10000, deep)), 10000)
        with self.assertRaises(GraphValidationError):
            strongly_connected_components(100001, [])

    def test_500_generated_cfg_programs_and_mutations(self):
        rng = random.Random(5082026)
        for case in range(500):
            value = rng.randint(-100000, 100000)
            block = BasicBlock(0, (Instruction("CONST_INT", value),),
                               Instruction("RETURN", None))
            function = CFGFunction(f"generated_{case}", (), "Int", (), 0, (block,))
            program = CFGProgram(2, (function,), function.name)
            self.assertTrue(verify_cfg(program), f"cfg-seed={case}")
            bad_block = BasicBlock(0, (Instruction("CONST_INT", value),),
                                   Instruction("JUMP", 99))
            bad = CFGProgram(2, (CFGFunction(function.name, (), "Int", (), 0,
                                             (bad_block,)),), function.name)
            with self.assertRaises(CFGValidationError):
                verify_cfg(bad)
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
