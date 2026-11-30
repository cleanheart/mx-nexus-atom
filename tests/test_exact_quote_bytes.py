"""Synthetic byte-integrity fixtures; no sacred or scholarly quotations."""
import unittest
from dataclasses import replace
from hashlib import sha256
from mx.arabic_evidence import Dalil, EvidenceError, verify_quote_bytes


class ExactQuoteBytesTests(unittest.TestCase):
    def test_pinned_known_digest(self):
        evidence = Dalil("synthetic", "fixture-v1", "1",
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
        self.assertIsNone(verify_quote_bytes(evidence, b"abc"))
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(evidence, b"abd")

    def test_no_normalization_or_newline_conversion(self):
        original = "caf\u00e9\n".encode("utf-8")
        evidence = Dalil("synthetic", "fixture-v1", "2", sha256(original).hexdigest())
        self.assertIsNone(verify_quote_bytes(evidence, original))
        for changed in ("cafe\u0301\n".encode("utf-8"), original.replace(b"\n", b"\r\n"), original[:-1]):
            with self.subTest(changed=changed), self.assertRaises(EvidenceError):
                verify_quote_bytes(evidence, changed)

    def test_non_bytes_and_malformed_digest_rejected(self):
        evidence = Dalil("synthetic", "fixture-v1", "3", sha256(b"abc").hexdigest())
        for value in ("abc", bytearray(b"abc"), memoryview(b"abc")):
            with self.subTest(value=value), self.assertRaises(EvidenceError):
                verify_quote_bytes(evidence, value)
        for digest in (None, evidence.quote_sha256.upper(), "0" * 63):
            with self.subTest(digest=digest), self.assertRaises(EvidenceError):
                verify_quote_bytes(replace(evidence, quote_sha256=digest), b"abc")
