"""Versioned, non-reserved sacred vocabulary lookup for ATOM v0.4.

This registry is metadata, not a set of executable opcodes. Names resolve only
through this explicit API and are never injected into legacy parser keywords.
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path

REGISTRY_PATH = Path(__file__).resolve().parents[1] / "language" / "keywords" / "ATOM_SACRED_VOCABULARY_V1.json"
SUPPORTED_LANGUAGES = ("ar", "bn", "en")


class SacredVocabularyError(ValueError):
    pass


def load_registry():
    with REGISTRY_PATH.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def normalize_alias(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise SacredVocabularyError("alias must be a non-empty string")
    # NFC composes canonically equivalent sequences; it deliberately does not
    # remove Arabic harakat or Bengali combining marks.
    return unicodedata.normalize("NFC", value)


def validate_registry(registry=None):
    registry = registry or load_registry()
    errors = []
    entries = registry.get("entries", [])
    if len(entries) != 100:
        errors.append(f"expected 100 entries, got {len(entries)}")
    asma = [e for e in entries if e.get("category") == "ASMA_UL_HUSNA"]
    prophet = [e for e in entries if e.get("category") == "PROPHET_NAME_NOT_ASMA_UL_HUSNA"]
    if len(asma) != 99:
        errors.append(f"expected 99 Asma ul Husna entries, got {len(asma)}")
    if len(prophet) != 1 or prophet[0].get("arabic_name") != "مُحَمَّد":
        errors.append("Muhammad must be one separate prophet-name entry")
    for field in ("stable_id", "atom_keyword_identifier"):
        values = [e.get(field) for e in entries]
        if None in values or len(values) != len(set(values)):
            errors.append(f"{field} values must be present and unique")
    for language in SUPPORTED_LANGUAGES:
        aliases = []
        for entry in entries:
            aliases.extend(normalize_alias(a) for a in entry.get("aliases", {}).get(language, []))
        if len(aliases) != len(set(aliases)):
            errors.append(f"{language} aliases collide after NFC normalization")
    for entry in entries:
        name = entry.get("arabic_name", "")
        expected = ["U+" + f"{ord(ch):04X}" for ch in name]
        if entry.get("arabic_unicode_codepoints") != expected:
            errors.append(f"Arabic codepoint record mismatch: {entry.get('stable_id')}")
        if any(unicodedata.bidirectional(ch) in ("RLO", "LRO", "RLE", "LRE", "PDF", "RLI", "LRI", "FSI", "PDI") for ch in name):
            errors.append(f"bidi control forbidden in stored name: {entry.get('stable_id')}")
        if entry.get("proposed_programming_semantics", {}).get("status") != "OWNER_REVIEW_REQUIRED_NOT_EXECUTABLE":
            errors.append(f"unapproved runtime semantics: {entry.get('stable_id')}")
    return errors


def resolve_keyword(language: str, spelling: str):
    if language not in SUPPORTED_LANGUAGES:
        raise SacredVocabularyError(f"unsupported language: {language}")
    needle = normalize_alias(spelling)
    matches = [
        entry for entry in load_registry()["entries"]
        if needle in [normalize_alias(alias) for alias in entry["aliases"].get(language, [])]
    ]
    if len(matches) > 1:
        raise SacredVocabularyError(f"ambiguous sacred vocabulary alias: {spelling!r}")
    return matches[0] if matches else None


def get_by_stable_id(stable_id: str):
    return next((e for e in load_registry()["entries"] if e["stable_id"] == stable_id), None)


def is_globally_reserved(spelling: str) -> bool:
    """Sacred names are opt-in metadata aliases, never global language keywords."""
    return False
