import unittest
from mx.basmala_mathematics import (
    BISMILLAH, USER_VARIANT, text_vector, compare_variant, study_basmala,
    BasmalaResearchError,
)

class BasmalaMathematicsTests(unittest.TestCase):
    def test_pinned_words_and_letters(self):
        v=text_vector(BISMILLAH)
        self.assertEqual(v["word_count"],4)
        self.assertEqual(v["base_letter_vector"],[3,4,6,6])
        self.assertEqual(v["base_letters"],19)
        self.assertEqual(v["combining_marks"],16)
        self.assertEqual(v["spaces"],3)
        self.assertEqual(v["unicode_codepoints"],38)

    def test_preserve_user_version_without_final_kasra(self):
        u=text_vector(USER_VARIANT)
        self.assertEqual(u["base_letters"],19)
        self.assertEqual(u["combining_marks"],15)
        self.assertEqual(u["unicode_codepoints"],37)
        x=compare_variant(USER_VARIANT)
        self.assertEqual(x["integrity"],"DIFFERENT")
        self.assertEqual(x["delta_marks"],-1)
        self.assertEqual(x["delta_codepoints"],-1)
        self.assertEqual(x["delta_base_letters"],0)

    def test_identical_is_identical(self):
        self.assertEqual(compare_variant(BISMILLAH)["integrity"],"MATCH")

    def test_no_invented_universal_theorem(self):
        x=study_basmala()
        self.assertFalse(x["theorem_of_quranic_mathematical_necessity_proved"])
        self.assertEqual(x["external_models_called"],0)
        self.assertEqual(len(x["grammatical_relations"]),4)

    def test_digit_or_latin_tamper_rejected(self):
        with self.assertRaises(BasmalaResearchError):
            text_vector("hello "+BISMILLAH)

    def test_whitespace_changes_hash_without_new_words(self):
        v=text_vector(BISMILLAH)
        alt=text_vector(BISMILLAH.replace(" ", "  ", 1))
        self.assertEqual(alt["word_count"],v["word_count"])
        self.assertEqual(alt["base_letters"],v["base_letters"])
        self.assertNotEqual(alt["source_sha256"],v["source_sha256"])

    def test_bad_empty_rejected(self):
        with self.assertRaises(BasmalaResearchError):
            text_vector("")

    def test_one_character_difference_detected(self):
        v=text_vector(BISMILLAH.replace("بِ", "تِ", 1))
        self.assertEqual(v["base_letters"],19)
        self.assertNotEqual(v["source_sha256"],text_vector(BISMILLAH)["source_sha256"])
