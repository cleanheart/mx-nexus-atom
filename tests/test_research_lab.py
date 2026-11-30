import unittest
from hashlib import sha256
from mx.research_lab import (LabContribution,LabError,analyze_arabic,validate_contributions,generate_research_round)

class ResearchLabTests(unittest.TestCase):
    def test_measured_repeated_word(self):
        x=analyze_arabic("بسم الله بسم الله")
        self.assertEqual(x["arabic_token_count"],4)
        self.assertEqual(x["distinct_surface_forms"],2)
        self.assertEqual(x["repeated_surface_forms"][0]["positions"],[1,3])
        self.assertFalse(x["meaning_or_qarinah_validated"])
    def test_unmodified_source_digest(self):
        sample="بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
        self.assertEqual(analyze_arabic(sample)["source_sha256"],sha256(sample.encode()).hexdigest())
    def test_no_grammar_or_miracle_claim(self):
        p=analyze_arabic("الله الرحمن الرحيم")
        self.assertEqual(p["derived_grammar_claims"],[])
        self.assertEqual(p["pattern_status"],"SURFACE_STATISTICS_ONLY_REQUIRES_LINGUISTIC_REVIEW")
    def test_empty_rejected(self):
        with self.assertRaises(LabError):analyze_arabic("")
    def test_non_arabic_rejected(self):
        with self.assertRaises(LabError):analyze_arabic("not arabic")
    def test_unverified_chairs_not_made_authoritative(self):
        cs=(LabContribution("ChatGPT",False,"primary","إجابة",("example-source",)),)
        x=validate_contributions(cs)
        self.assertEqual(x["responses_received"],1)
        self.assertEqual(x["externally_authenticated_providers"],0)
        self.assertFalse(x["truth_approved_by_code"])
    def test_duplicate_chair_rejected(self):
        c=LabContribution("Claude",False,"primary","",())
        with self.assertRaises(LabError):validate_contributions((c,c))
    def test_invalid_role_rejected(self):
        with self.assertRaises(LabError):
            validate_contributions((LabContribution("Gemini",False,"fake","",()),))
    def test_blank_chamber_is_honest(self):
        x=generate_research_round("بسم الله",())
        self.assertEqual(x["participation"]["responses_received"],0)
        self.assertEqual(len(x["research_questions_ar"]),4)
