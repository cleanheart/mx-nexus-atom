"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ
MX ATOM Arabic-first inspectable language pattern laboratory.

Computes repeatable *surface text* features and review-state transitions.
Neither statistical relation nor graph shape establishes a Quranic miracle,
Arabic grammatical correctness, hadith grading, or hacker resistance.
"""
from __future__ import annotations
from dataclasses import dataclass,asdict
from hashlib import sha256
import json,re,unicodedata

AR_TOKEN=re.compile(r"[\u0621-\u064A\u0671-\u06D3]+",re.UNICODE)
MAX_INPUT=12000
MAX_AGENTS=10
RESEARCH_ROLES=("primary","peer_review","reconciliation")

class LabError(ValueError): pass

def analyze_arabic(source: str) -> dict:
    if not isinstance(source,str) or not 0<len(source)<=MAX_INPUT:
        raise LabError("Arabic source required; max 12000 characters")
    if unicodedata.normalize("NFC",source)!=source:
        raise LabError("Source must be NFC; no silent rewriting of Quranic text")
    tokens=AR_TOKEN.findall(source)
    if not tokens:
        raise LabError("No Arabic tokens")
    # Analyze copy without changing the original Quranic/Arabic source bytes.
    counts={}
    positions={}
    for i,word in enumerate(tokens):
        counts[word]=counts.get(word,0)+1
        positions.setdefault(word,[]).append(i)
    return {
        "source_sha256":sha256(source.encode("utf-8")).hexdigest(),
        "source_characters":len(source),
        "arabic_token_count":len(tokens),
        "distinct_surface_forms":len(counts),
        "adjacent_edges":[{"source_position":i,"target_position":i+1,
                           "from":tokens[i],"to":tokens[i+1],"kind":"linear_adjacency"}
                          for i in range(len(tokens)-1)],
        "repeated_surface_forms":[{"form":k,"positions":v,"count":len(v)}
                                   for k,v in sorted(positions.items()) if len(v)>1],
        "token_sequence":tokens,
        "derived_grammar_claims":[],
        "meaning_or_qarinah_validated":False,
        "pattern_status":"SURFACE_STATISTICS_ONLY_REQUIRES_LINGUISTIC_REVIEW",
    }

@dataclass(frozen=True)
class LabContribution:
    provider_label: str
    provider_authenticated: bool
    role: str
    response_ar: str
    evidence_refs: tuple[str,...]
    independently_reviewed: bool=False

def validate_contributions(contributions: tuple[LabContribution,...]) -> dict:
    if type(contributions) is not tuple or len(contributions)>MAX_AGENTS:
        raise LabError("At most ten independent seat entries per round")
    chairs=set()
    received=0
    complete_reviews=0
    for c in contributions:
        if type(c) is not LabContribution or not c.provider_label.strip() or c.provider_label in chairs:
            raise LabError("Duplicate or invalid chamber identity")
        if c.role not in RESEARCH_ROLES:
            raise LabError("Unknown research role")
        if type(c.evidence_refs) is not tuple or any(type(e) is not str for e in c.evidence_refs):
            raise LabError("Invalid sources")
        chairs.add(c.provider_label)
        if c.response_ar.strip():
            received+=1
        if c.independently_reviewed and c.response_ar.strip() and c.evidence_refs:
            complete_reviews+=1
    return {
        "chairs":len(contributions),
        "responses_received":received,
        "independently_reviewed_with_sources":complete_reviews,
        "externally_authenticated_providers":sum(1 for x in contributions if x.provider_authenticated),
        "truth_approved_by_code":False,
    }

def generate_research_round(source: str, contributions: tuple[LabContribution,...]) -> dict:
    pattern=analyze_arabic(source)
    reviews=validate_contributions(contributions)
    return {
      "input":pattern,
      "participation":reviews,
      "research_questions_ar":[
        "ما المعاني المحتملة لكل لفظ، وما القرينة الموثقة لكل معنى؟",
        "ما الإعراب والصرف والأوجه البلاغية، مع ذكر المصدر والطبعة؟",
        "هل العلاقة بين التكرار أو ترتيب الكلمات وصفية فقط، أم لها برهان مستقل؟",
        "ما الاعتراض الأقوى وما نتيجة الاختبار المعاكس؟",
      ],
      "required_review_stages":["four_source_independent_research",
        "three_independent_peer_reviews","owner_scholarly_approval",
        "approved_export_not_automatic_deploy"],
      "status":"AWAITING_REAL_RESPONSES_AND_AUTHORIZED_REVIEW",
    }
