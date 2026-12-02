"""Synthetic fixtures only: digest integrity is not religious authenticity."""
import unittest
from hashlib import sha256

from mx.sacred_protocol import TextReference, defend_statement


class SacredTrustBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.sample = "synthetic non-sacred fixture"
        self.reference = TextReference(
            "MANZIL_COLLECTION", "synthetic edition", "synthetic source",
            sha256(self.sample.encode("utf-8")).hexdigest(), "synthetic reviewer",
        )

    def test_mismatch_quarantines(self):
        result = defend_statement(
            trusted_reference=self.reference, claimed_text=self.sample + " "
        )
        self.assertEqual(result["integrity"], "MISMATCH")
        self.assertEqual(result["decision"], "quarantine")
        self.assertIs(result["religious_authenticity_automatically_established"], False)

    def test_matching_caller_digest_does_not_authenticate_edition(self):
        result = defend_statement(
            trusted_reference=self.reference, claimed_text=self.sample
        )
        self.assertEqual(result["integrity"], "MATCH")
        self.assertEqual(result["decision"], "eligible_for_scholarly_review")
        self.assertIs(result["religious_authenticity_automatically_established"], False)
