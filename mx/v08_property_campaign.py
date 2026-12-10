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
    "determinism", "minimized_counterexample",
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


def minimize_counterexample(value, delta, reference_offset=0):
    """Reduce a failing case to a smaller reproducible case.

    The reduction order is fixed and deterministic. The returned dictionary
    describes the smallest candidate that still reproduces the mismatch, so a
    failure can be replayed from the artifact alone. Returns None when no
    candidate reproduces the mismatch.
    """
    from .runtime_mxbc_v2 import run_mxbc_v2
    candidates = (
        (f"fn main() -> Int {{ return {value} }}", value),
        (f"fn main() -> Int {{ return {delta} }}", delta),
        (f"fn main() -> Int {{ return 0 + ({delta}) }}", delta),
    )
    for source, expected in candidates:
        try:
            build = compile_source_v08(source, "en")
        except Exception:
            continue
        actual = run_mxbc_v2(build.core_build.mxbc)["value"]
        if actual != expected + reference_offset:
            return {
                "source": source,
                "expected_result": expected,
                "actual_result": actual,
                "reference_offset": reference_offset,
                "reproducible": True,
            }
    return None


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
        if status == "FAIL":
            counterexample = minimize_counterexample(value, delta)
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
            "minimized_counterexample": counterexample,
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
