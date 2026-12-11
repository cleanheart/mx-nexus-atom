"""Independent adversarial regression & evidence checks for MX-ATOM V0.8 M2/M5.

Run against a pristine checkout of the branch tip (HEAD):

    cd <pristine-checkout>
    python /path/to/test_adversarial_review.py -v

The file inserts REVIEW_ROOT (default: cwd) at the front of sys.path so the
imports resolve to the checkout under test, never to a working tree that may
contain uncommitted edits.

Every assertion is an independent check. Tests prefixed AC_ encode acceptance
criteria from the mission brief; a failure there is a finding, not a test bug.
Tests prefixed GAP_ document observed behaviour that the brief requires but
the branch tip does not provide.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REVIEW_ROOT = os.environ.get("REVIEW_ROOT", os.getcwd())
if REVIEW_ROOT not in sys.path:
    sys.path.insert(0, REVIEW_ROOT)

from mx.semantic_identity_v08 import (  # noqa: E402
    SemanticIdentityError,
    analyze_identity_v08,
    canonical_deserialize,
    compile_source_v08,
    verify_provenance_chain_v08,
)
from mx.v08_property_campaign import (  # noqa: E402
    GENERATOR_VERSION,
    _evaluate_candidate,
    make_failure_evidence,
    minimize_counterexample,
    run_campaign,
)
from mx.bytecode_v2 import decode_mxbc_v2  # noqa: E402
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError, run_mxbc_v2  # noqa: E402
from mx.semantic_core_v06 import SemanticCoreV06Error  # noqa: E402


# ---------------------------------------------------------------------------
# Independent oracle for the M2 minimizer (does not import the implementation)
# ---------------------------------------------------------------------------

def oracle_signature(expected, actual):
    """Independent re-derivation of the documented failure signature."""
    if type(expected) is type(actual) and expected == actual:
        return None
    if type(expected) is int and type(actual) is int:
        return ("INT_RESULT_MISMATCH", actual - expected)
    return (
        "VALUE_MISMATCH", type(expected).__name__, type(actual).__name__,
        repr(expected), repr(actual),
    )


def oracle_minimize(original, candidates, evaluator):
    """Independent minimizer: same documented contract, own code path."""
    original_record = {
        "input_program": original.input_program,
        "expected_result": original.expected_result,
        "actual_result": original.actual_result,
        "failure_signature": list(original.failure_signature),
        "seed": original.seed,
        "generator_version": original.generator_version,
    }
    reproducing = []
    for candidate in candidates:
        if not isinstance(candidate, (tuple, list)) or len(candidate) != 2:
            continue
        source, expected = candidate
        if type(source) is not str or not source.strip():
            continue
        if len(source) >= len(original.input_program):
            continue
        try:
            actual = evaluator(source)
        except SemanticIdentityError:
            continue
        signature = oracle_signature(expected, actual)
        if signature == original.failure_signature:
            reproducing.append((len(source), source, expected, signature))
    if not reproducing:
        return {"status": "NO_REDUCTION", "original_failure": original_record,
                "minimized_failure": None, "reproducible": False}
    ordered = sorted(reproducing, key=lambda item: (item[0], item[1]))
    _size, source, expected, _signature = ordered[0]
    final_actual = evaluator(source)
    final_signature = oracle_signature(expected, final_actual)
    if final_signature != original.failure_signature:
        return {"status": "NO_REDUCTION", "original_failure": original_record,
                "minimized_failure": None, "reproducible": False}
    return {
        "status": "REDUCED",
        "original_failure": original_record,
        "minimized_failure": {
            "input_program": source,
            "expected_result": expected,
            "actual_result": final_actual,
            "failure_signature": list(final_signature),
        },
        "reproducible": True,
    }


# ---------------------------------------------------------------------------
# ADD-specific defect executor over the real decoded MXBC v2 artifact
# (single opcode semantics change; no calls in the generated programs)
# ---------------------------------------------------------------------------

class _UnsupportedOpcode(RuntimeError):
    pass


def _run_decoded(program, add_one=False, max_steps=20000):
    def invoke(function_index, args):
        function = program.functions[function_index]
        blocks = {block.block_id: block for block in function.blocks}
        stack = list(args)
        block_id = 0
        steps = 0
        while True:
            steps += 1
            if steps > max_steps:
                raise RuntimeError("instruction budget exceeded")
            block = blocks[block_id]
            reached_terminator = False
            for instruction in block.instructions:
                opcode = instruction.opcode
                if opcode == "CONST_INT":
                    stack.append(instruction.operand)
                elif opcode == "NEG":
                    stack.append(-stack.pop())
                elif opcode in ("ADD", "SUB", "MUL", "DIV", "MOD"):
                    right = stack.pop()
                    left = stack.pop()
                    if opcode == "ADD":
                        value = left + right + (1 if add_one else 0)
                    elif opcode == "SUB":
                        value = left - right
                    elif opcode == "MUL":
                        value = left * right
                    elif opcode == "DIV":
                        value = int(left / right) if right else (_ for _ in ()).throw(
                            MXBCV2RuntimeError("Division by zero"))
                    else:
                        value = left - int(left / right) * right
                    stack.append(value)
                elif opcode in ("LT", "LE", "GT", "GE", "EQ", "NE"):
                    right = stack.pop()
                    left = stack.pop()
                    if opcode == "LT":
                        value = left < right
                    elif opcode == "LE":
                        value = left <= right
                    elif opcode == "GT":
                        value = left > right
                    elif opcode == "GE":
                        value = left >= right
                    elif opcode == "EQ":
                        value = left == right
                    else:
                        value = left != right
                    stack.append(value)
                elif opcode == "JUMP":
                    block_id = instruction.operand
                    reached_terminator = True
                    break
                elif opcode == "BRANCH":
                    condition = stack.pop()
                    target = instruction.operand
                    block_id = target[0] if condition else target[1]
                    reached_terminator = True
                    break
                elif opcode == "RETURN":
                    return stack.pop()
                else:
                    raise _UnsupportedOpcode(opcode)
            if reached_terminator:
                continue
            terminator = block.terminator
            opcode = terminator.opcode
            if opcode == "JUMP":
                block_id = terminator.operand
            elif opcode == "BRANCH":
                condition = stack.pop()
                target = terminator.operand
                block_id = target[0] if condition else target[1]
            elif opcode == "RETURN":
                return stack.pop()
            else:
                raise _UnsupportedOpcode(opcode)

    return {"value": invoke(0, ())}


def add_defective_execute(source):
    """Compile through the real v0.8 entry, then run the real decoded MXBC
    with a single-opcode defect: ADD returns left + right + 1."""
    build = compile_source_v08(source, "en")
    decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
    return _run_decoded(decoded, add_one=True)["value"]


def clean_execute(source):
    build = compile_source_v08(source, "en")
    return run_mxbc_v2(build.core_build.mxbc)["value"]


def add_defective_compile_and_run(source):
    build = compile_source_v08(source, "en")
    decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
    return build, _run_decoded(decoded, add_one=True)["value"]


def _add_defect_runner(testcase):
    from unittest import mock
    return mock.patch("mx.v08_property_campaign._compile_and_run",
                      side_effect=add_defective_compile_and_run)


# ---------------------------------------------------------------------------
# M2 adversarial checks
# ---------------------------------------------------------------------------

class M2IndependentOracleTests(unittest.TestCase):
    def test_01_independent_oracle_matches_randomized_candidate_sets(self):
        import random
        rng = random.Random(20261211)
        originals = []
        candidates_pool = []
        for _ in range(120):
            value = rng.randint(-80, 80)
            delta = rng.randint(-30, 30)
            original_source = f"fn main() -> Int {{ return {value} + ({delta}) }}"
            originals.append((original_source, value + delta, value + delta + 1))
            candidates_pool.extend([
                (f"fn main() -> Int {{ return {value} }}", value),
                (f"fn main() -> Int {{ return {delta} }}", delta),
                (f"fn main() -> Int {{ return 0 + ({delta}) }}", delta),
                (f"fn main() -> Int {{ return {value} - (-{delta}) }}", value + delta),
                (f"fn main() -> Int {{ return {value + 1} + ({delta - 1}) }}", value + delta),
                (f"fn main() -> Int {{ return {value} + ({delta}) }}", value + delta),
            ])
        checked = 0
        for original_source, expected, actual in originals:
            original = make_failure_evidence(original_source, expected, actual, 7)
            pool = list(candidates_pool)
            rng.shuffle(pool)
            subset = tuple(pool[:rng.randint(1, 8)])
            production = minimize_counterexample(
                original, subset, evaluator=lambda source: add_defective_execute(source),
            )
            independent = oracle_minimize(
                original, subset, lambda source: add_defective_execute(source),
            )
            self.assertEqual(production["status"], independent["status"],
                             f"original={original_source!r} subset={subset!r}")
            if production["status"] == "REDUCED":
                self.assertEqual(
                    production["minimized_failure"]["input_program"],
                    independent["minimized_failure"]["input_program"],
                )
                self.assertEqual(
                    production["minimized_failure"]["failure_signature"],
                    independent["minimized_failure"]["failure_signature"],
                )
                self.assertEqual(
                    production["minimized_failure"]["expected_result"],
                    independent["minimized_failure"]["expected_result"],
                )
                self.assertEqual(
                    production["minimized_failure"]["actual_result"],
                    independent["minimized_failure"]["actual_result"],
                )
                self.assertLess(
                    len(production["minimized_failure"]["input_program"]),
                    len(original_source),
                )
            checked += 1
        self.assertEqual(checked, 120)

    def test_02_original_signature_recomputed_from_values(self):
        pairs = [
            (48, 49), (49, 48), (7, -7), (-3, 3),
            (True, False), (1, True), ("a", "b"), (None, 0), (1, 1.0),
        ]
        for expected, actual in pairs:
            evidence = make_failure_evidence(
                "fn main() -> Int { return 0 }", expected, actual, 99,
            )
            self.assertEqual(
                evidence.failure_signature,
                oracle_signature(expected, actual),
                f"expected={expected!r} actual={actual!r}",
            )
            self.assertEqual(
                list(evidence.failure_signature),
                list(oracle_signature(expected, actual)),
            )
        # A case with no failure cannot produce evidence.
        with self.assertRaises(ValueError):
            make_failure_evidence("fn main() -> Int { return 0 }", 0, 0, 1)
        with self.assertRaises(ValueError):
            make_failure_evidence("fn main() -> Int { return 0 }", 5, 5, 1)
        # Frozen evidence cannot be mutated in place.
        evidence = make_failure_evidence("fn main() -> Int { return 0 }", 1, 2, 3)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            evidence.actual_result = 3

    def test_03_AC_forged_original_signature_rejected(self):
        """AC: a caller-supplied original signature that contradicts the
        evidence's own expected/actual must not be trusted to select a
        counterexample."""
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        forged = dataclasses.replace(original, failure_signature=("INT_RESULT_MISMATCH", 999))
        # Candidate reproduces the FORGED delta (1047 - 48 = 999) but not the
        # real original failure (49 - 48 = 1).
        candidate = ("fn main() -> Int { return 1047 }", 48)
        evaluator = lambda source: 1047 if source == candidate[0] else 48
        result = minimize_counterexample(forged, (candidate,), evaluator=evaluator)
        self.assertEqual(
            result["status"], "NO_REDUCTION",
            "forged original signature was accepted and produced a "
            f"misrepresenting counterexample: {result['minimized_failure']}",
        )

    def test_04_same_delta_different_opcode_rejected_with_add_specific_defect(self):
        """AC: with an ADD-only defect, a same-delta different-opcode candidate
        must not be selected; only the ADD-reproducing candidate is."""
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        # SUB with the same numeric delta (49 - 48 = 1) but no ADD opcode.
        sub_candidate = ("fn main() -> Int { return 50-1 }", 49)
        add_candidate = ("fn main() -> Int { return 0 + (7) }", 7)
        const_candidate = ("fn main() -> Int { return 7 }", 7)
        # SUB alone: no failure under the ADD-only defect -> rejected.
        solo = minimize_counterexample(
            original, (sub_candidate,), evaluator=add_defective_execute,
        )
        self.assertEqual(solo["status"], "NO_REDUCTION")
        # With the ADD candidate present, the minimizer picks the ADD one.
        result = minimize_counterexample(
            original, (sub_candidate, add_candidate, const_candidate),
            evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "REDUCED")
        self.assertEqual(result["minimized_failure"]["input_program"], add_candidate[0])
        self.assertIn("+", result["minimized_failure"]["input_program"])
        self.assertEqual(result["minimized_failure"]["failure_signature"],
                         ["INT_RESULT_MISMATCH", 1])

    def test_05_minimized_add_construct_retention(self):
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        candidates = (
            ("fn main() -> Int { return 7 }", 7),
            ("fn main() -> Int { return 7 - (-42) }", 49),
            ("fn main() -> Int { return 0 + (7) }", 7),
        )
        result = minimize_counterexample(
            original, candidates, evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "REDUCED")
        minimized = result["minimized_failure"]["input_program"]
        self.assertIn("+", minimized, "ADD construct was not retained")
        self.assertLess(len(minimized), len(original.input_program))
        # Replay through the ADD-defective executor: same signature, still +1.
        replay_actual = add_defective_execute(minimized)
        self.assertEqual(replay_actual - result["minimized_failure"]["expected_result"], 1)
        self.assertEqual(result["minimized_failure"]["actual_result"], replay_actual)

    def test_06_AC_global_defect_rejects_same_delta_different_opcode(self):
        """Post-fix: opcode-only construct identity rejects SUB under global +1.

        The old characterization test accepted a SUB delta-1 candidate under a
        global +1 defect because rejection was reproduction-based. The opcode
       -only construct identity must reject it. The real ADD-specific AC is
        test_04/test_07; this test covers the global defect path where the
        same delta exists and proves the fix is not limited to ADD-only defects.
        """
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        global_plus_one = lambda source: clean_execute(source) + 1
        sub_candidate = ("fn main() -> Int { return 50-1 }", 49)
        result = minimize_counterexample(
            original, (sub_candidate,), evaluator=global_plus_one,
        )
        self.assertEqual(result["status"], "NO_REDUCTION")
        reasons = [reason for _source, reason in result["candidate_rejections"]]
        self.assertIn("different_construct_identity", reasons)
        self.assertIsNone(result["minimized_failure"])

    def test_07_real_add_specific_41_plus_7_regression(self):
        # Clean path: the real VM must compute 48 for 41 + (7).
        self.assertEqual(clean_execute("fn main() -> Int { return 41 + (7) }"), 48)
        # ADD-specific defect: the same real artifact computes 49.
        self.assertEqual(add_defective_execute("fn main() -> Int { return 41 + (7) }"), 49)
        # The clean campaign has no failure for this construct; the defective
        # campaign minimizes it to an ADD-retaining source.
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        result = minimize_counterexample(
            original,
            (
                ("fn main() -> Int { return 41 }", 41),
                ("fn main() -> Int { return 7 }", 7),
                ("fn main() -> Int { return 0 + (7) }", 7),
            ),
            evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "REDUCED")
        self.assertIn("+", result["minimized_failure"]["input_program"])

    def test_08_minimized_source_expected_actual_consistency(self):
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        candidates = (
            ("fn main() -> Int { return 7 }", 7),
            ("fn main() -> Int { return 0 + (7) }", 7),
        )
        result = minimize_counterexample(
            original, candidates, evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "REDUCED")
        minimized = result["minimized_failure"]
        self.assertEqual(minimized["input_program"], candidates[1][0])
        self.assertEqual(minimized["expected_result"], candidates[1][1])
        self.assertEqual(minimized["actual_result"], add_defective_execute(minimized["input_program"]))
        self.assertEqual(minimized["failure_signature"], list(original.failure_signature))
        self.assertLess(len(minimized["input_program"]), len(original.input_program))
        # Frozen original evidence is copied unchanged, including seed/version.
        self.assertEqual(result["original_failure"]["input_program"], original.input_program)
        self.assertEqual(result["original_failure"]["expected_result"], original.expected_result)
        self.assertEqual(result["original_failure"]["actual_result"], original.actual_result)
        self.assertEqual(result["original_failure"]["failure_signature"],
                         list(original.failure_signature))
        self.assertEqual(result["original_failure"]["seed"], original.seed)
        self.assertEqual(result["original_failure"]["generator_version"], GENERATOR_VERSION)
        self.assertTrue(result["reproducible"])
        # Re-running the minimizer on the same inputs is stable.
        again = minimize_counterexample(
            original, candidates, evaluator=add_defective_execute,
        )
        self.assertEqual(again, result)

    def test_09_real_campaign_failure_branch_with_add_defect(self):
        with _add_defect_runner(self):
            result = run_campaign(count=200, write_artifact=True,
                                  artifact_path=Path(tempfile.gettempdir()) / "review_add_campaign.jsonl")
        self.assertGreater(len(result.failures), 0, "ADD defect did not produce campaign failures")
        self.assertEqual(len(result.records), 200)
        for seed in result.failures:
            record = next(item for item in result.records if item["seed"] == seed)
            self.assertEqual(record["status"], "FAIL")
            self.assertNotEqual(record["actual_result"], record["expected_result"])
            evidence = record["failure_evidence"]
            self.assertIsNotNone(evidence)
            self.assertEqual(evidence["minimization_status"], "REDUCED")
            minimized = evidence["minimized"]
            self.assertIsNotNone(minimized)
            self.assertIn("+", minimized["input_program"],
                          f"seed {seed}: minimized counterexample lost the ADD construct")
            self.assertLess(len(minimized["input_program"]), len(record["input_program"]))
            self.assertEqual(minimized["failure_signature"], evidence["original"]["failure_signature"])
            self.assertEqual(minimized["actual_result"] - minimized["expected_result"], 1)
            self.assertEqual(record["minimized_counterexample"]["status"], "REDUCED")
        # The written artifact must match the in-memory records.
        artifact = Path(tempfile.gettempdir()) / "review_add_campaign.jsonl"
        lines = [json.loads(line) for line in artifact.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(lines), 200)
        by_seed = {item["seed"]: item for item in lines}
        for seed in result.failures:
            self.assertEqual(by_seed[seed]["status"], "FAIL")
            self.assertEqual(by_seed[seed]["failure_evidence"]["minimization_status"], "REDUCED")
            self.assertIn("+", by_seed[seed]["failure_evidence"]["minimized"]["input_program"])

    def test_10_clean_campaign_has_no_failures(self):
        result = run_campaign(count=200, write_artifact=False)
        self.assertEqual(result.failures, ())
        self.assertEqual(len(result.records), 200)
        for record in result.records:
            self.assertEqual(record["actual_result"], record["expected_result"])
            self.assertIsNone(record["minimized_counterexample"])
            self.assertIsNone(record["failure_evidence"])
            self.assertTrue(all(record["determinism"].values()))

    def test_11_AC_controlled_parse_error_candidate_does_not_escape(self):
        """AC: a syntactically invalid candidate must be skipped, not raise."""
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        parse_candidate = ("fn main() -> Int { return }", 0)
        result = minimize_counterexample(
            original, (parse_candidate, ("fn main() -> Int { return 7 }", 7)),
            evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])

    def test_12_AC_controlled_runtime_error_candidate_does_not_escape(self):
        """AC: a candidate that raises a controlled runtime error must be
        skipped, not propagate."""
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        runtime_candidate = ("fn main() -> Int { return 1 / 0 }", 0)
        result = minimize_counterexample(
            original, (runtime_candidate, ("fn main() -> Int { return 7 }", 7)),
            evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])

    def test_13_AC_controlled_semantic_error_candidate_does_not_escape(self):
        """AC: a candidate with a v0.6 semantic/type error must be skipped."""
        original = make_failure_evidence(
            "fn main() -> Int { return 41 + (7) }", 48, 49, 12,
        )
        semantic_candidate = ("fn main() -> Int { return true }", 0)
        result = minimize_counterexample(
            original, (semantic_candidate, ("fn main() -> Int { return 7 }", 7)),
            evaluator=add_defective_execute,
        )
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])


# ---------------------------------------------------------------------------
# M5 adversarial checks
# ---------------------------------------------------------------------------

def _core(build):
    return build.core_build


class M5ProvenanceTests(unittest.TestCase):
    def test_14_fully_consistent_alternate_mxbc_with_stale_digest_rejected(self):
        source = "fn main() -> Int { return 41 + (7) }"
        build = compile_source_v08(source)
        alternate = compile_source_v08(
            "fn add(x: Int) -> Int { return x + 2 } fn main() -> Int { return add(41) }",
        ).core_build
        self.assertNotEqual(alternate.mxbc, build.core_build.mxbc)
        # The alternate is fully valid; only the original digest is stale.
        bad = dataclasses.replace(build.core_build, mxbc=alternate.mxbc)
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(dataclasses.replace(build, core_build=bad))

    def test_15_alternate_mxbc_new_digest_stale_source_map_rejected(self):
        build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        alternate = compile_source_v08(
            "fn add(x: Int) -> Int { return x + 2 } fn main() -> Int { return add(41) }",
        ).core_build
        import hashlib
        new_core = dataclasses.replace(
            build.core_build,
            mxbc=alternate.mxbc,
            artifact_digest=hashlib.sha256(alternate.mxbc).hexdigest(),
        )
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(dataclasses.replace(build, core_build=new_core))

    def test_16_AC_forged_self_consistent_core_model_tamper_rejected(self):
        """AC: a core whose semantic model was forged and whose digests were
        recomputed must be rejected. The verifier does not re-derive the MXBC
        from the model or cross-check node semantics, so this is a gap."""
        build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        core = build.core_build
        model = dataclasses.replace(core.semantic_model) if False else json.loads(
            json.dumps(core.semantic_model),
        )
        # Find the IntLiteral node carrying 41 and change it to 42.
        target = None
        for node in model["nodes"]:
            if node.get("kind") == "IntLiteral" and "41" in json.dumps(node.get("semantic"), default=str):
                target = node
                break
        self.assertIsNotNone(target, "could not locate IntLiteral 41 in the semantic model")
        serialized = json.dumps(target["semantic"], default=str).replace("41", "42", 1)
        target["semantic"] = json.loads(serialized)
        new_semantic_digest = _chain_digest("ATOM.SEM.V06:", model)
        typed = json.loads(json.dumps(core.typed_ir))
        typed["semantic_digest"] = new_semantic_digest
        new_typed_digest = _chain_digest("ATOM.TYPED.IR.V06:", typed)
        forged = dataclasses.replace(
            core,
            semantic_model=model,
            semantic_digest=new_semantic_digest,
            typed_ir=typed,
            typed_ir_digest=new_typed_digest,
        )
        # The artifact still computes 48 (41 + 7), not 49 (42 + 7).
        self.assertEqual(run_mxbc_v2(forged.mxbc)["value"], 48)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(dataclasses.replace(build, core_build=forged))

    def test_17_AC_build_identity_swap_rejected(self):
        """AC: swapping build.identity for a different source must be rejected
        because the identity is bound to the verified core."""
        build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        forged_identity = analyze_identity_v08("fn main() -> Int { return 1 + 2 }")
        swapped = dataclasses.replace(build, identity=forged_identity)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(swapped)

    def test_18_GAP_legitimate_build_of_different_source_is_accepted(self):
        """Documents the absence of an external anchor: a fully consistent
        build of a different source is accepted. Rejection would require an
        expected-source/anchor argument the API does not carry."""
        build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        other = compile_source_v08("fn main() -> Int { return 42 + (7) }")
        self.assertNotEqual(build.core_build.mxbc, other.core_build.mxbc)
        digest = verify_provenance_chain_v08(other)
        self.assertTrue(digest.startswith("ATOM.PROVENANCE.CHAIN.V08:"))

    def test_19_build_identity_preserved_and_bound_to_core_independently(self):
        build = compile_source_v08("fn main() -> Int { return add(41) } "
                                   "fn add(x: Int) -> Int { return x + 1 }")
        core = build.core_build
        identity = build.identity
        # 1. The identity equals a fresh analysis of the same source.
        fresh = analyze_identity_v08("fn main() -> Int { return add(41) } "
                                    "fn add(x: Int) -> Int { return x + 1 }")
        self.assertEqual(identity.semantic_digest, fresh.semantic_digest)
        self.assertEqual(identity.provenance_digest, fresh.provenance_digest)
        self.assertEqual(identity.canonical, fresh.canonical)
        # 2. Canonical record carries the core semantic model and call edges.
        record = canonical_deserialize(identity.canonical, domain="Program")
        self.assertEqual(record["semantic_model"], core.semantic_model)
        # 3. Call edges agree with the decoded MXBC CALL targets.
        decoded, _ = decode_mxbc_v2(core.mxbc)
        edges = set()
        names = {fn.name: index for index, fn in enumerate(decoded.functions)}
        for caller_index, function in enumerate(decoded.functions):
            for block in function.blocks:
                for instruction in block.instructions:
                    if instruction.opcode == "CALL":
                        edges.add((caller_index, names[instruction.operand[0]]))
        self.assertEqual(set(identity.call_edges), edges)
        # 4. Domain identities recompute independently from the core model.
        def canonical(record, domain):
            envelope = {"schema": "ATOM.SEMANTIC.IDENTITY", "version": 1,
                        "domain": domain, "record": record}
            return json.dumps(envelope, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":"), allow_nan=False).encode("utf-8")

        def domain_digest(domain, record):
            return "ATOM.ID.V1." + domain.upper() + ":" + hashlib.sha256(
                canonical(record, domain)).hexdigest()

        model = core.semantic_model
        expected_entities = [("Program", domain_digest(
            "Program", {"functions": [item["function_id"] for item in model["functions"]]}))]
        for key, domain in (("functions", "Function"), ("nodes", "ASTNode"),
                           ("bindings", "Binding"), ("scopes", "Scope"), ("types", "Type")):
            expected_entities.extend((domain, domain_digest(domain, item))
                                    for item in model[key])
        edge_records = [{"caller": a, "callee": b} for a, b in sorted(identity.call_edges)]
        expected_entities.extend(("CallEdge", domain_digest("CallEdge", item))
                                for item in edge_records)
        self.assertEqual(tuple(identity.identities), tuple(expected_entities))
        # 5. The semantic/provenance digests recompute independently.
        semantic_record = {"semantic_model": model, "call_edges": edge_records,
                           "identity_domains": [{"domain": d, "identity": i}
                                                for d, i in identity.identities]}
        self.assertEqual(
            identity.semantic_digest,
            "ATOM.SEMANTIC.V1:" + hashlib.sha256(canonical(semantic_record, "Program")).hexdigest(),
        )
        provenance_record = {"source_sha256": core.source_sha256,
                             "language": core.language,
                             "provenance": list(core.provenance)}
        self.assertEqual(
            identity.provenance_digest,
            "ATOM.PROVENANCE.V1:" + hashlib.sha256(
                canonical(provenance_record, "Program")).hexdigest(),
        )

    def test_20_source_map_opcode_and_binding_tampering_rejected(self):
        build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        core = build.core_build
        mutations = {}
        entries = list(core.source_map)
        mutations["opcode"] = list(entries)
        mutations["opcode"][0] = dict(entries[0], opcode="SUB")
        mutations["block_id"] = list(entries)
        mutations["block_id"][0] = dict(entries[0], block_id=99)
        mutations["instruction_index"] = list(entries)
        mutations["instruction_index"][0] = dict(entries[0], instruction_index=99)
        mutations["function_index"] = list(entries)
        mutations["function_index"][0] = dict(entries[0], function_index=99)
        mutations["mxbc_index_duplicate"] = list(entries)
        mutations["mxbc_index_duplicate"][1] = dict(entries[1], mxbc_instruction_index=0)
        mutations["reordered"] = tuple(reversed(entries))
        mutations["extra"] = tuple(entries) + (dict(entries[0]),)
        mutations["missing"] = tuple(entries[:-1])
        for name, bad_entries in mutations.items():
            with self.subTest(mutation=name):
                bad_core = dataclasses.replace(core, source_map=tuple(bad_entries))
                with self.assertRaises(SemanticIdentityError):
                    verify_provenance_chain_v08(dataclasses.replace(build, core_build=bad_core))

    def test_21_error_contract_malformed_inputs_all_semantic_identity_error(self):
        build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        core = build.core_build
        import hashlib
        valid_digest = hashlib.sha256(core.mxbc).hexdigest()
        bad_builds = {}

        def bad_build(**core_changes):
            return dataclasses.replace(build, core_build=dataclasses.replace(core, **core_changes))

        bad_builds["core_build_none"] = dataclasses.replace(build, core_build=None)
        bad_builds["build_none"] = None
        bad_builds["no_core_build"] = object()
        bad_builds["mxbc_bytearray"] = bad_build(mxbc=bytearray(core.mxbc))
        bad_builds["mxbc_str"] = bad_build(mxbc="not bytes")
        bad_builds["mxbc_none"] = bad_build(mxbc=None)
        bad_builds["digest_none"] = bad_build(artifact_digest=None)
        bad_builds["digest_int"] = bad_build(artifact_digest=123)
        bad_builds["digest_short"] = bad_build(artifact_digest="a" * 63)
        bad_builds["digest_uppercase"] = bad_build(artifact_digest="A" * 64)
        bad_builds["digest_nonhex"] = bad_build(artifact_digest="g" * 64)
        bad_builds["typed_ir_none"] = bad_build(typed_ir=None)
        bad_builds["typed_ir_list"] = bad_build(typed_ir=[])
        bad_builds["model_none"] = bad_build(semantic_model=None)
        bad_builds["model_list"] = bad_build(semantic_model=[])
        bad_builds["functions_none"] = bad_build(
            semantic_model={**core.semantic_model, "functions": None},
        )
        bad_builds["provenance_none"] = bad_build(provenance=None)
        bad_builds["source_map_none"] = bad_build(source_map=None)
        bad_builds["source_map_list"] = bad_build(source_map=[])
        bad_builds["verified_cfg_wrong"] = bad_build(verified_cfg=None)
        bad_builds["verification_wrong"] = bad_build(verification="NOT_VERIFIED")

        for name, bad in bad_builds.items():
            with self.subTest(case=name):
                with self.assertRaises(SemanticIdentityError):
                    verify_provenance_chain_v08(bad)

    def test_22_AC_docstring_error_contract_accuracy(self):
        """AC: the frozen docstring contract says SemanticIdentityError for
        every rejection; parse/semantic/type errors must follow it."""
        for source in (
            "fn main() -> Int { return }",
            "fn main() -> Int { return true }",
            "fn main() -> Int { return 1 + true }",
        ):
            with self.subTest(source=source), self.assertRaises(SemanticIdentityError):
                compile_source_v08(source)

    def test_23_AC_docstring_post_emission_defense_in_depth_documented(self):
        """AC: the docstring must document that the gate runs after emission
        as defense-in-depth and cannot prevent emission."""
        doc = (compile_source_v08.__doc__ or "")
        module_doc = (__import__("mx.semantic_identity_v08", fromlist=["__doc__"]).__doc__ or "")
        self.assertTrue(
            "post-emission" in doc.lower() or "after emission" in doc.lower()
            or "after the artifact" in doc.lower(),
            f"compile_source_v08 docstring lacks post-emission documentation:\n{doc}",
        )
        self.assertTrue(
            "post-emission" in module_doc.lower() or "after emission" in module_doc.lower(),
            "module docstring lacks post-emission documentation",
        )

    def test_24_cli_success_rejection_and_exit_codes(self):
        root = Path(REVIEW_ROOT)
        tool = root / "tools" / "atomc_v08.py"
        valid = root / "examples" / "self_hosting_v08" / "typed_expression_validator.atom"
        recursive = root / "examples" / "self_hosting_v08" / "cfg_block_validator.atom"
        # Find a genuinely recursive source if the example is not recursive.
        recursive_source = "fn recur(x: Int) -> Int { return recur(x) }"
        with tempfile.TemporaryDirectory() as tmp:
            recursive_path = Path(tmp) / "recursive.atom"
            recursive_path.write_text(recursive_source, encoding="utf-8")
            simple_path = Path(tmp) / "simple.atom"
            simple_path.write_text("fn main() -> Int { return 6 * 7 }\n", encoding="utf-8")

            completed = subprocess.run(
                [sys.executable, str(tool), str(valid), "--json"],
                cwd=str(root), capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            report = json.loads(completed.stdout)
            self.assertEqual(report["verification"], "MXBC_V2_VERIFIED")
            self.assertTrue(report["semantic_digest"].startswith("ATOM.SEMANTIC.V1:"))

            completed = subprocess.run(
                [sys.executable, str(tool), str(simple_path), "--run"],
                cwd=str(root), capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertIn("vm_output: 42", completed.stdout)

            completed = subprocess.run(
                [sys.executable, str(tool), str(recursive_path)],
                cwd=str(root), capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 1)
            self.assertIn("rejected by the v0.8 entry point", completed.stderr)
            self.assertNotIn("Traceback", completed.stderr)

            completed = subprocess.run(
                [sys.executable, str(tool), str(Path(tmp) / "missing.atom")],
                cwd=str(root), capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 2)
            self.assertIn("source file not found", completed.stderr)

    def test_25_post_emission_gate_order_and_tampered_emission_rejected(self):
        from unittest import mock
        import mx.semantic_identity_v08 as identity_module
        import mx.semantic_core_v06 as core_module
        order = []
        original_verify = identity_module.verify_provenance_chain_v08

        def spy_verify(build):
            order.append("verify")
            return original_verify(build)

        original_compile = core_module.compile_source_v06

        def emitting_then_tampering(*args, **kwargs):
            order.append("emit")
            build = original_compile(*args, **kwargs)
            tampered = bytearray(build.mxbc)
            tampered[-1] ^= 0x01
            return dataclasses.replace(build, mxbc=bytes(tampered))

        with mock.patch.object(identity_module, "verify_provenance_chain_v08", spy_verify), \
                mock.patch.object(core_module, "compile_source_v06", emitting_then_tampering):
            with self.assertRaises(SemanticIdentityError):
                compile_source_v08("fn main() -> Int { return 41 + (7) }")
        self.assertEqual(order[:2], ["emit", "verify"],
                         "the gate must run after the v0.6 emitter (post-emission)")
        def emitting_clean(*args, **kwargs):
            order.append("emit")
            return original_compile(*args, **kwargs)

        order.clear()
        with mock.patch.object(identity_module, "verify_provenance_chain_v08", spy_verify), \
                mock.patch.object(core_module, "compile_source_v06", emitting_clean):
            build = compile_source_v08("fn main() -> Int { return 41 + (7) }")
        self.assertEqual(order, ["emit", "verify", "emit"])
        self.assertEqual(build.core_build.verification, "MXBC_V2_VERIFIED")

    def test_26_chain_digest_deterministic_and_single_link_tamper_detected(self):
        build = compile_source_v08("fn main() -> Int { return add(41) } "
                                   "fn add(x: Int) -> Int { return x + 1 }")
        first = verify_provenance_chain_v08(build)
        second = verify_provenance_chain_v08(build)
        self.assertEqual(first, second)
        core = build.core_build
        import hashlib
        valid_digest = hashlib.sha256(core.mxbc).hexdigest()
        tampered = {
            "mxbc_byte_flip": dataclasses.replace(core, mxbc=bytes(
                bytearray(core.mxbc[:-1]) + bytearray([core.mxbc[-1] ^ 0x01]))),
            "artifact_digest_flip": dataclasses.replace(core, artifact_digest="0" * 64),
            "semantic_model_constant_no_digest_update": dataclasses.replace(
                core, semantic_model=json.loads(json.dumps(core.semantic_model))
                | {"nodes": core.semantic_model["nodes"][:1]}),
            "typed_ir_digest_flip": dataclasses.replace(core, typed_ir_digest="0" * 64),
            "provenance_dropped": dataclasses.replace(core, provenance=core.provenance[:-1]),
            "source_map_digest_flip": dataclasses.replace(core, source_map_digest="0" * 64),
            "verified_cfg_swap": dataclasses.replace(core, verified_cfg=None),
        }
        for name, bad_core in tampered.items():
            with self.subTest(tamper=name):
                with self.assertRaises(SemanticIdentityError):
                    verify_provenance_chain_v08(dataclasses.replace(build, core_build=bad_core))


def _chain_digest(prefix, value):
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                        separators=(",", ":"), allow_nan=False).encode("utf-8")
    return prefix + hashlib.sha256(payload).hexdigest()


if __name__ == "__main__":
    unittest.main(verbosity=2)