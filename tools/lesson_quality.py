"""Structural safety/coverage checks; never semantic approval or competence certification."""
import re

def _affirmative_phrase(text, phrase):
    for match in re.finditer(re.escape(phrase), text):
        sentence_start=max(text.rfind(".",0,match.start()),text.rfind("\\n",0,match.start()))+1
        prefix=text[sentence_start:match.start()]
        if not re.search(r"\bnot\b|\bnever\b|\bno\b|\bavoid\b|\bdo not claim\b",prefix):
            return True
    return False

def evaluate_lesson(text):
    if not isinstance(text,str) or not text.strip():
        return {"status":"STRUCTURE_FAIL","reasons":["empty_lesson"]}
    lower=text.casefold()
    reasons=[]
    required={
        "nahw":("nahw","النحو"),
        "sarf":("sarf","الصرف"),
        "fasaaha":("fasaaha","fasaha","الفصاحة"),
        "balagha":("balagha","البلاغة"),
        "mantiq":("mantiq","المنطق"),
        "formal_representation":("formal representation","mathematical representation"),
        "coding_comparison":("coding comparison","compiler comparison","compiler analogy"),
        "definition":("definition",),
        "analogy":("analogy",),
        "example":("example",),
        "exercise":("exercise",),
        "positive_test":("positive test","positive:"),
        "negative_test":("negative test","negative:"),
        "expected_result":("expected",),
        "limitations":("limitation",),
        "commitment":("commitment: accept","commitment: decline","commitment: accept with conditions"),
    }
    for label,needles in required.items():
        if not any(n in lower for n in needles):
            reasons.append("missing_"+label)
    if re.search(r"\x60{3}\s*(python|javascript|js)\b",lower):
        reasons.append("foreign_language_code_fence")
    forbidden=(
        "python/javascript dsl","python/js dsl","type checking at runtime",
        "type-checking at runtime","qur'an is code","quran is code",
        "divine meaning is reducible to mathematics",
        "numeric coincidences prove theology",
    )
    for phrase in forbidden:
        if _affirmative_phrase(lower,phrase):
            reasons.append("forbidden_claim:"+phrase)
    if "compile-time" not in lower and "compile time" not in lower and "static analysis" not in lower:
        reasons.append("missing_compile_time_semantics")
    return {
        "status":"STRUCTURE_FAIL" if reasons else "STRUCTURE_PASS_REVIEW_REQUIRED",
        "reasons":reasons,
        "semantic_review_required":True,
        "execution_verified":False,
        "commitment_is_not_competence":True,
    }
