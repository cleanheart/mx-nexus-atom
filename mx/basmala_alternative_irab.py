"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

First source-bound alternative-i'rab register for the Basmala in MX ATOM.

This is a *literature claims registry*: attributed analyses are distinct from
authoritative Quranic exegesis. It does not generate fatwa, grade scholars,
automatically prefer a school, or overwrite the Quranic text.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import Literal

from mx.sacred_protocol import BISMILLAH

NAHHAS_SOURCE = "https://beta.tafsir.app/iraab-alnahas/1/1"
NAHHAS_MIRROR = "https://www.islamweb.net/ar/library/content/232/2/"

ClassicalView = Literal["الفراء", "البصريون", "الكسائي", "وجه_نحوي_مذكور"]
Topic = Literal["متعلق_الباء", "إعراب_الرحمن_الرحيم"]
Status = Literal["منقول_في_المصدر_بانتظار_مراجعة_المحقق", "مقبول_بعد_مراجعة_بشرية"]

class I3rabError(ValueError):
    pass

@dataclass(frozen=True)
class I3rabAlternative:
    key: str
    topic: Topic
    attributed_to: ClassicalView
    analysis_ar: str
    implicit_phrase: str | None
    case_pattern: tuple[str, ...]
    source_url: str
    source_locator: str
    source_quote_ar: str
    status: Status = "منقول_في_المصدر_بانتظار_مراجعة_المحقق"
    notes_ar: str = ""

    def __post_init__(self) -> None:
        if not all((self.key, self.analysis_ar, self.source_url,
                    self.source_locator, self.source_quote_ar)):
            raise I3rabError("Source provenance and Arabic analysis are required")
        if not self.source_url.startswith("https://"):
            raise I3rabError("HTTPS reference required")
        if not self.case_pattern or any(x not in
            ("رفع", "نصب", "خفض", "لا_محل", "غير_محدد") for x in self.case_pattern):
            raise I3rabError("Explicit syntactic-case pattern required")
        # Do not silently mark historical views as scholar approved from data alone.
        if self.status != "منقول_في_المصدر_بانتظار_مراجعة_المحقق":
            raise I3rabError("Separate authenticated human approval required")

