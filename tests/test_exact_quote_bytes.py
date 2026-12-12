"""Thirteen exact-byte regression scenarios; synthetic fixtures only."""
import unittest
from dataclasses import replace
from hashlib import sha256

from mx.arabic_evidence import Dalil, EvidenceError, verify_quote_bytes


def record(raw: bytes) -> Dalil:
    return Dalil("synthetic-fixture", "fixture-v1", "case", sha256(raw).hexdigest())


class ExactQuoteBytesTests(unittest.TestCase):
    def test_01_valid_ascii_bytes(self):
        self.assertIsNone(verify_quote_bytes(record(b"abc"), b"abc"))

    def test_02_modified_byte_rejected(self):
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(b"abc"), b"abd")

    def test_03_utf8_multibyte_preserved(self):
        raw = "বাংলা".encode("utf-8")
        self.assertIsNone(verify_quote_bytes(record(raw), raw))

    def test_04_composed_unicode_not_normalized(self):
        raw = "café".encode("utf-8")
        self.assertIsNone(verify_quote_bytes(record(raw), raw))
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(raw), "cafe\u0301".encode("utf-8"))

    def test_05_lf_not_converted_to_crlf(self):
        raw = b"line1\nline2"
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(raw), raw.replace(b"\n", b"\r\n"))

    def test_06_truncation_rejected(self):
        raw = b"complete quote"
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(raw), raw[:-1])

    def test_07_appended_bytes_rejected(self):
        raw = b"complete quote"
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(raw), raw + b" ")

    def test_08_empty_bytes_with_matching_digest(self):
        self.assertIsNone(verify_quote_bytes(record(b""), b""))

    def test_09_string_input_rejected(self):
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(b"abc"), "abc")

    def test_10_bytearray_input_rejected(self):
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(b"abc"), bytearray(b"abc"))

    def test_11_memoryview_input_rejected(self):
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(record(b"abc"), memoryview(b"abc"))

    def test_12_missing_digest_rejected(self):
        evidence = replace(record(b"abc"), quote_sha256=None)
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(evidence, b"abc")

    def test_13_malformed_digest_rejected(self):
        evidence = replace(record(b"abc"), quote_sha256="0" * 63)
        with self.assertRaises(EvidenceError):
            verify_quote_bytes(evidence, b"abc")


if __name__ == "__main__":
    unittest.main()
