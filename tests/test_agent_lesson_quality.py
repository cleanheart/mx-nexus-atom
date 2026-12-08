import unittest
from tools.lesson_quality import evaluate_lesson

GOOD = """
Definition: A lexer converts source characters into language tokens.
Analogy: It is like the body's sensory system grouping signals before the brain interprets them.
Example: ATOM pseudocode: let total: Int = 3;
Exercise: Define tokens for an identifier and integer literal.
Positive test: let x: Int = 4; produces Let, Identifier, Int, Integer tokens.
Negative test: an unterminated string produces a lexical diagnostic.
Expected result: the valid source tokenizes; the malformed string fails with a source span.
Type checking is compile-time semantic analysis.
Limitations: this is a teaching example, not an executed test.
"""

class LessonQualityTests(unittest.TestCase):
    def test_good_native_lesson_still_requires_review(self):
        result=evaluate_lesson(GOOD)
        self.assertEqual(result["status"],"STRUCTURE_PASS_REVIEW_REQUIRED")
        self.assertTrue(result["semantic_review_required"])
        self.assertFalse(result["execution_verified"])

    def test_python_code_fence_is_rejected(self):
        result=evaluate_lesson(GOOD+"\n"+chr(96)*3+"python\nprint('not ATOM')\n")
        self.assertIn("foreign_language_code_fence",result["reasons"])

    def test_dsl_and_runtime_type_claims_are_rejected(self):
        result=evaluate_lesson(GOOD+" ATOM is a Python/JavaScript DSL. Type checking at runtime.")
        self.assertTrue(any(x.startswith("forbidden_claim:") for x in result["reasons"]))

    def test_correct_negative_dsl_statement_is_not_rejected(self):
        result=evaluate_lesson(GOOD+" ATOM is not a Python/JavaScript DSL.")
        self.assertNotIn("forbidden_claim:python/javascript dsl",result["reasons"])

    def test_missing_sections_fail(self):
        result=evaluate_lesson("A compiler transforms source text.")
        self.assertEqual(result["status"],"STRUCTURE_FAIL")
        self.assertIn("missing_analogy",result["reasons"])

    def test_empty_lesson_fails(self):
        self.assertEqual(evaluate_lesson("")["status"],"STRUCTURE_FAIL")

if __name__=="__main__":
    unittest.main()
