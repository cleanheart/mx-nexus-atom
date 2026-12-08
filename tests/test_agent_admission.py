import unittest
from tools.agent_admission import TOKEN, admitted, digest, prompt, task_prompt

class AdmissionTests(unittest.TestCase):\n    """Deterministic tests for the exact admission gate and language-specific task."""
    def test_exact_prefix(self):
        self.assertTrue(admitted(TOKEN + "\\nModel ID: x"))

    def test_leading_whitespace(self):
        self.assertTrue(admitted(" \\n" + TOKEN + " accepted"))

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

    def test_task_prompt_is_language_specific(self):
        value = task_prompt("vendor/model", "semantics")
        self.assertIn("native programming-language project", value)
        self.assertIn("not atomic physics", value.lower())
        self.assertIn("9999000000000000002", value)

    def test_digest(self):
        self.assertEqual(len(digest("x")), 64)

if __name__ == "__main__":
    unittest.main()
