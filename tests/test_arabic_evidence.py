import unittest
from dataclasses import replace
from mx.arabic_evidence import (Lafz,Maani,Dalil,Hukm,EvidenceError,ReviewerState,
    choose_by_qarinah,validate_lafz,register_qarinah_error,WebClaim,index_claim)
SOURCE=Dalil("dictionary-A","edition-1","page-1","a"*64)
def m(i,signal):
    return Maani(str(i),"معنى عربي مقترح","bn","প্রস্তাবিত অর্থ",(signal,),(SOURCE,))
class ArabicEvidenceTests(unittest.TestCase):
    def test_max_32_distinct_senses(self):
        word=Lafz("عين",tuple(m(i,f"context-{i}") for i in range(32)))
        validate_lafz(word)
        self.assertEqual(choose_by_qarinah(word,frozenset({"context-31"})).selected_sense_id,"31")
    def test_33_rejected_not_universal_claim(self):
        with self.assertRaises(EvidenceError):validate_lafz(Lafz("عين",tuple(m(i,str(i)) for i in range(33))))
    def test_ambiguous_qarinah_unresolved(self):
        word=Lafz("عين",(m(1,"shared"),m(2,"shared")))
        self.assertIsNone(choose_by_qarinah(word,frozenset({"shared"})).selected_sense_id)
    def test_unknown_qarinah_unresolved(self):
        self.assertIsNone(choose_by_qarinah(Lafz("عين",(m(1,"a"),)),frozenset({"b"})).selected_sense_id)
    def test_rejected_sense_cannot_win(self):
        x=Maani("1","شرح","en","translation",("a",),(SOURCE,),Hukm.REFUTED)
        self.assertIsNone(choose_by_qarinah(Lafz("عين",(x,)),frozenset({"a"})).selected_sense_id)
    def test_no_source_refused(self):
        x=Maani("1","شرح","en","translation",("a",),())
        with self.assertRaises(EvidenceError): validate_lafz(Lafz("عين",(x,)))
    def test_duplicate_meaning_rejected(self):
        with self.assertRaises(EvidenceError):validate_lafz(Lafz("عين",(m(1,"a"),m(1,"b"))))
    def test_unreviewed_error_not_a_thiqa_rank(self):
        r=register_qarinah_error("ai-1","q1","1","answer","corrected","",verified=False)
        self.assertEqual(r.state,ReviewerState.DISPUTED)
    def test_verified_error_record(self):
        r=register_qarinah_error("ai-1","q1","1","answer","corrected","review/123",verified=True)
        self.assertEqual(r.state,ReviewerState.ERROR_CONFIRMED)
    def test_verified_error_requires_reference(self):
        with self.assertRaises(EvidenceError):
            register_qarinah_error("ai","q","s","answer","correction","",verified=True)
    def test_web_claim_cannot_be_refuted_without_evidence(self):
        claim=WebClaim("https://example.org","2026-11-30T00:00:00Z","دعوى","text","b"*64,Hukm.REFUTED,())
        with self.assertRaises(EvidenceError):index_claim(claim)
    def test_web_claim_is_pending_and_indexable(self):
        claim=WebClaim("https://example.org","2026-11-30T00:00:00Z","دعوى","text","b"*64,Hukm.NEEDS_TAHQIQ,())
        self.assertEqual(index_claim(claim)["status_ar"],"يحتاج_إلى_تحقيق")

    def test_malformed_sense_fields_fail_closed(self):
        for field in ("sense_id", "sharh_ar", "translation", "language"):
            for value in (None, 42, [], "   "):
                with self.subTest(field=field,value=value), self.assertRaises(EvidenceError):
                    choose_by_qarinah(Lafz("عين",(replace(m(1,"a"),**{field:value}),)),frozenset({"a"}))
    def test_malformed_quote_digest_fail_closed(self):
        for value in (None, 42, [], "a"*63, "A"*64):
            with self.subTest(value=value), self.assertRaises(EvidenceError):
                validate_lafz(Lafz("عين",(replace(m(1,"a"),dalil=(replace(SOURCE,quote_sha256=value),)),)))

    def test_audit_strict_verification_inputs(self):
        for flag, ref in (("false", "review/123"), (1, "review/123"), (None, ""), (True, None), (False, None), (False, 42), (True, "   ")):
            with self.subTest(flag=flag, ref=ref), self.assertRaises(EvidenceError):
                register_qarinah_error("ai", "q", "s", "answer", "correction", ref, verified=flag)
