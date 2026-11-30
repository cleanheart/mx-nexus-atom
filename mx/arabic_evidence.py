"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

Arabic-first evidence records: lexeme -> 0..32 sourced senses, with qarina.
Thirty-two is a research budget, NOT a universal count of Arabic meanings.
No model confidence, popularity, or numeric vote alone establishes truth.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json

MAX_SENSES = 32

class EvidenceError(ValueError):
    pass

class Hukm(Enum):
    SAHIH_EVIDENCE = "صحيح_الدليل"  # supported claim, NOT authentic hadith
    DAIF_EVIDENCE = "ضعيف_الدليل"
    MUKHTALAF_FIH = "مختلف_فيه"
    NEEDS_TAHQIQ = "يحتاج_إلى_تحقيق"
    REFUTED = "مردود_بالدليل"

class ReviewerState(Enum):
    UNASSESSED = "غير_مقيّم"
    RELIABLE_IN_TASK = "موثوق_في_هذه_المهمة"
    ERROR_CONFIRMED = "ثبت_الخطأ"
    DISPUTED = "مختلف_فيه"
    REMEDIATED = "صُحِّح"

@dataclass(frozen=True)
class Dalil:
    source_id: str
    edition_or_url: str
    locator: str
    quote_sha256: str

@dataclass(frozen=True)
class Maani:
    sense_id: str
    sharh_ar: str
    language: str
    translation: str
    qarinah: tuple[str, ...]
    dalil: tuple[Dalil, ...]
    hukm: Hukm = Hukm.NEEDS_TAHQIQ

@dataclass(frozen=True)
class Lafz:
    arabic: str
    meanings: tuple[Maani, ...]

@dataclass(frozen=True)
class Qarara:
    lafz: str
    selected_sense_id: str | None
    state: str
    candidates: tuple[str,...]

def validate_lafz(item: Lafz) -> None:
    if type(item) is not Lafz or not isinstance(item.arabic,str) or not item.arabic.strip():
        raise EvidenceError("اللفظ العربي مطلوب")
    if type(item.meanings) is not tuple or len(item.meanings)>MAX_SENSES:
        raise EvidenceError("خطة الفحص تقبل إلى ٣٢ معنى فقط")
    ids=set()
    for m in item.meanings:
        if type(m) is not Maani or type(m.sense_id) is not str or not m.sense_id.strip() or m.sense_id in ids:
            raise EvidenceError("رقم معنى مكرر أو غير صحيح")
        if not all(type(x) is str and x.strip() for x in (m.sharh_ar, m.translation, m.language)):
            raise EvidenceError("التفسير العربي والترجمة مطلوبان")
        if type(m.qarinah) is not tuple or not m.qarinah or any(not isinstance(x,str) or not x.strip() for x in m.qarinah):
            raise EvidenceError("القرينة الموثقة مطلوبة")
        if type(m.dalil) is not tuple or not m.dalil:
            raise EvidenceError("الإسناد إلى مصدر مطلوب")
        if type(m.hukm) is not Hukm:
            raise EvidenceError("حكم غير معروف")
        for d in m.dalil:
            if type(d) is not Dalil or not all(isinstance(x,str) and x.strip() for x in (d.source_id,d.edition_or_url,d.locator)):
                raise EvidenceError("بيانات المصدر ناقصة")
            if type(d.quote_sha256) is not str or len(d.quote_sha256)!=64 or any(c not in "0123456789abcdef" for c in d.quote_sha256):
                raise EvidenceError("بصمة النص غير صحيحة")
        ids.add(m.sense_id)

def choose_by_qarinah(item: Lafz, observed: frozenset[str]) -> Qarara:
    """Return unresolved for zero or multiple matches; never guess a missing sense."""
    validate_lafz(item)
    if type(observed) is not frozenset or any(type(x) is not str for x in observed):
        raise EvidenceError("قرائن غير صحيحة")
    matches=tuple(sorted(m.sense_id for m in item.meanings
        if set(m.qarinah).issubset(observed) and m.hukm is not Hukm.REFUTED))
    if len(matches)==1:
        return Qarara(item.arabic,matches[0],"مرشح_للمراجعة",matches)
    return Qarara(item.arabic,None,"يحتاج_إلى_تحقيق",matches)

@dataclass(frozen=True)
class RawiLikeAudit:
    """Metaphorical AI audit: not an actual hadith narrator's jarh/ta'dil rank."""
    model_id: str
    question_id: str
    claimed_sense_id: str
    evidence_digest: str
    state: ReviewerState
    correction: str
    independent_review_ref: str

def register_qarinah_error(model_id: str, question_id: str, claimed_sense_id: str,
                          evidence_text: str, correction: str,
                          independent_review_ref: str, *, verified: bool) -> RawiLikeAudit:
    if not all(isinstance(s,str) and s.strip() for s in
               (model_id,question_id,claimed_sense_id,evidence_text,correction)):
        raise EvidenceError("سجل الخطأ ناقص")
    if type(verified) is not bool or type(independent_review_ref) is not str:
        raise EvidenceError("Expected boolean verification and string review reference")
    if verified and not independent_review_ref.strip():
        raise EvidenceError("لا يصح الجرح دون توثيق مستقل")
    return RawiLikeAudit(model_id,question_id,claimed_sense_id,
         sha256(evidence_text.encode("utf-8")).hexdigest(),
         ReviewerState.ERROR_CONFIRMED if verified else ReviewerState.DISPUTED,
         correction,independent_review_ref)

@dataclass(frozen=True)
class WebClaim:
    """A public claim collected from an authorized external source."""
    url: str
    fetched_at_utc: str
    statement_ar: str
    other_language: str
    source_excerpt_sha256: str
    hukm: Hukm
    independent_evidence: tuple[str,...]

def index_claim(claim: WebClaim) -> dict:
    if type(claim) is not WebClaim or type(claim.hukm) is not Hukm:
        raise EvidenceError("سجل الدعوى غير صحيح")
    if not claim.url.startswith(("https://","http://")) or not claim.fetched_at_utc or not claim.statement_ar.strip():
        raise EvidenceError("المصدر والتاريخ والبيان العربي مطلوبة")
    if len(claim.source_excerpt_sha256)!=64 or any(ch not in "0123456789abcdef" for ch in claim.source_excerpt_sha256):
        raise EvidenceError("بصمة المصدر غير صالحة")
    if claim.hukm in (Hukm.SAHIH_EVIDENCE,Hukm.REFUTED) and not claim.independent_evidence:
        raise EvidenceError("الحكم القطعي النسبي يتطلب دليلاً مستقلاً")
    canonical=json.dumps({"url":claim.url,"statement_ar":claim.statement_ar,
                          "source_excerpt_sha256":claim.source_excerpt_sha256},sort_keys=True,ensure_ascii=False)
    return {"claim_sha256":sha256(canonical.encode("utf-8")).hexdigest(),
            "status_ar":claim.hukm.value,"original_url":claim.url,
            "review_required":True}

def verify_quote_bytes(evidence: Dalil, quote: bytes) -> None:
    """Check exact excerpt bytes against a declared digest, not scholarly truth."""
    if type(evidence) is not Dalil or type(quote) is not bytes:
        raise EvidenceError("Expected evidence and exact bytes")
    if type(evidence.quote_sha256) is not str or sha256(quote).hexdigest() != evidence.quote_sha256:
        raise EvidenceError("Quote digest mismatch")
