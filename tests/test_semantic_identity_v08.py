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
from mx.bytecode_v2 import decode_mxbc_v2, encode_mxbc_v2
from mx.control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, verify_cfg, CFGValidationError
from mx.ir_v2 import Instruction
from mx.frontends_v03 import parse_multilingual, canonical_ast
from mx.v08_property_campaign import (
    FailureEvidence,
    GENERATOR_VERSION,
    independent_expected,
    make_failure_evidence,
    minimize_counterexample,
    run_campaign,
)

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = {
    "en": (ROOT / "examples/semantic_core_v06/english.atom").read_text(encoding="utf-8"),
    "bn": (ROOT / "examples/semantic_core_v06/bengali.atom").read_text(encoding="utf-8"),
    "ar": (ROOT / "examples/semantic_core_v06/arabic.atom").read_text(encoding="utf-8"),
}
GENERATOR_VERSION = "ATOM-PROP-V08-2"  # kept in sync with mx.v08_property_campaign

ADD_41_7_SOURCE = "fn main() -> Int { return 41 + (7) }"
ADD_41_7_MINIFIED = "fn main() -> Int { return 41+7 }"


# ---------------------------------------------------------------------------
# Test-only ADD-selective defect harness
# ---------------------------------------------------------------------------

def _mutate_direct_add_right_constants(mxbc, transform, target=None):
    """Return MXBC bytes with direct ADD right operands rewritten.

    Only ADD instructions whose two preceding instructions are CONST_INT are
    rewritten, so the defect is selective to the ADD construct(s) with constant
    operands and never changes non-ADD results.  With ``target=(left, right)``
    only that exact ADD site is rewritten; otherwise every direct ADD site is.
    The production compiler builds the artifact and the production VM executes
    the mutated artifact.
    """
    program, _ = decode_mxbc_v2(mxbc)
    changed = False
    new_functions = []
    for function in program.functions:
        new_blocks = []
        for block in function.blocks:
            instructions = list(block.instructions)
            terminator = block.terminator
            for index, instruction in enumerate(instructions):
                if instruction.opcode != "ADD" or index < 2:
                    continue
                left = instructions[index - 2]
                right = instructions[index - 1]
                if left.opcode != "CONST_INT" or right.opcode != "CONST_INT":
                    continue
                if target is not None and (left.operand, right.operand) != target:
                    continue
                updated = transform(right.operand)
                if updated != right.operand:
                    instructions[index - 1] = Instruction("CONST_INT", updated)
                    changed = True
            new_blocks.append(BasicBlock(block.block_id, tuple(instructions), terminator))
        new_functions.append(CFGFunction(
            function.name, function.parameter_types, function.return_type,
            function.local_types, function.entry_block, tuple(new_blocks),
        ))
    if not changed:
        return mxbc
    return encode_mxbc_v2(CFGProgram(program.version, tuple(new_functions), program.entry))


def _defective_compile_and_run(source, target=None):
    """Compile through the V0.8 entry point and run a selectively ADD-mutated artifact."""
    build = compile_source_v08(source, "en")
    mutated = _mutate_direct_add_right_constants(
        build.core_build.mxbc, lambda value: value + 1, target=target)
    return build, run_mxbc_v2(mutated)["value"]


def _run_with_add_defect(source, target=None):
    _build, actual = _defective_compile_and_run(source, target=target)
    return actual


def _mutate_direct_arithmetic_right_constants(mxbc):
    """Rewrite direct ADD right constants +1 and SUB right constants -1.

    This is a test-only, opcode-selective defect harness: it changes the right
    operand of direct ADD/SUB instructions and never touches constants,
    returns or non-ADD/non-SUB results.  The production compiler builds the
    artifact and the production VM executes the mutated bytes.
    """
    program, _ = decode_mxbc_v2(mxbc)
    changed = False
    new_functions = []
    for function in program.functions:
        new_blocks = []
        for block in function.blocks:
            instructions = list(block.instructions)
            terminator = block.terminator
            for index, instruction in enumerate(instructions):
                if instruction.opcode not in ("ADD", "SUB") or index < 2:
                    continue
                left = instructions[index - 2]
                right = instructions[index - 1]
                if left.opcode != "CONST_INT" or right.opcode != "CONST_INT":
                    continue
                if instruction.opcode == "ADD":
                    updated = right.operand + 1
                else:
                    updated = right.operand - 1
                if updated != right.operand:
                    instructions[index - 1] = Instruction("CONST_INT", updated)
                    changed = True
            new_blocks.append(BasicBlock(block.block_id, tuple(instructions), terminator))
        new_functions.append(CFGFunction(
            function.name, function.parameter_types, function.return_type,
            function.local_types, function.entry_block, tuple(new_blocks),
        ))
    if not changed:
        return mxbc
    return encode_mxbc_v2(CFGProgram(program.version, tuple(new_functions), program.entry))


