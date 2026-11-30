import unittest
from dataclasses import replace
from hashlib import sha256
from mx.sacred_protocol import BISMILLAH
from mx.basmala_alternative_irab import (
    BASMALA_ALTERNATIVES, alternatives_for, enumerate_parse_hypotheses,
    I3rabAlternative, I3rabError
)

class BasmalaAlternateIrabTests(unittest.TestCase):
    def test_three_attributed_basmalah_governor_views(self):
        v=alternatives_for("متعلق_الباء")
        self.assertEqual(len(v), 3)
        self.assertEqual(set(x.attributed_to for x in v),
                         {"الفراء", "البصريون", "الكسائي"})
        self.assertEqual({x.case_pattern for x in v},
                         {("نصب",), ("رفع",), ("لا_محل",)})

    def test_attribute_parse_variants_are_distinct(self):
        v=alternatives_for("إعراب_الرحمن_الرحيم")
        self.assertGreaterEqual(len(v), 4)
        self.assertIn(("خفض", "رفع"), [x.case_pattern for x in v])
        self.assertIn(("نصب", "نصب"), [x.case_pattern for x in v])
        self.assertIn(("رفع", "رفع"), [x.case_pattern for x in v])

    def test_all_have_specific_source_without_auto_certification(self):
        for x in BASMALA_ALTERNATIVES:
            self.assertTrue(x.source_url.startswith("https://"))
            self.assertTrue(x.source_locator)
            self.assertTrue(x.source_quote_ar)
            self.assertIn("مراجعة", x.status)

    def test_cross_product_is_unreviewed_not_proven(self):
        result=enumerate_parse_hypotheses()
        self.assertEqual(result["candidate_combinations_total"],
                         len(alternatives_for("متعلق_الباء")) *
                         len(alternatives_for("إعراب_الرحمن_الرحيم")))
        self.assertTrue(all(not x["automatically_accepted"] for x in result["candidates"]))
        self.assertEqual(result["published_as_proven"], 0)

    def test_invariant_source_digest(self):
        result=enumerate_parse_hypotheses()
        self.assertEqual(result["text_sha256"],sha256(BISMILLAH.encode()).hexdigest())

    def test_invalid_unverified_certification_rejected(self):
        with self.assertRaises(I3rabError):
            replace(BASMALA_ALTERNATIVES[0],
                    status="مقبول_بعد_مراجعة_بشرية")

    def test_empty_source_cannot_be_registered(self):
        with self.assertRaises(I3rabError):
            replace(BASMALA_ALTERNATIVES[0], source_url="")

    def test_invalid_topic_rejected(self):
        with self.assertRaises(I3rabError):
            alternatives_for("unrelated")

    def test_candidate_limit_is_bounded(self):
        r=enumerate_parse_hypotheses(2)
        self.assertEqual(len(r["candidates"]), 2)
        self.assertGreater(r["candidate_combinations_total"],2)
        with self.assertRaises(I3rabError):
            enumerate_parse_hypotheses(0)
