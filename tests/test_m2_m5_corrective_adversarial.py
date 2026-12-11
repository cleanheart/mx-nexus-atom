"""Adversarial regression tests for the M2 minimizer and M5 provenance gates.

Scope
-----
C1  M2 minimizer rejection/acceptance edges: forged original signature, a
    candidate whose supplied expected is forged (the minimizer must recompute
    the expected independently), a same-delta candidate with a different
    opcode/construct, and a candidate that does not fail at all.
C2  The real campaign failure branch for ``41+(7)`` with an ADD-specific
    selective defect, asserting the minimized source/expected/actual and the
    construct identity, plus a real ``run_campaign`` failure branch.
C3  M5 alternate MXBC whose dependent fields are consistent but whose
    ``artifact_digest`` is stale, a stale build-identity/core artifact pair, a
    forged but internally self-consistent core, build.identity/source mismatch,
    and the declared error/CLI contracts.

How the injected defects work
----------------------------
The repository's compiler and VM are correct for valid programs, so the M2
failure branches need a defect.  The defect is injected *after compilation and
before execution* by replacing the decoded-program hook used by
``mx.runtime_mxbc_v2.run_mxbc_v2``.  The program is still produced by the real
``mx.semantic_identity_v08.compile_source_v08`` and is still executed by the real
``mx.runtime_mxbc_v2.run_mxbc_v2`` execution loop; only the decoded CONST_INT
operand of an ADD (or ADD/SUB) is shifted.  No standalone evaluator or
post-hoc result mutation is used.  The construct identity and the independent
expected value are derived from the clean compiled artifact.

The test-only mutation is a fixture, not a claim that production ATOM has this
defect.  It exists to exercise the production failure paths deterministically.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from dataclasses import replace
from pathlib import Path

import mx.runtime_mxbc_v2 as runtime_mxbc_v2
from mx.control_flow_v2 import verify_cfg
from mx.bytecode_v2 import decode_mxbc_v2, encode_mxbc_v2
from mx.semantic_identity_v08 import (
    SemanticIdentityError,
    _compute_provenance_chain_digest_v08,
    compile_source_v08,
    verify_provenance_chain_v08,
)
from mx.runtime_mxbc_v2 import run_mxbc_v2
from mx.v08_property_campaign import (
    CampaignOracleError,
    independent_expected,
    make_failure_evidence,
    minimize_counterexample,
    run_campaign,
)
import mx.v08_property_campaign as v08_campaign

ROOT = Path(__file__).resolve().parents[1]

ADD_SOURCE = "fn main() -> Int { return 41 + (7) }"
ADD_EXPECTED = 48
SUB_SOURCE = "fn main() -> Int { return 41 - (7) }"
SUB_MIN_SOURCE = "fn main() -> Int { return 41-7 }"
SUB_EXPECTED = 34
ALT_SOURCE = "fn main() -> Int { return 42 + (7) }"
CAMPAIGN_SEED = 20261210


# ---------------------------------------------------------------------------
# Test-only runtime defect fixtures (real compiler + real VM execution loop)
# ---------------------------------------------------------------------------

def _bump_add_right(program, delta=1):
    """Return a copy of a decoded CFG with every ADD right operand +delta.

    Handles the right operand being a CONST_INT or a NEG-wrapped CONST_INT so
    the effective right-hand value increases by ``delta``.
    """
    functions = []
    for function in program.functions:
        blocks = []
        for block in function.blocks:
            instructions = list(block.instructions)
            for index, instruction in enumerate(instructions):
                if instruction.opcode != "ADD":
                    continue
                if index >= 1 and instructions[index - 1].opcode == "CONST_INT":
                    instructions[index - 1] = replace(
                        instructions[index - 1],
                        operand=instructions[index - 1].operand + delta,
                    )
                elif (index >= 2
                      and instructions[index - 1].opcode == "NEG"
                      and instructions[index - 2].opcode == "CONST_INT"):
                    # -(c) + delta == -(c - delta)
                    instructions[index - 2] = replace(
                        instructions[index - 2],
                        operand=instructions[index - 2].operand - delta,
                    )
            blocks.append(replace(block, instructions=tuple(instructions)))
        functions.append(replace(function, blocks=tuple(blocks)))
    return replace(program, functions=tuple(functions))


def _decrement_add_sub_left(program, delta=-1):
    """Return a copy of a decoded CFG with ADD/SUB left constants shifted.

    Used to build a same-delta, different-opcode failure: both ``41+(7)`` and
    ``41-(7)`` lose one from the left constant, so both report a -1 delta but
    through different opcodes/constructs.
    """
    functions = []
    for function in program.functions:
        blocks = []
        for block in function.blocks:
            instructions = list(block.instructions)
            for index, instruction in enumerate(instructions):
                if (instruction.opcode in ("ADD", "SUB")
                        and index >= 2
                        and instructions[index - 2].opcode == "CONST_INT"):
                    instructions[index - 2] = replace(
                        instructions[index - 2],
                        operand=instructions[index - 2].operand + delta,
                    )
            blocks.append(replace(block, instructions=tuple(instructions)))
        functions.append(replace(function, blocks=tuple(blocks)))
    return replace(program, functions=tuple(functions))


@contextmanager
def _decoded_program_mutator(mutator):
    """Run the real VM over a mutated decoded program; compilation stays clean."""
    original_decode = runtime_mxbc_v2.decode_mxbc_v2

    def decode(data):
        program, debug = original_decode(data)
        return mutator(program), debug

    runtime_mxbc_v2.decode_mxbc_v2 = decode
    try:
        yield
    finally:
        runtime_mxbc_v2.decode_mxbc_v2 = original_decode


@contextmanager
def _add_right_bug(delta=1):
    """ADD right-operand defect: 41+(7) executes as 49."""
    with _decoded_program_mutator(
            lambda program: _bump_add_right(program, delta)):
        yield


@contextmanager
def _add_sub_left_bug(delta=-1):
    """ADD/SUB left-constant defect: both 41+(7) and 41-(7) lose one."""
    with _decoded_program_mutator(
            lambda program: _decrement_add_sub_left(program, delta)):
        yield


def _run_defective(source, mutator):
    """Compile with the production compiler, execute with the real VM + defect."""
    with _decoded_program_mutator(mutator):
        build = compile_source_v08(source, "en")
        return run_mxbc_v2(build.core_build.mxbc)["value"]


def _run_clean(source):
    build = compile_source_v08(source, "en")
    return run_mxbc_v2(build.core_build.mxbc)["value"]


# ---------------------------------------------------------------------------
# C3 helpers: forge a core whose digests/CFG agree with a swapped MXBC while
# the semantic model still contains a different literal.
# ---------------------------------------------------------------------------

def _canonical_json_bytes(value):
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"), allow_nan=False,
    ).encode("utf-8")


def _source_map_digest(source_sha256, artifact_digest, entries):
    """The v0.6 source-map digest formula, replicated for the forgery fixture."""
    payload = {
        "source_sha256": source_sha256,
        "artifact_digest": artifact_digest,
        "entries": list(entries),
    }
    return ("ATOM.CFG.SOURCE.MAP.V06:"
            + hashlib.sha256(_canonical_json_bytes(payload)).hexdigest())


def _mxbc_constants(core):
    decoded, _ = decode_mxbc_v2(core.mxbc)
    return tuple(
        instruction.operand
        for function in decoded.functions
        for block in function.blocks
        for instruction in block.instructions
        if instruction.opcode == "CONST_INT"
    )


def _model_int_literal(core):
    """The Int literal in the single-return program's binary left operand."""
    body = core.semantic_model["functions"][0]["body"]["statements"][0]["value"]
    return body["left"]["value"]