def _arithmetic_defective_compile_and_run(source):
    build = compile_source_v08(source, "en")
    mutated = _mutate_direct_arithmetic_right_constants(build.core_build.mxbc)
    return build, run_mxbc_v2(mutated)["value"]


def _run_with_arithmetic_defect(source):
    _build, actual = _arithmetic_defective_compile_and_run(source)
    return actual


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
        from mx.v08_property_campaign import RECORD_FIELDS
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
        """Reproducibility plus an ADD-selective 41+(7) regression.

        The injected defect rewrites the right operand of every direct ADD
        constant, so it returns 49 instead of 48 for 41+(7).  Programs
        without that ADD construct -- including ``return 7`` and a correct
        ``return 49`` -- are not failures and must not be minimized.
        """
        first = run_campaign(count=25, write_artifact=False)
        second = run_campaign(count=25, write_artifact=False)
        self.assertEqual([item["input_program"] for item in first.records],
                         [item["input_program"] for item in second.records])
        self.assertEqual([item["canonical_semantic_digest"] for item in first.records],
                         [item["canonical_semantic_digest"] for item in second.records])
        self.assertEqual([item["mxbc_sha256"] for item in first.records],
                         [item["mxbc_sha256"] for item in second.records])
        self.assertEqual(first.failures, ())

        original_actual = _run_with_add_defect(ADD_41_7_SOURCE)
        self.assertEqual(original_actual, 49)
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, original_actual, 12)

        candidates = (
            (ADD_41_7_MINIFIED, 48),
            ("fn main() -> Int { return 0 + (7) }", 7),
            ("fn main() -> Int { return 7 }", 7),
            ("fn main() -> Int { return 49 }", 48),
            ("fn main() -> Int { return 41+8 }", 49),
        )

        def defective_compile_and_run(source):
            return _defective_compile_and_run(source)

        from unittest.mock import patch
        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=defective_compile_and_run):
            minimized = minimize_counterexample(original, candidates)

        self.assertEqual(minimized["status"], "REDUCED")
        original_failure = minimized["original_failure"]
        self.assertEqual(original_failure["expected_result"], 48)
        self.assertEqual(original_failure["actual_result"], 49)
        self.assertEqual(original_failure["failure_signature"], ["INT_RESULT_MISMATCH", 1])
        self.assertEqual(original_failure["construct_identity"], [["ADD"]])

        minimized_failure = minimized["minimized_failure"]
        self.assertEqual(
            minimized_failure["input_program"],
            ADD_41_7_MINIFIED,
        )
        self.assertLess(len(minimized_failure["input_program"]),
                        len(ADD_41_7_SOURCE))
        # All three minimized facts are asserted: source, independent expected,
        # freshly executed actual, and the ADD construct identity.
        self.assertEqual(minimized_failure["expected_result"], 48)
        self.assertEqual(minimized_failure["actual_result"], 49)
        self.assertEqual(minimized_failure["failure_signature"], ["INT_RESULT_MISMATCH", 1])
        self.assertEqual(minimized_failure["construct_identity"], [["ADD"]])
        self.assertEqual(minimized["reproducible"], True)

        # Final replay through the production compiler/VM (defective artifact)
        # and the independent oracle.
        self.assertEqual(_run_with_add_defect(ADD_41_7_MINIFIED), 49)
        self.assertEqual(independent_expected(ADD_41_7_MINIFIED), 48)
        self.assertEqual(
            minimized_failure["failure_signature"],
            list(_failure_signature_for_test(48, 49)),
        )

        rejections = {source: reason for source, reason in minimized["candidate_rejections"]}
        self.assertEqual(rejections["fn main() -> Int { return 7 }"], "no_failure")
        self.assertEqual(rejections["fn main() -> Int { return 49 }"], "no_failure")

    def test_minimizer_recomputes_expected_and_rejects_wrong_expected(self):
        """A candidate-supplied expected never replaces the independent oracle."""
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 3)

        candidates = (
            (ADD_41_7_MINIFIED, 47),                       # forged low expected
            ("fn main() -> Int { return 49 }", 48),         # correct program, forged expected
            ("fn main() -> Int { return 7 }", 999),         # correct program, absurd expected
        )

        def defective_compile_and_run(source):
            return _defective_compile_and_run(source, target=(41, 7))

        from unittest.mock import patch
        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=defective_compile_and_run):
            minimized = minimize_counterexample(original, candidates)

        self.assertEqual(minimized["status"], "REDUCED")
        self.assertEqual(minimized["minimized_failure"]["input_program"], ADD_41_7_MINIFIED)
        # The minimized expected is the oracle value (48), not the supplied 47.
        self.assertEqual(minimized["minimized_failure"]["expected_result"], 48)
        self.assertNotEqual(minimized["minimized_failure"]["expected_result"], 47)
        self.assertEqual(minimized["minimized_failure"]["actual_result"], 49)
        rejections = {source: reason for source, reason in minimized["candidate_rejections"]}
        self.assertEqual(rejections["fn main() -> Int { return 49 }"], "no_failure")
        self.assertEqual(rejections["fn main() -> Int { return 7 }"], "no_failure")

    def test_minimizer_rejects_forged_signature(self):
            source = ADD_41_7_SOURCE
            identity = (("ADD",),)
            for forged_signature in (
                ("INT_RESULT_MISMATCH", 2),
                ("BOOL_RESULT_MISMATCH", 1),
                ("INT_RESULT_MISMATCH", 1, "extra"),
            ):
                forged = FailureEvidence(
                    source, 48, 49, forged_signature, 1, GENERATOR_VERSION, identity,
                )
                with self.subTest(signature=forged_signature):
                    result = minimize_counterexample(
                        forged, ((ADD_41_7_MINIFIED, 48),),
                    )
                    self.assertEqual(result["status"], "NO_REDUCTION")
                    self.assertIsNone(result["minimized_failure"])
                    self.assertFalse(result["reproducible"])
                    self.assertIn(
                        ("original", "forged_signature"),
                        result["candidate_rejections"],
                    )

    def test_minimizer_accepts_add_retaining_minimization_and_rejects_no_add(self):
        """Same delta=1 but SUB/no ADD is not the same ADD-specific defect."""
        original_actual = _run_with_add_defect(ADD_41_7_SOURCE)  # +1 on every direct ADD right
        self.assertEqual(original_actual, 49)
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, original_actual, 4)

        candidates = (
            ("fn main() -> Int { return 48 + 0 }", 48),      # ADD, same construct
            ("fn main() -> Int { return 0 + (7) }", 7),      # ADD, smallest
            ("fn main() -> Int { return 41+8 }", 49),        # ADD, same construct
            ("fn main() -> Int { return 47 }", 47),          # no ADD -> no failure
            (ADD_41_7_MINIFIED, 48),                         # ADD 41,7 -> 49, delta 1
        )

        from unittest.mock import patch
        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=lambda source: _defective_compile_and_run(source)):
            minimized = minimize_counterexample(original, candidates)

        self.assertEqual(minimized["status"], "REDUCED")
        self.assertEqual(
            minimized["minimized_failure"]["input_program"],
            ADD_41_7_MINIFIED,
        )
        self.assertEqual(minimized["minimized_failure"]["expected_result"], 48)
        self.assertEqual(minimized["minimized_failure"]["actual_result"], 49)
        self.assertEqual(minimized["minimized_failure"]["construct_identity"], [["ADD"]])
        rejections = {source: reason for source, reason in minimized["candidate_rejections"]}
        self.assertEqual(rejections["fn main() -> Int { return 47 }"], "no_failure")
        # The other ADD candidates are reproducing but not selected; they must
        # not be rejected as a different construct.
        self.assertNotIn("fn main() -> Int { return 48 + 0 }", rejections)
        self.assertNotIn(ADD_41_7_MINIFIED, rejections)

    def test_minimizer_rejects_same_delta_different_opcode(self):
        """A SUB-based delta-1 candidate with no ADD is a different defect."""
        global_plus_one = lambda source: independent_expected(source) + 1
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 8)

        candidates = (
            ("fn main() -> Int { return 49-1 }", 48),      # SUB, same delta 1, no ADD
            ("fn main() -> Int { return 41+7 }", 48),       # ADD, same construct
        )

        minimized = minimize_counterexample(
            original, candidates, evaluator=global_plus_one,
        )
        self.assertEqual(minimized["status"], "REDUCED")
        self.assertEqual(
            minimized["minimized_failure"]["input_program"],
            "fn main() -> Int { return 41+7 }",
        )
        rejections = {source: reason for source, reason in minimized["candidate_rejections"]}
        self.assertEqual(
            rejections["fn main() -> Int { return 49-1 }"],
            "different_construct_identity",
        )

    def test_minimizer_rejects_no_failure_candidates(self):
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 5)
        candidates = (
            ("fn main() -> Int { return 7 }", 48),
            ("fn main() -> Int { return 49 }", 48),
            ("fn main() -> Int { return 49-1 }", 48),
        )

        def defective_compile_and_run(source):
            return _defective_compile_and_run(source)

        from unittest.mock import patch
        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=defective_compile_and_run):
            minimized = minimize_counterexample(original, candidates)

        self.assertEqual(minimized["status"], "NO_REDUCTION")
        self.assertIsNone(minimized["minimized_failure"])
        self.assertFalse(minimized["reproducible"])
        rejections = {source: reason for source, reason in minimized["candidate_rejections"]}
        for source, _expected in candidates:
            self.assertEqual(rejections[source], "no_failure")

    def test_minimizer_handles_controlled_runtime_and_parse_errors(self):
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 6)
        parse_error = "fn main() -> Int { return "
        type_error = "fn main() -> Int { return missing }"
        runtime_error = "fn main() -> Int { return 1 / 0 }"
        candidates = (
            (parse_error, 0),
            (type_error, 0),
            (runtime_error, 0),
            (ADD_41_7_MINIFIED, 48),
        )

        from unittest.mock import patch
        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=lambda source: _defective_compile_and_run(
                       source, target=(41, 7))):
            minimized = minimize_counterexample(original, candidates)

        self.assertEqual(minimized["status"], "REDUCED")
        self.assertEqual(minimized["minimized_failure"]["input_program"], ADD_41_7_MINIFIED)
        self.assertEqual(minimized["minimized_failure"]["expected_result"], 48)
        self.assertEqual(minimized["minimized_failure"]["actual_result"], 49)
        rejections = {source: reason for source, reason in minimized["candidate_rejections"]}
        self.assertTrue(rejections[parse_error].startswith("controlled_error:"))
        self.assertTrue(rejections[type_error].startswith("controlled_error:"))
        self.assertTrue(rejections[runtime_error].startswith("controlled_error:"))

    def test_minimizer_does_not_swallow_unexpected_exceptions(self):
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 7)

        class Boom(Exception):
            pass

        def exploding_evaluator(source):
            if source == "fn main() -> Int { return 1 }":
                raise Boom("unexpected evaluator failure")
            return _run_with_add_defect(source, target=(41, 7))

        with self.assertRaises(Boom):
            minimize_counterexample(
                original,
                (("fn main() -> Int { return 1 }", 0),),
                evaluator=exploding_evaluator,
            )

        def exploding_oracle(source):
            if source == "fn main() -> Int { return 2 }":
                raise Boom("unexpected oracle failure")
            return independent_expected(source)

        with self.assertRaises(Boom):
            minimize_counterexample(
                original,
                (("fn main() -> Int { return 2 }", 0),),
                evaluator=lambda source: _run_with_add_defect(source, target=(41, 7)),
                oracle=exploding_oracle,
            )

    def test_real_campaign_failure_branch_reduces_add_construct(self):
        """Exercise run_campaign's FAIL path with an ADD-selective artifact defect."""
        from unittest.mock import patch

        def defective_compile_and_run(source):
            return _defective_compile_and_run(source, target=(989, 552))

        with patch("mx.v08_property_campaign._compile_and_run",
                   side_effect=defective_compile_and_run):
            result = run_campaign(count=9, seed=0, write_artifact=False)

        self.assertEqual(result.failures, (0,))
        record = result.records[0]
        self.assertEqual(record["status"], "FAIL")
        self.assertEqual(record["expected_result"], 1541)
        self.assertEqual(record["actual_result"], 1542)
        counterexample = record["minimized_counterexample"]
        self.assertEqual(counterexample["status"], "REDUCED")
        minimized = counterexample["minimized_failure"]
        self.assertEqual(minimized["input_program"], "fn main() -> Int { return 989+552 }")
        self.assertEqual(minimized["expected_result"], 1541)
        self.assertEqual(minimized["actual_result"], 1542)
        self.assertEqual(minimized["failure_signature"], ["INT_RESULT_MISMATCH", 1])
        self.assertEqual(minimized["construct_identity"], [["ADD"]])
        self.assertEqual(counterexample["original_failure"]["construct_identity"], [["ADD"]])
        self.assertNotEqual(minimized["input_program"],
                            "fn main() -> Int { return 552 }")

    def test_independent_oracle_matches_vm_on_campaign_sample(self):
        result = run_campaign(count=200, write_artifact=False)
        self.assertEqual(result.failures, ())
        for record in result.records:
            self.assertEqual(independent_expected(record["input_program"]),
                             record["expected_result"],
                             f"seed={record['seed']}, source={record['input_program']}")
            self.assertEqual(record["actual_result"], record["expected_result"])

    def test_minimizer_rejects_different_failure_and_no_failure(self):
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 1)
        candidates = (
            ("fn main() -> Int { return 0 + (7) }", 7),
            ("fn main() -> Int { return 7 }", 7),
            ("fn main() -> Int { return 41+8 }", 49),
        )
        actuals = {
            ADD_41_7_SOURCE: 49,
            candidates[0][0]: 6, candidates[1][0]: 7, candidates[2][0]: 50,
        }
        oracles = {
            ADD_41_7_SOURCE: 48,
            candidates[0][0]: 7, candidates[1][0]: 7, candidates[2][0]: 48,
        }
        result = minimize_counterexample(
            original, candidates,
            evaluator=lambda source: actuals[source],
            oracle=lambda source: oracles[source],
        )
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])
        rejections = {source: reason for source, reason in result["candidate_rejections"]}
        self.assertEqual(rejections[candidates[0][0]], "different_failure_signature")
        self.assertEqual(rejections[candidates[1][0]], "no_failure")
        self.assertEqual(rejections[candidates[2][0]], "different_failure_signature")

    def test_minimizer_is_deterministic_and_handles_empty_candidates(self):
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 1)
        candidates = (
            ("fn main() -> Int { return 0 + (7) }", 7),
            ("fn main() -> Int { return 7 + (0) }", 7),
        )
        evaluator = lambda source: 49 if source == ADD_41_7_SOURCE else 8
        oracle = lambda source: 48 if source == ADD_41_7_SOURCE else 8
        first = minimize_counterexample(original, candidates, evaluator, oracle)
        second = minimize_counterexample(original, candidates, evaluator, oracle)
        self.assertEqual(first, second)
        self.assertEqual(first["status"], "NO_REDUCTION")
        empty = minimize_counterexample(original, (("", 0),), evaluator, oracle)
        self.assertEqual(empty["status"], "NO_REDUCTION")

    def test_original_failure_evidence_is_immutable(self):
        from dataclasses import FrozenInstanceError
        original = make_failure_evidence(ADD_41_7_SOURCE, 48, 49, 1)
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


def _failure_signature_for_test(expected, actual):
    from mx.v08_property_campaign import _failure_signature
    return _failure_signature(expected, actual)


if __name__ == "__main__":
    unittest.main()