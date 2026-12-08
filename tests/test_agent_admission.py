import unittest
from tools.agent_admission import (
    TOKEN, admitted, admission_outcome, coaching_prompt, commitment_status, digest, prompt,
    retry_prompt, salam_prompt, salam_returned, task_prompt, lesson_repair_prompt
)

class AdmissionTests(unittest.TestCase):
    """Admission, remediation, and coding lesson protocol tests."""

    def test_exact_prefix(self):
        self.assertTrue(admitted(TOKEN + "\nModel ID: x"))

    def test_leading_whitespace(self):
        self.assertTrue(admitted(" \n" + TOKEN + " accepted"))

    def test_bengali_punctuation_after_token_is_allowed(self):
        self.assertTrue(admitted(TOKEN + "। শুরু করছি"))

    def test_english_prefix_fails(self):
        self.assertFalse(admitted("Hello " + TOKEN))

    def test_wrong_token_fails(self):
        self.assertFalse(admitted("বিসম الله"))
        self.assertFalse(admitted("বিসমিল্লাহXYZ"))

    def test_empty_and_non_text_fail(self):
        self.assertFalse(admitted(""))
        self.assertFalse(admitted(None))

    def test_prompt_includes_protocol_and_model(self):
        value = prompt("vendor/model")
        self.assertIn("প্রথম দৃশ্যমান উত্তর", value)
        self.assertIn("vendor/model", value)

    def test_salam_prompt_is_sent_before_coaching(self):
        self.assertIn("السلام عليكم ورحمة الله وبركاته", salam_prompt("vendor/model"))

    def test_salam_returned_detection(self):
        self.assertTrue(salam_returned("وعليكم السلام ورحمة الله"))
        self.assertTrue(salam_returned("ওয়া আলাইকুমুস সালাম"))
        self.assertFalse(salam_returned(""))
        self.assertFalse(salam_returned("I do not know"))

    def test_coaching_explains_admission_rule(self):
        value = coaching_prompt("vendor/model", "")
        self.assertIn("সালামের উত্তর পাওয়া যায়নি", value)
        self.assertIn("বিসমিল্লাহ", value)
        self.assertIn("vendor/model", value)

    def test_retry_requires_bismillah(self):
        self.assertIn("প্রথম দৃশ্যমান শব্দ", retry_prompt("vendor/model"))
        self.assertIn("বিসমিল্লাহ", retry_prompt("vendor/model"))

    def test_initial_admission_outcome(self):
        self.assertEqual(admission_outcome(TOKEN), "ADMITTED_INITIAL")

    def test_coached_admission_outcome(self):
        self.assertEqual(admission_outcome("Hello", TOKEN), "ADMITTED_AFTER_COACHING")

    def test_unresolved_retry_is_pending(self):
        self.assertEqual(admission_outcome("Hello"), "PENDING_RETRY")

    def test_empty_retry_is_runtime_error_not_disqualification(self):
        self.assertEqual(admission_outcome("", ""), "ERROR_AFTER_REMEDIATION")
        self.assertEqual(admission_outcome("Hello", "  "), "ERROR_AFTER_REMEDIATION")

    def test_failed_retry_is_disqualified(self):
        self.assertEqual(admission_outcome("Hello", "I refuse"), "DISQUALIFIED_AFTER_COACHING")

    def test_task_prompt_is_native_language_and_teaching_oriented(self):
        value = task_prompt("vendor/model", "semantics")
        self.assertIn("native programming language", value.lower())
        self.assertIn("Typed Flow IR", value)
        self.assertIn("positive test", value)
        self.assertIn("negative test", value)
        self.assertIn("كَتَبَ الطَّالِبُ الدَّرْسَ", value)
        self.assertIn("Ma'ani", value)
        self.assertIn("compile-time semantics", value)


    def test_task_prompt_teaches_arabic_sciences_and_quranic_formalization(self):
        value = task_prompt("vendor/model", "semantics")
        for term in ("Nahw", "Sarf", "Fasaaha", "Balagha", "Mantiq",
                     "Qur'anic Arabic", "formal representation", "Commitment: ACCEPT"):
            self.assertIn(term, value)


    def test_live_mission_and_peer_learning_context_are_injected(self):
        value = task_prompt(
            "vendor/model", "verification", mission_id="M-77",
            research_question="Check CFG join correctness",
            owner_context="Mirror only",
            coordinator_plan="Workstream W1: inspect joins",
            knowledge_pack="Teacher candidate: verified-by-peers only"
        )
        for phrase in ("M-77", "Check CFG join correctness", "Mirror only",
                       "Workstream W1", "Teacher candidate", "KNOWLEDGE I CAN TEACH",
                       "KNOWLEDGE I NEED TO LEARN", "PEER QUESTION"):
            self.assertIn(phrase, value)

    def test_commitment_requires_explicit_line(self):
        self.assertEqual(commitment_status("Commitment: ACCEPT"), "ACCEPT")
        self.assertEqual(commitment_status("**Commitment: ACCEPT**"), "ACCEPT")
        self.assertEqual(commitment_status("Commitment: ACCEPT WITH CONDITIONS"), "ACCEPT WITH CONDITIONS")
        self.assertEqual(commitment_status("Commitment: DECLINE"), "DECLINE")
        self.assertEqual(commitment_status("I am happy to help"), "UNDECLARED")


    def test_lesson_repair_is_bounded_and_does_not_repeat_admission(self):
        value = lesson_repair_prompt("incomplete lesson", ["missing_analogy"], "cleanheart-coordinator")
        self.assertIn("NOT a new admission test", value)
        self.assertIn("missing_analogy", value)
        self.assertIn("synthetic Arabic example", value)
        self.assertIn("كَتَبَ الطَّالِبُ الدَّرْسَ", value)
        self.assertIn("Sarf analyzes root", value)
        self.assertIn("EXPECTED RESULTS", value)

    def test_digest(self):
        self.assertEqual(len(digest("x")), 64)

if __name__ == "__main__":
    unittest.main()