# ---------------------------------------------------------------------------
# C1: M2 minimizer rejection edges
# ---------------------------------------------------------------------------

class M2MinimizerRejectionTests(unittest.TestCase):
    def test_original_replay_cannot_be_disabled_by_legacy_flag(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 120)
        with _add_right_bug():
            result = minimize_counterexample(
                original, (), verify_original=False,
            )
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertFalse(result["reproducible"])

    def test_forged_original_expected_is_rejected_by_independent_oracle(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 121)
        forged = replace(original, expected_result=999,
                         failure_signature=("INT_RESULT_MISMATCH", -950))
        with _add_right_bug():
            with self.assertRaisesRegex(ValueError, "independent oracle"):
                minimize_counterexample(forged, ())

    def test_forged_original_actual_is_rejected_by_evaluator_replay(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 122)
        forged = replace(original, actual_result=50,
                         failure_signature=("INT_RESULT_MISMATCH", 2))
        with _add_right_bug():
            with self.assertRaisesRegex(ValueError, "not reproducible"):
                minimize_counterexample(forged, ())

    def test_forged_original_construct_identity_is_rejected(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 1230)
        forged = replace(original, construct_identity=(("SUB",),))
        with _add_right_bug():
            with self.assertRaisesRegex(ValueError, "recomputed from source"):
                minimize_counterexample(forged, ())

    def test_original_replay_exception_is_reported_and_rejected(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 1231)
        def broken_evaluator(source):
            raise RuntimeError("replay fixture failure")
        with self.assertRaisesRegex(ValueError, "original source replay failed"):
            minimize_counterexample(original, (), evaluator=broken_evaluator)

    def test_original_source_without_failure_is_rejected(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 1232)
        with self.assertRaisesRegex(ValueError, "actual result is not reproducible"):
            minimize_counterexample(
                original, (), evaluator=lambda source: 48,
                oracle=lambda source: 48,
            )
    def test_c1_forged_original_failure_signature_is_rejected(self):
        # The evidence really failed with +1 (48 vs 49) but forges a +2
        # signature.  A candidate with a genuine +2 mismatch (41+6 under a
        # +2 defect) would satisfy the old signer; the fixed minimizer must
        # recompute the signature from expected/actual and reject the evidence.
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 123)
        forged = replace(original, failure_signature=("INT_RESULT_MISMATCH", 2))
        candidates = (("fn main() -> Int { return 41+6 }", 47),)
        with _add_right_bug(delta=2):
            result = minimize_counterexample(forged, candidates)
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])
        self.assertFalse(result["reproducible"])
        rejections = {source: reason for source, reason in result["candidate_rejections"]}
        # The forged original evidence is rejected before candidate reduction.
        self.assertEqual(rejections["original"], "forged_signature")
        self.assertNotIn("fn main() -> Int { return 41+6 }", rejections)

    def test_c1_forged_candidate_expected_is_not_trusted(self):
        # "return 49" is correct; supplying 48 forges a +1 mismatch.  The
        # minimizer must recompute the expected independently and reject it.
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 124)
        candidates = (("fn main() -> Int { return 49 }", 48),)
        with _add_right_bug():
            result = minimize_counterexample(original, candidates)
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])
        self.assertFalse(result["reproducible"])

    def test_c1_same_delta_different_opcode_is_rejected(self):
        # With the left-constant defect: 41+(7) -> 47 (delta -1) and
        # 41-(7) -> 33 (delta -1).  Same numeric delta, different opcode and
        # ADD/MUL-style construct, so the candidate is not a valid reduction.
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 47, 125)
        candidates = ((SUB_MIN_SOURCE, SUB_EXPECTED),)
        with _add_sub_left_bug():
            result = minimize_counterexample(original, candidates)
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])

    def test_c1_no_failure_candidate_is_rejected(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 126)
        candidates = (("fn main() -> Int { return 7 }", 7),)
        with _add_right_bug():
            result = minimize_counterexample(original, candidates)
        self.assertEqual(result["status"], "NO_REDUCTION")
        self.assertIsNone(result["minimized_failure"])
        self.assertFalse(result["reproducible"])


