"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

MX-QMC-BASMALA-001: exact-text mathematical measurements and *cited*
linguistic hypotheses. No claim of a universal Quranic mathematical theorem.

The basis is the pinned MX ATOM source sample, not an independently downloaded
Tanzil Uthmani release. External canonical edition verification remains open.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import unicodedata

from mx.sacred_protocol import BISMILLAH, BISMILLAH_SHA256

# Preserve exactly the text the user entered; final kasra is omitted.
USER_VARIANT = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيم"
MORPHOLOGICAL_SEGMENTS = (
    ("بِ", "اسْمِ"),
    ("اللَّهِ",),
    ("ال", "رَّحْمَٰنِ"),
    ("ال", "رَّحِيمِ"),
)

# Linguistic relations are sourced, independently reviewable annotations.
# Their presence is *not* automatic verification of the interpretation.
RELATION_HYPOTHESES = (
    {"governor": "بِ", "dependent": "اسْمِ", "relation": "حرف_جر_واسم_مجرور",
     "status": "source_supported_requires_scholarly_review"},
    {"governor": "اسْمِ", "dependent": "اللَّهِ", "relation": "إضافة_مضاف_إليه",
     "status": "source_supported_requires_scholarly_review"},
    {"governor": "اللَّهِ", "dependent": "الرَّحْمَٰنِ", "relation": "نعت_مجرور_وجه_مشهور",
     "status": "source_supported_alternative_analyses_exist"},
    {"governor": "اللَّهِ", "dependent": "الرَّحِيمِ", "relation": "نعت_ثان_مجرور_وجه_مشهور",
     "status": "source_supported_alternative_analyses_exist"},
)

CORPUS_REFERENCES = (
    "https://corpus.quran.com/wordbyword.jsp?chapter=1&verse=1",
    "https://corpus.quran.com/treebank.jsp?chapter=1&verse=1",
    "https://www.islamweb.net/ar/library/content/232/2/",
)

class BasmalaResearchError(ValueError):
    pass

def text_vector(source: str) -> dict:
    """Defined conventions: whitespace words; Unicode Lo/Lm/Lt/Lu/Ll letters;
    Mn combining marks; raw codepoints; unmodified source digest. In particular,
    superscript alef U+0670 is a combining mark, not a counted base letter.
    """
    if not isinstance(source, str) or not 0 < len(source) <= 4096:
        raise BasmalaResearchError("Nonempty Arabic UTF-8 text required")
    if unicodedata.normalize("NFC", source) != source:
        raise BasmalaResearchError("Source not NFC; no implicit corrections")
    if any(ord(ch) < 32 and ch not in "\n\t" for ch in source):
        raise BasmalaResearchError("Control character in source")
    tokens=source.split()
    if not tokens or any(not any(unicodedata.category(c).startswith("L") for c in t) for t in tokens):
        raise BasmalaResearchError("Only nonempty Arabic word tokens accepted")
    letters=lambda t:sum(unicodedata.category(c).startswith("L") for c in t)
    marks=lambda t:sum(unicodedata.category(c)=="Mn" for c in t)
    if any(not (0x0600<=ord(c)<=0x06ff) for t in tokens for c in t if unicodedata.category(c).startswith("L")):
        raise BasmalaResearchError("Text contains non-Arabic letters")
    vector=[letters(t) for t in tokens]
    marks_vector=[marks(t) for t in tokens]
    return {
        "original_text":source, "source_sha256":sha256(source.encode("utf-8")).hexdigest(),
        "word_count":len(tokens), "tokens":tokens, "base_letter_vector":vector,
        "base_letters":sum(vector), "combining_mark_vector":marks_vector,
        "combining_marks":sum(marks_vector), "spaces":sum(c.isspace() for c in source),
        "unicode_codepoints":len(source), "utf8_bytes":len(source.encode("utf-8")),
        "convention":"NFC UTF-8; Python split for words; Unicode L* for base letters; Mn for marks",
        "status":"MEASURED_ONLY",
    }

def compare_variant(source: str,reference: str=BISMILLAH) -> dict:
    before=text_vector(reference);after=text_vector(source)
    return {
        "reference_sha256":before["source_sha256"],
        "candidate_sha256":after["source_sha256"],
        "integrity":"MATCH" if before["source_sha256"]==after["source_sha256"] else "DIFFERENT",
        "delta_codepoints":after["unicode_codepoints"]-before["unicode_codepoints"],
        "delta_base_letters":after["base_letters"]-before["base_letters"],
        "delta_marks":after["combining_marks"]-before["combining_marks"],
        "adjudication":"TEXT_DIFFERENCE_NOT_THEOLOGICAL_VERDICT",
    }

def study_basmala() -> dict:
    pin=text_vector(BISMILLAH)
    if pin["source_sha256"]!=BISMILLAH_SHA256:
        raise BasmalaResearchError("Pinned MX ATOM basmala digest mismatch")
    if pin["base_letter_vector"]!=[3,4,6,6]:
        raise BasmalaResearchError("Measured vector changed")
    return {
        "study_id":"MX-QMC-BASMALA-001",
        "reference_source_type":"previously_pinned_project_text_not_newly_verified_mushaf_edition",
        "reference":pin,
        "user_variant":text_vector(USER_VARIANT),
        "comparison":compare_variant(USER_VARIANT),
        "segmentation_hypotheses":MORPHOLOGICAL_SEGMENTS,
        "grammatical_relations":RELATION_HYPOTHESES,
        "references":CORPUS_REFERENCES,
        "mathematical_expression":"L = [3,4,6,6]; sum(L) = 19 (given the pinned Unicode conventions)",
        "next_stage":"human-reviewed morphology and semantic-graph annotations; falsifiable ATOM typing rule",
        "theorem_of_quranic_mathematical_necessity_proved":False,
        "external_models_called":0,
        "security_immunity_proved":False,
    }
