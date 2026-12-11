"""Deterministic v0.8 property campaign.

The campaign generates a reproducible, seeded set of Int arithmetic programs,
compiles every case through the v0.8 compiler entry point and records, for
each case:

* the input program and the deterministic seed that produced it,
* the expected reference result and the actual VM result,
* the canonical semantic digest, the canonical byte hash and byte length,
* the provenance digest and the MXBC artifact digest,
* a double-compile determinism verdict (semantic digest, canonical bytes and
  emitted bytecode compared across two independent compilations),
* a minimized counterexample when a case fails, otherwise null.

The campaign is a property campaign over the Int arithmetic expression subset.
It is not arbitrary-AST property testing and it does not prove semantic
preservation for the whole language.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import random

from .semantic_identity_v08 import compile_source_v08

GENERATOR_VERSION = "ATOM-PROP-V08-2"
CAMPAIGN_SEED = 20261210
DEFAULT_COUNT = 1000
DEFAULT_ARTIFACT = Path("artifacts/v08-property-campaign.jsonl")

RECORD_FIELDS = (
    "seed", "generator_version", "campaign_seed", "input_program",
    "expected_result", "actual_result", "vm_output", "reference_output",
    "status", "canonical_semantic_digest", "canonical_bytes_sha256",
    "canonical_bytes_length", "provenance_digest", "mxbc_sha256",
    "determinism", "minimized_counterexample", "failure_evidence",
)


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def build_case(rng):
    """Return (source, expected, value, delta) for one generated case."""
    value = rng.randint(-100000, 100000)
    delta = rng.randint(-1000, 1000)
    source = f"fn main() -> Int {{ return {value} + ({delta}) }}"
    return source, value + delta, value, delta


def _compile_and_run(source):
    build = compile_source_v08(source, "en")
    from .runtime_mxbc_v2 import run_mxbc_v2
    actual = run_mxbc_v2(build.core_build.mxbc)["value"]
    return build, actual


def _failure_signature(expected, actual):
    """Return a stable identity for a mismatch; return None for no failure."""
    if type(expected) is type(actual) and expected == actual:
        return None
    if type(expected) is int and type(actual) is int:
        return ("INT_RESULT_MISMATCH", actual - expected)
    return (
        "VALUE_MISMATCH", type(expected).__name__, type(actual).__name__,
        repr(expected), repr(actual),
    )


@dataclass(frozen=True)
class FailureEvidence:
    """Immutable snapshot of the exact original campaign failure."""
    input_program: str
    expected_result: object
    actual_result: object
    failure_signature: tuple
    seed: int
    generator_version: str


def make_failure_evidence(source, expected, actual, seed):
    signature = _failure_signature(expected, actual)
    if signature is None:
        raise ValueError("cannot minimize a case without an original failure")
    return FailureEvidence(source, expected, actual, signature, seed, GENERATOR_VERSION)


def _evaluate_candidate(source):
    """Evaluate a candidate through the production V0.8 compiler and VM."""
    _build, actual = _compile_and_run(source)
    return actual


def _failure_record(source, expected, actual, signature):
    return {
        "input_program": source,
        "expected_result": expected,
        "actual_result": actual,
        "failure_signature": list(signature),
    }


def minimize_counterexample(original_failure, candidates, evaluator=_evaluate_candidate):
    """Accept only smaller candidates that reproduce the original failure.

    candidates is an iterable of (source, oracle_expected_result) pairs.
    The original evidence is frozen and copied unchanged to the result.
    """
    from .semantic_identity_v08 import SemanticIdentityError

    if not isinstance(original_failure, FailureEvidence):
        raise TypeError("original_failure must be FailureEvidence")
    if not callable(evaluator):
        raise TypeError("evaluator must be callable")
    if type(original_failure.input_program) is not str or not original_failure.input_program.strip():
        raise ValueError("original failing input must not be empty")
    if not original_failure.failure_signature:
        raise ValueError("original failure signature must not be empty")

    original_record = _failure_record(
        original_failure.input_program, original_failure.expected_result,
        original_failure.actual_result, original_failure.failure_signature,
    )
    original_record["seed"] = original_failure.seed
    original_record["generator_version"] = original_failure.generator_version

    reproducing = []
    for candidate in candidates:
        if not isinstance(candidate, (tuple, list)) or len(candidate) != 2:
            continue
        source, expected = candidate
        if type(source) is not str or not source.strip():
            continue
        if len(source) >= len(original_failure.input_program):
            continue
        try:
            actual = evaluator(source)
        except SemanticIdentityError:
            continue
        signature = _failure_signature(expected, actual)
        if signature == original_failure.failure_signature:
            reproducing.append((len(source), source, expected, signature))

    if not reproducing:
        return {
            "status": "NO_REDUCTION", "original_failure": original_record,
            "minimized_failure": None, "reproducible": False,
        }

    _size, source, expected, _signature = min(
        reproducing, key=lambda item: (item[0], item[1])
    )
    # Replay the selected final candidate; the first evaluation is not enough.
    final_actual = evaluator(source)
    final_signature = _failure_signature(expected, final_actual)
    if final_signature != original_failure.failure_signature:
        return {
            "status": "NO_REDUCTION", "original_failure": original_record,
            "minimized_failure": None, "reproducible": False,
        }
    return {
        "status": "REDUCED", "original_failure": original_record,
        "minimized_failure": _failure_record(
            source, expected, final_actual, final_signature,
        ),
        "reproducible": True,
    }

@dataclass(frozen=True)
class CampaignResult:
    records: tuple
    failures: tuple


def run_campaign(count=DEFAULT_COUNT, seed=CAMPAIGN_SEED, write_artifact=True,
                 artifact_path=DEFAULT_ARTIFACT):
    """Run the campaign and return the per-case records."""
    rng = random.Random(seed)
    records = []
    failures = []
    for case_seed in range(count):
        source, expected, value, delta = build_case(rng)
        build, actual = _compile_and_run(source)
        second, second_actual = _compile_and_run(source)
        digest_stable = build.identity.semantic_digest == second.identity.semantic_digest
        canonical_stable = build.identity.canonical == second.identity.canonical
        bytecode_stable = build.core_build.mxbc == second.core_build.mxbc
        status = "PASS" if actual == expected else "FAIL"
        counterexample = None
        failure_evidence = None
        if status == "FAIL":
            original_failure = make_failure_evidence(source, expected, actual, case_seed)
            candidate_sources = (
                (f"fn main() -> Int {{ return {value} }}", value),
                (f"fn main() -> Int {{ return {delta} }}", delta),
                (f"fn main() -> Int {{ return 0 + ({delta}) }}", delta),
            )
            counterexample = minimize_counterexample(
                original_failure, candidate_sources, evaluator=_evaluate_candidate,
            )
            failure_evidence = {
                "original": counterexample["original_failure"],
                "minimized": counterexample["minimized_failure"],
                "minimization_status": counterexample["status"],
            }
            failures.append(case_seed)
        records.append({
            "seed": case_seed,
            "generator_version": GENERATOR_VERSION,
            "campaign_seed": seed,
            "input_program": source,
            "expected_result": expected,
            "actual_result": actual,
            "vm_output": actual,
            "reference_output": expected,
            "status": status,
            "canonical_semantic_digest": build.identity.semantic_digest,
            "canonical_bytes_sha256": _sha256(build.identity.canonical),
            "canonical_bytes_length": len(build.identity.canonical),
            "provenance_digest": build.identity.provenance_digest,
            "mxbc_sha256": _sha256(build.core_build.mxbc),
            "determinism": {
                "semantic_digest_stable": digest_stable,
                "canonical_bytes_stable": canonical_stable,
                "bytecode_stable": bytecode_stable,
                "vm_output_stable": actual == second_actual,
            },
            "minimized_counterexample": counterexample,\n            "failure_evidence": failure_evidence,
        })
    if write_artifact:
        write_artifact_file(records, artifact_path)
    return CampaignResult(tuple(records), tuple(failures))


def write_artifact_file(records, artifact_path=DEFAULT_ARTIFACT):
    """Write the campaign records as JSON Lines to the CI artifact path."""
    target = Path(artifact_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "".join(json.dumps(item, sort_keys=True) + "\n" for item in records),
        encoding="utf-8",
    )
    return target
