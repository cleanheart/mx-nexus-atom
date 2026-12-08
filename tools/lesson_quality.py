"""Deterministic structural lint for model-produced MX-ATOM lessons.

This is not semantic approval. A structurally valid lesson still requires a distinct
model/human review and concrete implementation evidence.
"""
import re

def evaluate_lesson(text):
    if not isinstance(text, str) or not text.strip():
        return {"status":"STRUCTURE_FAIL","reasons":["empty_lesson"]}
    lower=text.casefold()
    reasons=[]
    required={
        "definition":("definition",),
        "analogy":("analogy",),
        "example":("example",),
        "exercise":("exercise",),
        "positive_test":("positive test","positive:"),
        "negative_test":("negative test","negative:"),
        "expected_result":("expected",),
        "limitations":("limitation",),
    }
    for label,needles in required.items():
        if not any(n in lower for n in needles):
            reasons.append("missing_"+label)
    if re.search(r"\`\`\`\s*(python|javascript|js)\b", lower):
        reasons.append("foreign_language_code_fence")
    forbidden=(
        "python/javascript dsl","python/js dsl","atom is a python",
        "type checking at runtime","type-checking at runtime",
    )
    for phrase in forbidden:
        if phrase in lower:
            reasons.append("forbidden_claim:"+phrase)
    if "compile-time" not in lower and "compile time" not in lower and "static analysis" not in lower:
        reasons.append("missing_compile_time_semantics")
    return {
        "status":"STRUCTURE_FAIL" if reasons else "STRUCTURE_PASS_REVIEW_REQUIRED",
        "reasons":reasons,
        "semantic_review_required":True,
        "execution_verified":False,
    }
