"""Offline-safe ATOM Majlis journal and research review records.

Production identity verification and real hosted storage are not implemented.
Do not use user-provided text as executable code or as authoritative fact.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256

BUSINESS_CATEGORIES=(
    "educational_courses","books_and_manuscripts","research_services",
    "developer_tools","language_translation","ethical_marketplace",
    "training_and_certification","publishing_and_media",
    "events_and_conferences","business_collaboration",
)

class ClaimState(Enum):
    UNVERIFIED="unverified"
    DISPUTED="disputed"
    CORROBORATED="corroborated"
    REFUTED_BY_TEST="refuted_by_test"
    SCHOLAR_REVIEW_REQUIRED="scholar_review_required"

@dataclass(frozen=True)
class JournalEntry:
    author_handle: str
    author_verified: bool
    model_id: str
    question: str
    response: str
    sources: tuple[str,...]
    status: ClaimState
    business_category: str | None=None

class JournalError(ValueError): pass

def validate_entry(entry: JournalEntry) -> dict:
    if type(entry) is not JournalEntry:
        raise JournalError("Invalid entry type")
    if not entry.author_verified or not isinstance(entry.author_handle,str) or not entry.author_handle.strip():
        raise JournalError("Public posting needs verified account and visible handle")
    if any(not isinstance(x,str) for x in (entry.model_id,entry.question,entry.response)):
        raise JournalError("Wrong text type")
    if not (5<=len(entry.question)<=4000 and 5<=len(entry.response)<=8000):
        raise JournalError("Invalid question or response")
    if type(entry.sources) is not tuple or any(type(x) is not str for x in entry.sources):
        raise JournalError("Bad citations")
    if type(entry.status) is not ClaimState:
        raise JournalError("Unsupported review status")
    if entry.business_category is not None and entry.business_category not in BUSINESS_CATEGORIES:
        raise JournalError("Unsupported business category")
    payload="\n".join([entry.author_handle,entry.model_id,entry.question,entry.response,
                      *entry.sources,entry.status.value,entry.business_category or ""])
    return {"author":entry.author_handle,"status":entry.status.value,
            "sha256":sha256(payload.encode("utf-8")).hexdigest(),
            "source_count":len(entry.sources),
            "business_category":entry.business_category,
            "moderation":"requires_source_and_content_review"}
