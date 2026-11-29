"""MX NEXUS ATOM: zero-cost, deterministic verification primitives.
This module does not call AI APIs or authenticate external scholarly sources.
"""
from dataclasses import dataclass
from hashlib import sha256
from typing import Any

def fingerprint(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()

def sum_even(values: list[int]) -> int:
    if not isinstance(values, list) or any(type(x) is not int for x in values):
        raise ValueError("Only a list of integers is accepted")
    return sum(x for x in values if x % 2 == 0)

@dataclass(frozen=True)
class Claim:
    source_id: str
    source_content: str
    answer: Any
    evidence_verified: bool = False

def verify_numeric(claims: list[Claim], values: list[int]) -> dict:
    expected = sum_even(values)
    seen = set()
    evaluations = []
    for item in claims:
        identity = (item.source_id, fingerprint(item.source_content))
        duplicate = identity in seen
        seen.add(identity)
        valid = item.answer == expected and type(item.answer) is int
        evaluations.append({
            "source": item.source_id, "answer": item.answer,
            "duplicate": duplicate, "matches_reference": valid,
            "accepted_as_independent": valid and not duplicate,
        })
    return {
        "expected": expected,
        "results": evaluations,
        "independent_matching_count": sum(x["accepted_as_independent"] for x in evaluations),
        "note": "Local reference agreement is not scholarly or external-source authentication",
    }

def interpret(literal_possible: bool, verified_context: bool, figurative_supported: bool) -> str:
    if any(type(x) is not bool for x in (literal_possible, verified_context, figurative_supported)):
        raise ValueError("All flags must be boolean")
    if literal_possible and not (verified_context and figurative_supported):
        return "حقيقة"
    if verified_context and figurative_supported:
        return "مجاز"
    return "موقوف"