# ---------------------------------------------------------------------------
# C2: real campaign failure branch for 41+(7)
# ---------------------------------------------------------------------------

class M2CampaignFailureBranchTests(unittest.TestCase):
    def _campaign_candidates(self, value, delta):
        # The same candidate tuple run_campaign builds for a failing case.
        return (
            (f"fn main() -> Int {{ return {value} }}", value),
            (f"fn main() -> Int {{ return {delta} }}", delta),
            (f"fn main() -> Int {{ return 0 + ({delta}) }}", delta),
            (f"fn main() -> Int {{ return {value}+{delta} }}", value + delta),
        )

    def test_c2_41_plus_7_minimizes_to_smaller_add_with_original_expected(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 20261211)
        candidates = self._campaign_candidates(41, 7)
        with _add_right_bug():
            result = minimize_counterexample(original, candidates)

        self.assertEqual(result["status"], "REDUCED")
        minimized = result["minimized_failure"]
        self.assertEqual(minimized["input_program"], "fn main() -> Int { return 41+7 }")
        self.assertEqual(minimized["expected_result"], ADD_EXPECTED)
        self.assertEqual(minimized["actual_result"], 49)
        self.assertEqual(minimized["failure_signature"], ["INT_RESULT_MISMATCH", 1])
        # The construct identity is opcode-only in the fixed minimizer; the
        # ADD construct is retained even though the exact ADD_CONST operands
        # are not part of the descriptor.
        self.assertEqual([list(item) for item in minimized["construct_identity"]],
                         [["ADD"]])
        self.assertLess(len(minimized["input_program"]), len(ADD_SOURCE))

        # The original evidence is frozen and copied unchanged.
        self.assertEqual(result["original_failure"]["input_program"], ADD_SOURCE)
        self.assertEqual(result["original_failure"]["expected_result"], ADD_EXPECTED)
        self.assertEqual(result["original_failure"]["actual_result"], 49)
        self.assertEqual(result["original_failure"]["failure_signature"],
                         ["INT_RESULT_MISMATCH", 1])

        # Replay: the minimized source still fails under the real ADD defect
        # and computes the original expected under the clean production VM.
        self.assertEqual(
            _run_defective("fn main() -> Int { return 41+7 }",
                           lambda program: _bump_add_right(program, 1)),
            49,
        )
        self.assertEqual(_run_clean("fn main() -> Int { return 41+7 }"), 48)

    def test_c2_real_campaign_failure_branch_reduces_every_failing_case(self):
        with _add_right_bug():
            result = run_campaign(count=25, seed=CAMPAIGN_SEED, write_artifact=False)

        self.assertGreater(len(result.failures), 0)
        self.assertEqual(len(result.records), 25)
        for record in (result.records[index] for index in result.failures):
            with self.subTest(seed=record["seed"]):
                self.assertEqual(record["status"], "FAIL")
                self.assertEqual(record["actual_result"],
                                 record["expected_result"] + 1)
                counterexample = record["minimized_counterexample"]
                self.assertEqual(counterexample["status"], "REDUCED")
                minimized = counterexample["minimized_failure"]
                # The minimized expected/actual are recomputed by the clean VM
                # and the defective ADD runner; a different ADD expression
                # (for example 0+(delta)) legitimately has different values.
                self.assertEqual(minimized["expected_result"],
                                 _run_clean(minimized["input_program"]))
                self.assertEqual(
                    minimized["actual_result"],
                    _run_defective(minimized["input_program"],
                                   lambda program: _bump_add_right(program, 1)),
                )
                self.assertEqual(minimized["failure_signature"],
                                 ["INT_RESULT_MISMATCH", 1])
                self.assertEqual([list(item) for item in minimized["construct_identity"]],
                                 [["ADD"]])
                self.assertLess(len(minimized["input_program"]),
                                len(record["input_program"]))
                self.assertIsNotNone(counterexample["candidate_rejections"])

