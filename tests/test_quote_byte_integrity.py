import unittest
from hashlib import sha256
from mx.arabic_evidence import Dalil, EvidenceError, verify_quote_bytes


class QuoteByteIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.quote = "اختبار".encode("utf-8")
        self.evidence = Dalil("fixture", "synthetic", "1", sha256(self.quote).hexdigest())

    def test_exact_bytes(self):
        self.assertIsNone(verify_quote_bytes(self.evidence, self.quote))

    def test_changed_bytes(self):
        for changed in (self.quote + b"\n", b"", self.quote + b" "):
            with self.subTest(changed=changed), self.assertRaises(EvidenceError):
                verify_quote_bytes(self.evidence, changed)

    def test_wrong_type(self):
        for changed in (self.quote.decode(), bytearray(self.quote), None):
            with self.subTest(changed=changed), self.assertRaises(EvidenceError):
                verify_quote_bytes(self.evidence, changed)
