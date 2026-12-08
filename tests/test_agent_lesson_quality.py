import unittest
from tools.lesson_quality import evaluate_lesson

GOOD = """
Definition: Nahw (النحو) models syntax and i'rab; Sarf (الصرف) models morphology.
Fasaaha (الفصاحة) concerns linguistic clarity; Balagha (البلاغة) studies rhetorical meaning;
Mantiq (المنطق) formalizes propositions and inference.
Analogy: Arabic grammar has structured relations, like a compiler's AST and semantic checks.
Formal representation: Token records, morphology feature bundles, dependency edges and predicates.
Coding comparison: Nahw resembles parsing; Sarf resembles morphological analysis; Mantiq resembles proof obligations.
Example: synthetic Arabic example only, with no tafsir claim.
Exercise: annotate a token, its root/pattern and one dependency edge.
Positive test: a well-formed token receives a stable morphological record.
Negative test: an unsupported root claim is marked uncertain, not asserted.
Expected result: formal features remain separate from interpretation.
Type checking is compile-time semantic analysis.
Limitations: a formal model cannot replace Qur'anic context or tafsir. The Qur'an is not code.
Commitment: ACCEPT WITH CONDITIONS — deliver a tested morphology schema proposal.
"""

class LessonQualityTests(unittest.TestCase):
    def test_complete_lesson_passes_structure_but_not_semantics(self):
        result=evaluate_lesson(GOOD)
        self.assertEqual(result["status"],"STRUCTURE_PASS_REVIEW_REQUIRED")
        self.assertTrue(result["semantic_review_required"])
        self.assertFalse(result["execution_verified"])
        self.assertTrue(result["commitment_is_not_competence"])

    def test_python_code_fence_is_rejected(self):
        result=evaluate_lesson(GOOD+"\n"+chr(96)*3+"python\nprint('not ATOM')\n")
        self.assertIn("foreign_language_code_fence",result["reasons"])

    def test_unsafe_reduction_claim_is_rejected(self):
        result=evaluate_lesson(GOOD+" Divine meaning is reducible to mathematics.")
        self.assertIn("forbidden_claim:divine meaning is reducible to mathematics",result["reasons"])

    def test_runtime_type_claim_is_rejected(self):
        result=evaluate_lesson(GOOD+" Type checking at runtime.")
        self.assertIn("forbidden_claim:type checking at runtime",result["reasons"])

    def test_missing_arabic_disciplines_fail(self):
        result=evaluate_lesson("A compiler transforms source text.")
        self.assertEqual(result["status"],"STRUCTURE_FAIL")
        self.assertIn("missing_nahw",result["reasons"])
        self.assertIn("missing_mantiq",result["reasons"])

    def test_empty_lesson_fails(self):
        self.assertEqual(evaluate_lesson("")["status"],"STRUCTURE_FAIL")

if __name__=="__main__":
    unittest.main()
