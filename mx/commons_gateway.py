"""Public-input gate for ATOM Commons (stdlib-only, no remote execution).

Intended for a *separate public repo*. The core private repo imports only
human-approved, pinned, audited contributions. No PR auto-merge.
"""
from __future__ import annotations
import hashlib
import json
import re
from dataclasses import dataclass

MAX_BYTES=16384
HEX64=re.compile(r"[0-9a-f]{64}\Z")
HEX40=re.compile(r"[0-9a-f]{40}\Z")
COMMAND=re.compile(r"[A-Z][A-Z0-9_]{2,60}\Z")
ORIGINS={"human", "model_api", "local_model", "tool"}
CATEGORIES={"grammar","unicode","type","semantics","security","logic","runtime","arabic_abstraction","interop","evidence"}
REQUIRED={"schema_version","command_id","base_sha","origin","model_id","operator","claim","test_vector","response_sha256","category"}

class IntakeError(ValueError): pass

@dataclass(frozen=True)
class Evidence:
    command_id: str
    base_sha: str
    origin: str
    model_id: str
    operator: str
    claim: str
    test_vector: str
    response_sha256: str
    category: str
    canonical_sha256: str

def parse_submission(raw: bytes) -> Evidence:
    if type(raw) is not bytes or not 0<len(raw)<=MAX_BYTES:
        raise IntakeError("invalid size")
    try:
        data=json.loads(raw.decode("utf-8"))
    except (UnicodeError,ValueError) as exc:
        raise IntakeError("invalid json") from exc
    if type(data) is not dict or set(data)!=REQUIRED or data.get("schema_version")!="ATOM-COMMONS-1":
        raise IntakeError("schema mismatch or unexpected fields")
    for key in REQUIRED-{"schema_version"}:
        if type(data[key]) is not str:
            raise IntakeError("non-string field: "+key)
    if not COMMAND.fullmatch(data["command_id"]):
        raise IntakeError("command")
    if not HEX40.fullmatch(data["base_sha"]):
        raise IntakeError("base_sha")
    if data["origin"] not in ORIGINS or data["category"] not in CATEGORIES:
        raise IntakeError("unknown category/origin")
    if not 10<=len(data["claim"])<=2000 or not 5<=len(data["test_vector"])<=2000:
        raise IntakeError("claim and test required")
    if not 1<=len(data["operator"])<=120 or len(data["model_id"])>180:
        raise IntakeError("operator/model_id")
    if data["origin"] in ("model_api","local_model"):
        if not data["model_id"] or not HEX64.fullmatch(data["response_sha256"]):
            raise IntakeError("model inference receipt required")
    elif data["response_sha256"] and not HEX64.fullmatch(data["response_sha256"]):
        raise IntakeError("bad receipt")
    canonical=json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode("utf-8")
    return Evidence(**{k:data[k] for k in REQUIRED-{"schema_version"}},
                    canonical_sha256=hashlib.sha256(canonical).hexdigest())

def admission(item: Evidence, *, external_test_passed: bool, independent_review: bool,
              verified_owner_approval: bool) -> str:
    """Fail closed: never claim model self-certification or owner approval."""
    if type(item) is not Evidence or any(type(x) is not bool for x in
         (external_test_passed,independent_review,verified_owner_approval)):
        raise IntakeError("invalid evidence state")
    if not external_test_passed: return "QUARANTINED"
    if not independent_review: return "REVIEW_REQUIRED"
    if not verified_owner_approval: return "OWNER_APPROVAL_REQUIRED"
    # Even after all gates, this module NEVER writes to private repo itself.
    return "ELIGIBLE_FOR_MANUAL_IMPORT"
