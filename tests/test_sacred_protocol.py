import unittest
from hashlib import sha256
from mx.sacred_protocol import (
    BISMILLAH,INVOCATION,BISMILLAH_SHA256,SacredProtocolError,TextReference,
    require_basmala,text_fingerprint,mathematical_pattern,defend_statement,
    FOUR_QUL_SURAHS,AYAT_AL_KURSI
)

class SacredProtocolTests(unittest.TestCase):
    def test_basmala_required(self):
        self.assertEqual(require_basmala(INVOCATION+"جذر SUM_EVEN"),"جذر SUM_EVEN")
    def test_no_basmala_rejected(self):
        with self.assertRaises(SacredProtocolError): require_basmala("جذر SUM_EVEN")
    def test_altered_basmala_rejected(self):
        with self.assertRaises(SacredProtocolError): require_basmala(INVOCATION.replace("اللَّهِ","الله")+"جذر SUM_EVEN")
    def test_digest_pinned_to_actual_bytes(self):
        self.assertEqual(BISMILLAH_SHA256,sha256(BISMILLAH.encode()).hexdigest())
    def test_no_fake_quran_text(self):
        self.assertEqual(FOUR_QUL_SURAHS,(109,112,113,114))
        self.assertEqual(AYAT_AL_KURSI,(2,255))
    def test_fingerprint_tracks_codepoint_and_bytes(self):
        r=text_fingerprint(BISMILLAH)
        self.assertEqual(r["codepoints"],len(BISMILLAH))
        self.assertGreater(r["utf8_bytes"],r["codepoints"])
    def test_no_silent_unicode_normalization(self):
        with self.assertRaises(SacredProtocolError): text_fingerprint("e\u0301")
    def test_mathematical_pattern_not_supernatural_claim(self):
        self.assertEqual(mathematical_pattern(BISMILLAH)["claim_status"],
                         "measured_only_not_theological_proof")
    def test_trusted_reference_matches_only_exact_source(self):
        ref=TextReference("BASMALA","verified fixture edition","sample",sha256(BISMILLAH.encode()).hexdigest(),"test reviewer")
        self.assertTrue(ref.verify(BISMILLAH))
        self.assertFalse(ref.verify(BISMILLAH+" "))
        self.assertEqual(defend_statement(trusted_reference=ref,claimed_text=BISMILLAH+" ")["integrity"],"MISMATCH")
    def test_missing_review_rejected(self):
        ref=TextReference("BASMALA","edition","source",sha256(BISMILLAH.encode()).hexdigest(),"")
        with self.assertRaises(SacredProtocolError): ref.verify(BISMILLAH)

    def test_invalid_provenance_fields_rejected(self):
        from dataclasses import replace
        ref = TextReference("BASMALA", "fixture edition", "fixture source",
                            BISMILLAH_SHA256, "fixture reviewer")
        for field in ("edition", "source_location", "reviewed_by"):
            for value in (" ", "\t\n", None, 42, True):
                with self.subTest(field=field, value=value), self.assertRaises(SacredProtocolError):
                    replace(ref, **{field: value}).verify(BISMILLAH)

    def test_non_string_digest_rejected(self):
        ref = TextReference("BASMALA", "edition", "source", None, "reviewer")
        with self.assertRaises(SacredProtocolError):
            ref.verify(BISMILLAH)

    def test_invalid_unicode_scalars_rejected(self):
        for value in ("\ud800", "\udfff", "sample\ud800"):
            with self.subTest(value=repr(value)), self.assertRaises(SacredProtocolError):
                text_fingerprint(value)

    def test_fingerprint_preserves_exact_utf8(self):
        for value in (BISMILLAH, "sample", "sample\n", "sample\r\n"):
            with self.subTest(value=value):
                encoded = value.encode("utf-8")
                result = text_fingerprint(value)
                self.assertEqual(result["utf8_sha256"], sha256(encoded).hexdigest())
                self.assertEqual(result["utf8_bytes"], len(encoded))

    def test_invalid_reference_ids_rejected(self):
        for value in (None, True, 42, [], {}, "", "UNKNOWN"):
            with self.subTest(value=value), self.assertRaises(SacredProtocolError):
                TextReference(value, "fixture edition", "fixture source",
                              BISMILLAH_SHA256, "fixture reviewer").verify(BISMILLAH)
