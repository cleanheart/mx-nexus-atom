"""MX ATOM sacred-source integrity and source-bound mathematical patterns.

This module is an *integrity checker*, not a spiritual-defense engine or a
scholarly authenticity classifier. Original Quranic text must come from an
independently verified, licensed textual edition before it is trusted.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
import re
import unicodedata

BISMILLAH = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
INVOCATION = BISMILLAH + "\n"
# Compute an independent immutable expected digest in published manifest/release
# rather than modifying this string to accept a changed basmala.
BISMILLAH_SHA256 = "a83ca7b2c2b3d1ef0c5dd0a0d10ae2704707602ed48cfca8268df5453a69cb34"
if sha256(BISMILLAH.encode("utf-8")).hexdigest() != BISMILLAH_SHA256:
    raise RuntimeError("Canonical basmala integrity check failed")
MAX_TEXT_CHARS=200_000

# Reference identifiers, NOT purported Quran quotations or universal ayat lists.
REFERENCE_IDS = frozenset({
    "BASMALA", "ISTIADHA", "AYAT_AL_KURSI_2_255",
    "FOUR_QUL_109", "FOUR_QUL_112", "FOUR_QUL_113", "FOUR_QUL_114",
    "MANZIL_COLLECTION",
})
FOUR_QUL_SURAHS=(109,112,113,114)
AYAT_AL_KURSI=(2,255)

class SacredProtocolError(ValueError):
    pass

def require_basmala(source: str) -> str:
    """Exact canonical prefix required; no auto-correction or silent substitution."""
    if not isinstance(source,str) or len(source)>MAX_TEXT_CHARS:
        raise SacredProtocolError("Invalid source size/type")
    if not source.startswith(INVOCATION):
        raise SacredProtocolError("ATOM document must begin with exact approved basmala and newline")
    return source[len(INVOCATION):]

def text_fingerprint(text: str) -> dict:
    """Fingerprint text without normalizing away differences in sacred wording."""
    if not isinstance(text,str) or not 1<=len(text)<=MAX_TEXT_CHARS:
        raise SacredProtocolError("Empty or oversized source")
    if unicodedata.normalize("NFC",text)!=text:
        raise SacredProtocolError("Text is not NFC; cannot silently normalize source")
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise SacredProtocolError("Text is not valid UTF-8") from exc
    return {"utf8_sha256":sha256(encoded).hexdigest(),
            "codepoints":len(text),
            "utf8_bytes":len(encoded),
            "arabic_script_codepoints":sum(0x600<=ord(ch)<=0x6ff for ch in text)}

@dataclass(frozen=True)
class TextReference:
    ref_id: str
    edition: str
    source_location: str
    expected_sha256: str
    reviewed_by: str

    def verify(self,text: str) -> bool:
        if not isinstance(self.ref_id, str) or self.ref_id not in REFERENCE_IDS:
            raise SacredProtocolError("Unknown reference identifier")
        if any(not isinstance(value, str) or not value.strip()
               for value in (self.edition, self.source_location, self.reviewed_by)):
            raise SacredProtocolError("Text lacks provenance and reviewer")
        if not isinstance(self.expected_sha256, str) or not re.fullmatch("[0-9a-f]{64}",self.expected_sha256):
            raise SacredProtocolError("Invalid pinned digest")
        return text_fingerprint(text)["utf8_sha256"]==self.expected_sha256

def mathematical_pattern(text: str, *, unit: str = "unicode_codepoint") -> dict:
    """Reproducible metrics only; not a claim of divine numerical miracles."""
    if unit!="unicode_codepoint":
        raise SacredProtocolError("Unknown metric")
    stats=text_fingerprint(text)
    return {"unit":unit,"total":stats["codepoints"],
            "arabic_script_codepoints":stats["arabic_script_codepoints"],
            "source_sha256":stats["utf8_sha256"],
            "claim_status":"measured_only_not_theological_proof"}

def defend_statement(*, trusted_reference: TextReference, claimed_text: str) -> dict:
    """A defense-in-depth *data integrity* gate, not supernatural protection."""
    matched=trusted_reference.verify(claimed_text)
    return {"ref_id":trusted_reference.ref_id,
            "integrity": "MATCH" if matched else "MISMATCH",
            "decision":"eligible_for_scholarly_review" if matched else "quarantine",
            "religious_authenticity_automatically_established":False}
