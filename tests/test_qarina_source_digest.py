import unittest
from mx.qarina import EvidenceSignal, Sense, QarinaError, interpret

class QarinaDigestTests(unittest.TestCase):
    def test_aliases_do_not_multiply_claimed_digest(self):
        signals = (EvidenceSignal("a", Sense.LITERAL, "edition A", 3, "a"*64),
                   EvidenceSignal("b", Sense.LITERAL, "alias A", 3, "a"*64),
                   EvidenceSignal("c", Sense.FIGURATIVE, "B", 5, "b"*64))
        self.assertIs(interpret("example", signals).sense, Sense.FIGURATIVE)
        self.assertEqual(interpret("example", signals[::-1]), interpret("example", signals))
    def test_invalid_digest(self):
        for digest in ("", "A"*64, "g"*64, 42, "a"*63):
            with self.subTest(digest=digest):
                with self.assertRaises(QarinaError):
                    interpret("example", (EvidenceSignal("a", Sense.LITERAL, "A", 3, digest),))
    def test_legacy_label_grouping(self):
        signals = (EvidenceSignal("a", Sense.LITERAL, "A", 3),
                   EvidenceSignal("b", Sense.LITERAL, "A", 3),
                   EvidenceSignal("c", Sense.FIGURATIVE, "B", 5))
        self.assertIs(interpret("example", signals).sense, Sense.FIGURATIVE)
