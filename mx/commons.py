"""ATOM Research Commons: verifiable submission and narrow deterministic gates.

This is not a model discovery, a remote AI enrollment service, or a scholarly authority.
It is the internal evidence contract for authorized contribution review.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import re

SHA = re.compile(r"[0-9a-f]{64}\Z")
GIT_SHA = re.compile(r"[0-9a-f]{40}\Z")
COMMAND = re.compile(r"[A-Z][A-Z0-9_]{2,60}\Z")

class CommonsError(ValueError):
    pass

class Origin(Enum):
    HUMAN = "human"
    PROVIDER_API = "provider_api"
    LOCAL_MODEL = "local_model"
    DETERMINISTIC_TOOL = "deterministic_tool"
    MOCK = "mock"

class Decision(Enum):
    PENDING = "pending"
    REJECTED = "rejected"
    MECHANICAL_VALIDATED = "mechanical_validated"
    APPROVED_BY_OWNER = "approved_by_owner"

@dataclass(frozen=True)
class Submission:
    command_id: str
    base_commit: str
    claim: str
    origin: Origin
    model_id: str
    receipt_digest: str
    expected_test: str

def validate_submission(item: Submission) -> None:
    if type(item) is not Submission or type(item.origin) is not Origin:
        raise CommonsError("Invalid submission type")
    if not COMMAND.fullmatch(item.command_id):
        raise CommonsError("Invalid command identifier")
    if not GIT_SHA.fullmatch(item.base_commit):
        raise CommonsError("Missing pinned git source")
    if not isinstance(item.claim,str) or not (10 <= len(item.claim) <= 2000):
        raise CommonsError("Claim missing or too large")
    if not isinstance(item.expected_test,str) or not (5 <= len(item.expected_test) <= 2000):
        raise CommonsError("Reproducible test required")
    if not isinstance(item.model_id,str) or len(item.model_id)>200:
        raise CommonsError("Invalid model identifier")
    if item.origin in (Origin.PROVIDER_API,Origin.LOCAL_MODEL):
        if not item.model_id or not SHA.fullmatch(item.receipt_digest):
            raise CommonsError("AI participation requires model ID and response digest")
    elif item.origin is Origin.MOCK:
        if item.receipt_digest and not SHA.fullmatch(item.receipt_digest):
            raise CommonsError("Invalid mock digest")
    elif item.receipt_digest and not SHA.fullmatch(item.receipt_digest):
        raise CommonsError("Invalid digest")
    # A digest of a string does not itself prove a remote API sent it;
    # the operator must provide an independently verifiable run artifact.

def classify_mechanical(item: Submission, *, previously_approved_rule: bool,
                        reproducible_tests_passed: bool, external_effect: bool,
                        interpretive_claim: bool) -> Decision:
    validate_submission(item)
    if any(type(x) is not bool for x in
        (previously_approved_rule,reproducible_tests_passed,external_effect,interpretive_claim)):
        raise CommonsError("Gate flags must be boolean")
    if item.origin is Origin.MOCK:
        return Decision.PENDING
    if external_effect or interpretive_claim:
        return Decision.PENDING
    if previously_approved_rule and reproducible_tests_passed:
        return Decision.MECHANICAL_VALIDATED
    return Decision.PENDING

def owner_approval(decision: Decision, *, documented_owner_authorization: bool,
                   reviewed_scope: str) -> Decision:
    if type(decision) is not Decision or type(documented_owner_authorization) is not bool:
        raise CommonsError("Invalid owner approval evidence")
    if not isinstance(reviewed_scope,str):
        raise CommonsError("Invalid scope")
    # A caller-supplied boolean and free-text scope are NOT proof of identity.\n    # Actual owner approval must be issued via an authenticated, audited\n    # external review process (e.g. signed, verified GitHub review).\n    # Until such an integration exists, never auto-issue owner approval.\n    return decision

def digest_response(response: str) -> str:
    if not isinstance(response,str) or not response.strip():
        raise CommonsError("Cannot attest to empty response")
    return sha256(response.encode("utf-8")).hexdigest()
