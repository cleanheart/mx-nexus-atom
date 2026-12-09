import unittest
from mx.arabic_evidence import (Dalil,Maani,Lafz,Hukm,WebClaim,
                                  register_qarinah_error)
from mx.arabic_store import (open_store,save_lafz,save_web_claim,save_model_error,snapshot,StoreError,\n    record_claim_decision,active_verified_claims,refuted_claim_archive)
class ArabicStoreTests(unittest.TestCase):
    def setUp(self):self.db=open_store(":memory:")
    def tearDown(self):self.db.close()
    def word(self,n=32):
        src=Dalil("dict","edition","page","0"*64)
        return Lafz("عين",tuple(Maani(str(i),"شرح عربي","bn",
                "বাংলা অনুবাদ "+str(i),("qarina-"+str(i),),(src,))
                for i in range(n)))
    def test_32_meanings_persist_separately(self):
        save_lafz(self.db,self.word())
        self.assertEqual(snapshot(self.db)["senses"],32)
        self.assertEqual(snapshot(self.db)["translations"],32)
    def test_repeat_write_idempotent(self):
        item=self.word()
        save_lafz(self.db,item);save_lafz(self.db,item)
        self.assertEqual(snapshot(self.db)["senses"],32)
    def test_no_silent_new_sense_version(self):
        save_lafz(self.db,self.word())
        with self.assertRaises(StoreError):save_lafz(self.db,self.word(31))
    def test_web_claim_persisted_with_status(self):
        x=WebClaim("https://example.org/post","2026-11-30T00:00:00Z",
                   "دعوى تحتاج إلى تحقيق","bn","b"*64,Hukm.NEEDS_TAHQIQ,())
        save_web_claim(self.db,x)
        self.assertEqual(snapshot(self.db)["web_claims"],1)
    def test_correction_propagates_from_active_view_to_refuted_archive(self):
        claim=WebClaim("https://example.org/claim","2026-12-09T00:00:00Z",
            "دعوى قيد التحقيق","bn","c"*64,Hukm.NEEDS_TAHQIQ,())
        digest=save_web_claim(self.db,claim)
        record_claim_decision(self.db,digest,Hukm.SAHIH_EVIDENCE,
            "review:independent-support","2026-12-09T00:01:00Z","reviewer-a")
        self.assertEqual(len(active_verified_claims(self.db)),1)
        record_claim_decision(self.db,digest,Hukm.REFUTED,
            "review:counterexample","2026-12-09T00:02:00Z","reviewer-b")
        self.assertEqual(active_verified_claims(self.db),[])
        self.assertEqual(len(refuted_claim_archive(self.db)),1)

    def test_invalid_or_unknown_review_cannot_publish_claim(self):
        with self.assertRaises(StoreError):
            record_claim_decision(self.db,"d"*64,Hukm.SAHIH_EVIDENCE,
                "review:missing","2026-12-09T00:00:00Z","reviewer")
        self.assertEqual(active_verified_claims(self.db),[])

    def test_model_error_persists_without_awarding_reliability(self):
        x=register_qarinah_error("model-1","question-1","s1",
            "wrong answer","corrected answer","review/1",verified=True)
        save_model_error(self.db,x)
        self.assertEqual(snapshot(self.db)["reviewer_audit"],1)
        r=self.db.execute("SELECT reviewer_state FROM reviewer_audit").fetchone()[0]
        self.assertEqual(r,"ثبت_الخطأ")