# ---------------------------------------------------------------------------
# C3: M5 provenance/digest adversarial cases
# ---------------------------------------------------------------------------

def _rebind_forged_cfg_build(build, forged_cfg):
    """Rebind all unkeyed digests around a structurally valid forged CFG."""
    if not verify_cfg(forged_cfg):
        raise AssertionError("forged CFG must remain structurally valid")
    decoded, debug = decode_mxbc_v2(build.core_build.mxbc)
    artifact = encode_mxbc_v2(forged_cfg, debug_records=debug)
    core = replace(
        build.core_build,
        mxbc=artifact,
        verified_cfg=forged_cfg,
        artifact_digest=hashlib.sha256(artifact).hexdigest(),
    )
    core = replace(
        core,
        source_map_digest=_source_map_digest(
            core.source_sha256, core.artifact_digest, core.source_map
        ),
    )
    identity = replace(
        build.identity,
        artifact_digest=core.artifact_digest,
        source_map_digest=core.source_map_digest,
    )
    forged = replace(build, core_build=core, identity=identity)
    forged = replace(
        forged,
        provenance_chain_digest=_compute_provenance_chain_digest_v08(forged),
    )
    return forged


class M5ProvenanceAdversarialTests(unittest.TestCase):
    def setUp(self):
        self.original = compile_source_v08(ADD_SOURCE, "en")
        self.alternate = compile_source_v08(ALT_SOURCE, "en")

    def test_c3_alternate_mxbc_fields_consistent_but_stale_artifact_digest(self):
        original = self.original
        alternate = self.alternate
        self.assertNotEqual(alternate.core_build.mxbc, original.core_build.mxbc)

        # The alternate core is fully consistent with its own MXBC...
        self.assertEqual(
            alternate.core_build.artifact_digest,
            hashlib.sha256(alternate.core_build.mxbc).hexdigest(),
        )
        # ...but its artifact_digest is stale, pointing at the original bytes.
        stale_core = replace(
            alternate.core_build,
            artifact_digest=original.core_build.artifact_digest,
        )
        self.assertEqual(stale_core.mxbc, alternate.core_build.mxbc)
        self.assertEqual(len(stale_core.artifact_digest), 64)
        self.assertTrue(
            all(character in "0123456789abcdef"
                for character in stale_core.artifact_digest)
        )
        with self.assertRaisesRegex(SemanticIdentityError,
                                    "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(alternate, core_build=stale_core))

    def test_required_identity_digests_reject_empty_missing_and_malformed_values(self):
        for field in ("artifact_digest", "source_map_digest"):
            for invalid in ("", None, "z" * 64):
                with self.subTest(field=field, invalid=repr(invalid)):
                    identity = replace(self.original.identity, **{field: invalid})
                    forged = replace(self.original, identity=identity)
                    with self.assertRaisesRegex(
                        SemanticIdentityError, "missing or malformed required"
                    ):
                        verify_provenance_chain_v08(forged)

    def test_changed_source_map_with_recomputed_digest_is_rejected(self):
        core = self.original.core_build
        entries = [dict(item) for item in core.source_map]
        entries[0]["node_id"] = next(
            item["node_id"] for item in core.semantic_model["nodes"]
            if item["node_id"] != entries[0]["node_id"]
        )
        forged_core = replace(core, source_map=tuple(entries))
        forged_core = replace(
            forged_core,
            source_map_digest=_source_map_digest(
                forged_core.source_sha256,
                forged_core.artifact_digest,
                forged_core.source_map,
            ),
        )
        forged_identity = replace(
            self.original.identity,
            source_map_digest=forged_core.source_map_digest,
        )
        forged = replace(self.original, core_build=forged_core,
                         identity=forged_identity)
        forged = replace(
            forged,
            provenance_chain_digest=_compute_provenance_chain_digest_v08(forged),
        )
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(forged)

    def test_structurally_valid_forged_branch_target_is_rejected_by_source_rebuild(self):
        source = (
            "fn main(flag: Bool) -> Int { "
            "if (flag) { return 1 } else { return 2 } }"
        )
        build = compile_source_v08(source, "en")
        decoded, _ = decode_mxbc_v2(build.core_build.mxbc)
        functions = []
        changed = False
        for function in decoded.functions:
            blocks = []
            for block in function.blocks:
                if block.terminator.opcode == "BRANCH" and not changed:
                    left, right = block.terminator.operand
                    block = replace(
                        block,
                        terminator=replace(block.terminator, operand=(right, left)),
                    )
                    changed = True
                blocks.append(block)
            functions.append(replace(function, blocks=tuple(blocks)))
        self.assertTrue(changed)
        forged_cfg = replace(decoded, functions=tuple(functions))
        self.assertTrue(verify_cfg(forged_cfg))
        forged = _rebind_forged_cfg_build(build, forged_cfg)
        with self.assertRaisesRegex(SemanticIdentityError, "source semantic rebuild mismatch"):
            verify_provenance_chain_v08(forged)

    def test_structurally_valid_forged_jump_target_is_rejected_by_source_rebuild(self):
        source = (
            "fn main() -> Int { let x: Int = 0; "
            "while (x < 2) { x = x + 1; } return x; }"
        )
        build = compile_source_v08(source, "en")
        decoded, _ = decode_mxbc_v2(build.core_build.mxbc)
        functions = []
        changed = False
        for function in decoded.functions:
            blocks = []
            for block in function.blocks:
                if (block.terminator.opcode == "JUMP" and block.block_id > 0
                        and not changed):
                    old_target = block.terminator.operand
                    new_target = max(item.block_id for item in function.blocks)
                    if new_target != old_target:
                        block = replace(
                            block,
                            terminator=replace(block.terminator, operand=new_target),
                        )
                        changed = True
                blocks.append(block)
            functions.append(replace(function, blocks=tuple(blocks)))
        self.assertTrue(changed)
        forged_cfg = replace(decoded, functions=tuple(functions))
        self.assertTrue(verify_cfg(forged_cfg))
        forged = _rebind_forged_cfg_build(build, forged_cfg)
        with self.assertRaisesRegex(SemanticIdentityError, "source semantic rebuild mismatch"):
            verify_provenance_chain_v08(forged)

    def test_c3_stale_build_identity_core_artifact_pair_rejected(self):
        older = compile_source_v08("fn main() -> Int { return 1 + (1) }", "en")
        newer = compile_source_v08(ADD_SOURCE, "en")
        self.assertNotEqual(older.core_build.mxbc, newer.core_build.mxbc)

        # The core is internally consistent (older MXBC + older digest) but the
        # build identity/artifact binding still names the newer emission.
        mismatched = replace(newer, core_build=older.core_build)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(mismatched)

    def test_c3_forged_but_internally_self_consistent_core_is_rejected(self):
        original = compile_source_v08(ADD_SOURCE, "en")            # 41+(7) -> 48
        honest = compile_source_v08(ALT_SOURCE, "en")              # 42+(7) -> 49

        decoded_original, _ = decode_mxbc_v2(original.core_build.mxbc)
        forged_core = replace(
            honest.core_build,
            mxbc=original.core_build.mxbc,
            verified_cfg=decoded_original,
            artifact_digest=hashlib.sha256(original.core_build.mxbc).hexdigest(),
        )
        forged_core = replace(
            forged_core,
            source_map_digest=_source_map_digest(
                forged_core.source_sha256,
                forged_core.artifact_digest,
                forged_core.source_map,
            ),
        )

        # The forgery is self-consistent in every digest and in the verified
        # CFG: the swapped MXBC hashes to artifact_digest, the decoded CFG
        # equals verified_cfg, and the source-map digest covers that artifact.
        self.assertEqual(
            forged_core.artifact_digest,
            hashlib.sha256(forged_core.mxbc).hexdigest(),
        )
        self.assertEqual(forged_core.verified_cfg, decode_mxbc_v2(forged_core.mxbc)[0])
        self.assertEqual(
            forged_core.source_map_digest,
            _source_map_digest(
                forged_core.source_sha256,
                forged_core.artifact_digest,
                forged_core.source_map,
            ),
        )
        # ...but the semantic model still says 42+(7) while the MXBC emits
        # 41+(7): that is the forged binding the verifier must reject.
        self.assertEqual(_model_int_literal(forged_core), 42)
        self.assertIn(41, _mxbc_constants(forged_core))
        self.assertNotIn(42, _mxbc_constants(forged_core))

        forged_identity = replace(
            honest.identity,
            artifact_digest=forged_core.artifact_digest,
            source_map_digest=forged_core.source_map_digest,
        )
        forged_build = replace(honest, core_build=forged_core,
                               identity=forged_identity)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(forged_build)

    def test_c3_stale_stored_chain_digest_is_rejected(self):
        older = compile_source_v08("fn main() -> Int { return 1 + (1) }", "en")
        newer = compile_source_v08(ADD_SOURCE, "en")
        self.assertTrue(verify_provenance_chain_v08(older).startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"))
        self.assertTrue(verify_provenance_chain_v08(newer).startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"))
        # Both builds verify individually, but this build pairs the older,
        # fully valid core/identity with the newer build's stored chain digest.
        stale = replace(newer, core_build=older.core_build, identity=older.identity)
        self.assertEqual(stale.core_build, older.core_build)
        self.assertEqual(stale.identity, older.identity)
        self.assertNotEqual(stale.provenance_chain_digest,
                            older.provenance_chain_digest)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(stale)

    def test_c3_build_identity_source_mismatch_is_rejected(self):
        mismatched = replace(self.original, identity=self.alternate.identity)
        with self.assertRaises(SemanticIdentityError) as context:
            verify_provenance_chain_v08(mismatched)
        self.assertIn("identity", str(context.exception).lower())

        reverse = replace(self.alternate, identity=self.original.identity)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(reverse)


# ---------------------------------------------------------------------------
# Error contract, CLI and minimizer result contract
# ---------------------------------------------------------------------------

class ErrorAndCliContractTests(unittest.TestCase):
    def setUp(self):
        self.build = compile_source_v08(ADD_SOURCE, "en")

    def test_error_malformed_build_raises_declared_type(self):
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(object())
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(
                self.build,
                core_build=replace(self.build.core_build, mxbc="not bytes"),
            ))
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(
                self.build,
                core_build=replace(self.build.core_build, artifact_digest=None),
            ))

    def test_error_compile_entry_wraps_backend_error_as_declared_type(self):
        with self.assertRaises(SemanticIdentityError):
            compile_source_v08("fn main() -> Int { return true }", "en")

    def test_minimizer_result_contract_keys_and_statuses(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 555)
        candidates = (("fn main() -> Int { return 41+7 }", 48),)
        with _add_right_bug():
            reduced = minimize_counterexample(original, candidates)
        self.assertEqual(reduced["status"], "REDUCED")
        self.assertTrue(reduced["reproducible"])
        for key in ("status", "original_failure", "minimized_failure",
                    "reproducible", "candidate_rejections"):
            self.assertIn(key, reduced)
        self.assertEqual(reduced["minimized_failure"]["expected_result"], 48)

        no_reduction = minimize_counterexample(
            original, (("fn main() -> Int { return 7 }", 7),),
            evaluator=lambda source: 49 if source == ADD_SOURCE else 7,
            oracle=lambda source: 48 if source == ADD_SOURCE else 7,
        )
        self.assertEqual(no_reduction["status"], "NO_REDUCTION")
        self.assertIsNone(no_reduction["minimized_failure"])
        self.assertFalse(no_reduction["reproducible"])

    def test_cli_json_report_is_consistent(self):
        with tempfile.NamedTemporaryFile(
                "w", suffix=".atom", delete=False, encoding="utf-8"
        ) as handle:
            handle.write(ADD_SOURCE)
            path = handle.name
        try:
            process = subprocess.run(
                [sys.executable, str(ROOT / "tools/atomc_v08.py"), path, "--json", "--run"],
                cwd=str(ROOT), capture_output=True, text=True,
            )
            self.assertEqual(process.returncode, 0, process.stderr)
            report = json.loads(process.stdout)
            build = compile_source_v08(ADD_SOURCE, "en")
            self.assertEqual(report["verification"], "MXBC_V2_VERIFIED")
            self.assertEqual(
                report["mxbc_sha256"],
                hashlib.sha256(build.core_build.mxbc).hexdigest(),
            )
            self.assertEqual(report["semantic_digest"],
                             build.identity.semantic_digest)
            self.assertEqual(report["provenance_digest"],
                             build.identity.provenance_digest)
            self.assertEqual(report["vm_output"], 48)
        finally:
            os.unlink(path)

    def test_cli_recursive_source_rejects_without_traceback(self):
        source = "fn recur(x: Int) -> Int { return recur(x) }"
        with tempfile.NamedTemporaryFile(
                "w", suffix=".atom", delete=False, encoding="utf-8"
        ) as handle:
            handle.write(source)
            path = handle.name
        try:
            process = subprocess.run(
                [sys.executable, str(ROOT / "tools/atomc_v08.py"), path],
                cwd=str(ROOT), capture_output=True, text=True,
            )
            self.assertEqual(process.returncode, 1)
            self.assertIn("rejected by the v0.8 entry point", process.stderr)
            self.assertNotIn("Traceback", process.stderr)
        finally:
            os.unlink(path)




# ---------------------------------------------------------------------------
# Direct independent-oracle coverage: calls, loops, limits and rejection
# ---------------------------------------------------------------------------

class IndependentOracleFunctionAndLoopTests(unittest.TestCase):
    def test_arithmetic_expression(self):
        self.assertEqual(independent_expected(
            "fn main() -> Int { return 3 + 4 * 2 }"
        ), 11)

    def test_valid_function_call(self):
        source = (
            "fn inc(x: Int) -> Int { return x + 1 } "
            "fn main() -> Int { return inc(4) }"
        )
        self.assertEqual(independent_expected(source), 5)

    def test_multiple_nested_function_calls(self):
        source = (
            "fn inc(x: Int) -> Int { return x + 1 } "
            "fn add(a: Int, b: Int) -> Int { return a + b } "
            "fn main() -> Int { return add(inc(1), inc(add(2, 3))) }"
        )
        self.assertEqual(independent_expected(source), 8)

    def test_function_call_wrong_argument_count_is_rejected(self):
        source = (
            "fn add(a: Int, b: Int) -> Int { return a + b } "
            "fn main() -> Int { return add(1) }"
        )
        with self.assertRaisesRegex(CampaignOracleError, "wrong argument count"):
            independent_expected(source)

    def test_recursive_call_is_rejected_at_depth_limit(self):
        source = (
            "fn recur(x: Int) -> Int { return recur(x + 1) } "
            "fn main() -> Int { return recur(0) }"
        )
        with self.assertRaisesRegex(CampaignOracleError, "call depth limit"):
            independent_expected(source)

    def test_function_call_wrong_argument_type_is_rejected(self):
        source = (
            "fn add(x: Int) -> Int { return x + 1 } "
            "fn main() -> Int { return add(true) }"
        )
        with self.assertRaisesRegex(CampaignOracleError, "argument 'x' requires Int"):
            independent_expected(source)

    def test_while_loop_returns_correct_result(self):
        source = (
            "fn main() -> Int { let i: Int = 0; "
            "while (i < 4) { i = i + 1; } return i; }"
        )
        self.assertEqual(independent_expected(source), 4)

    def test_for_loop_returns_correct_result(self):
        source = (
            "fn main() -> Int { let total: Int = 0; "
            "for (let i: Int = 0; i < 5; i = i + 1) { "
            "total = total + i; } return total; }"
        )
        self.assertEqual(independent_expected(source), 10)

    def test_nested_loops_share_bounded_loop_accounting(self):
        source = (
            "fn main() -> Int { let total: Int = 0; "
            "for (let outer: Int = 0; outer < 2; outer = outer + 1) { "
            "for (let inner: Int = 0; inner < 3; inner = inner + 1) { "
            "total = total + 1; } } return total; }"
        )
        self.assertEqual(independent_expected(source), 6)

    def test_loop_limit_exceeded_is_rejected(self):
        source = "fn main() -> Int { let i: Int = 0; while (true) { i = i + 1; } return i; }"
        with patch_oracle_loop_limit(2):
            with self.assertRaisesRegex(CampaignOracleError, "loop limit exceeded"):
                independent_expected(source)

    def test_for_loop_limit_exceeded_is_rejected(self):
        source = (
            "fn main() -> Int { "
            "for (let i: Int = 0; i < 5; i = i + 1) { } return 0; }"
        )
        with patch_oracle_loop_limit(1):
            with self.assertRaisesRegex(CampaignOracleError, "loop limit exceeded"):
                independent_expected(source)

    def test_invalid_loop_condition_is_rejected(self):
        source = "fn main() -> Int { while (1) { return 1; } return 0; }"
        with self.assertRaisesRegex(CampaignOracleError, "while condition requires Bool"):
            independent_expected(source)

    def test_invalid_for_loop_condition_is_rejected(self):
        source = (
            "fn main() -> Int { "
            "for (let i: Int = 0; 1; i = i + 1) { return 1; } return 0; }"
        )
        with self.assertRaisesRegex(CampaignOracleError, "for condition requires Bool"):
            independent_expected(source)

    def test_malformed_source_is_rejected(self):
        with self.assertRaises(CampaignOracleError):
            independent_expected("fn main() -> Int { return ( }")

    def test_oracle_evaluator_replay_mismatch_rejects_minimization(self):
        original = make_failure_evidence(ADD_SOURCE, ADD_EXPECTED, 49, 2026121201)
        with self.assertRaisesRegex(ValueError, "actual result is not reproducible"):
            minimize_counterexample(
                original, (),
                evaluator=lambda _source: 50,
                oracle=independent_expected,
            )


def patch_oracle_loop_limit(limit):
    from unittest.mock import patch
    return patch.object(v08_campaign, "_MAX_ORACLE_LOOPS", limit)


if __name__ == "__main__":
    unittest.main()