BASMALA_ALTERNATIVES: tuple[I3rabAlternative, ...] = (
    I3rabAlternative(
        key="ba-farra-verb",
        topic="متعلق_الباء",
        attributed_to="الفراء",
        analysis_ar="موضع الباء وما بعدها نصب، مع فعل مضمر بمعنى أبدأ أو ابتدأت.",
        implicit_phrase="أبدأ بسم الله",
        case_pattern=("نصب",),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ نقل الفراء",
        source_quote_ar="عند الفراء نصب بمعنى ابتدأت بسم الله",
    ),
    I3rabAlternative(
        key="ba-basri-masdar",
        topic="متعلق_الباء",
        attributed_to="البصريون",
        analysis_ar="موضع الجار والمجرور رفع، مع تقدير مصدر يدل على الابتداء.",
        implicit_phrase="ابتدائي بسم الله",
        case_pattern=("رفع",),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ نقل البصريين",
        source_quote_ar="عند البصريين رفع بمعنى ابتدائي بسم الله",
    ),
    I3rabAlternative(
        key="ba-kisai-no-slot",
        topic="متعلق_الباء",
        attributed_to="الكسائي",
        analysis_ar="الكسائي ينفي للباء موضعاً من الإعراب في توجيهه المذكور.",
        implicit_phrase=None,
        case_pattern=("لا_محل",),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ نقل الكسائي",
        source_quote_ar="الباء لا موضع لها من الإعراب",
    ),
    I3rabAlternative(
        key="adjectives-genitive",
        topic="إعراب_الرحمن_الرحيم",
        attributed_to="وجه_نحوي_مذكور",
        analysis_ar="الرحمن والرحيم في وجه الخفض، مع تبعية الاسم المجرور.",
        implicit_phrase=None,
        case_pattern=("خفض", "خفض"),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ وجوه الصفات",
        source_quote_ar="ويجوز خفض الأول ورفع الثاني",
        notes_ar="الخفض للفظين هو الوجه الموافق للنص المثبت؛ صيغ الرفع والنصب هنا وجه إعرابي لا تغيير للتلاوة.",
    ),
    I3rabAlternative(
        key="attributes-praise-accusative",
        topic="إعراب_الرحمن_الرحيم",
        attributed_to="وجه_نحوي_مذكور",
        analysis_ar="وجه النصب على المدح، وهو احتمال نحوي منقول.",
        implicit_phrase=None,
        case_pattern=("نصب", "نصب"),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ النصب على المدح",
        source_quote_ar="ويجوز النصب في الرحمن الرحيم على المدح",
    ),
    I3rabAlternative(
        key="attributes-implicit-subject",
        topic="إعراب_الرحمن_الرحيم",
        attributed_to="وجه_نحوي_مذكور",
        analysis_ar="وجه الرفع على إضمار مبتدأ، وهو احتمال نحوي منقول.",
        implicit_phrase="هو الرحمن الرحيم",
        case_pattern=("رفع", "رفع"),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ الرفع بإضمار مبتدأ",
        source_quote_ar="والرفع على إضمار مبتدأ",
    ),
    I3rabAlternative(
        key="attributes-first-genitive-second-nominative",
        topic="إعراب_الرحمن_الرحيم",
        attributed_to="وجه_نحوي_مذكور",
        analysis_ar="يجوز خفض الأول ورفع الثاني في التخريج المذكور.",
        implicit_phrase=None,
        case_pattern=("خفض", "رفع"),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ خفض الأول ورفع الثاني",
        source_quote_ar="ويجوز خفض الأول ورفع الثاني",
    ),
    I3rabAlternative(
        key="attributes-first-nominative-second-accusative",
        topic="إعراب_الرحمن_الرحيم",
        attributed_to="وجه_نحوي_مذكور",
        analysis_ar="يجوز رفع أحد الوصفين ونصب الآخر في التخريج المذكور.",
        implicit_phrase=None,
        case_pattern=("رفع", "نصب"),
        source_url=NAHHAS_SOURCE,
        source_locator="سورة الفاتحة ١:١، البسملة؛ رفع أحدهما ونصب الآخر",
        source_quote_ar="ورفع أحدهما ونصب الآخر",
        notes_ar="الوجه المعكوس (نصب، رفع) منقول في العموم؛ لم يُعرض كحالة مستقلة إلا بعد مراجعة.",
    ),
)

def alternatives_for(topic: Topic) -> tuple[I3rabAlternative, ...]:
    if topic not in ("متعلق_الباء", "إعراب_الرحمن_الرحيم"):
        raise I3rabError("Unknown grammar research topic")
    return tuple(x for x in BASMALA_ALTERNATIVES if x.topic == topic)

def enumerate_parse_hypotheses(max_candidates: int = 100) -> dict:
    """Enumerate independent analysis choices without making them authoritative.

    Cartesian combinations are research candidates only. Each candidate carries
    both source attributions; semantic compatibility needs human vetting.
    """
    if type(max_candidates) is not int or not 1 <= max_candidates <= 100:
        raise I3rabError("Invalid candidate limit")
    ba = alternatives_for("متعلق_الباء")
    attributes = alternatives_for("إعراب_الرحمن_الرحيم")
    combinations = [
        {
            "parse_id": b.key + "::" + a.key,
            "ba_analysis": b.key,
            "attribute_analysis": a.key,
            "source_refs": [b.source_url, a.source_url],
            "status": "تركيب_افتراضي_لم_يُراجع",
            "automatically_accepted": False,
        }
        for b in ba for a in attributes
    ]
    return {
        "text_sha256": sha256(BISMILLAH.encode("utf-8")).hexdigest(),
        "individual_alternatives": len(BASMALA_ALTERNATIVES),
        "candidate_combinations_total": len(combinations),
        "candidates": combinations[:max_candidates],
        "published_as_proven": 0,
        "evidence_policy": "Sources and attributed grammatical views are kept separately; no automatic scholarly approval.",
    }
