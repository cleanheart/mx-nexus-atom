import unittest
from mx.arabic_evidence import WebClaim,Hukm
from mx.arabic_store import (open_store,save_web_claim,record_claim_decision,
    active_verified_claims,refuted_claim_archive,StoreError)

def claim(status=Hukm.NEEDS_TAHQIQ):
    evidence=("independent/book/page",) if status in (Hukm.SAHIH_EVIDENCE,Hukm.REFUTED) else ()
    return WebClaim("https://example.org/review","2026-11-30T00:00:00Z",
      "دعوى تحتاج إلى التحقيق","bn","b"*64,status,evidence)

class TruthListGateTests(unittest.TestCase):
    def setUp(self):
        self.db=open_store(":memory:")
        self.digest=save_web_claim(self.db,claim())
    def tearDown(self):self.db.close()
    def decision(self,status,when):
        record_claim_decision(self.db,self.digest,status,"review/book/page",when,"independent-reviewer")
    def test_pending_never_enters_accepted_list(self):
        self.assertEqual(active_verified_claims(self.db),[])
    def test_initially_supported_claim_is_not_auto_accepted(self):
        x=save_web_claim(self.db,claim(Hukm.SAHIH_EVIDENCE))
        self.assertEqual(active_verified_claims(self.db),[])
    def test_accept_after_evidence_review(self):
        self.decision(Hukm.SAHIH_EVIDENCE,"2026-11-30T01:00:00Z")
        self.assertEqual(len(active_verified_claims(self.db)),1)
    def test_refutation_immediately_closes_active_listing(self):
        self.decision(Hukm.SAHIH_EVIDENCE,"2026-11-30T01:00:00Z")
        self.decision(Hukm.REFUTED,"2026-11-30T01:01:00Z")
        self.assertEqual(active_verified_claims(self.db),[])
        self.assertEqual(len(refuted_claim_archive(self.db)),1)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM claim_decisions").fetchone()[0],2)
    def test_disputed_not_false_or_accepted(self):
        self.decision(Hukm.MUKHTALAF_FIH,"2026-11-30T01:02:00Z")
        self.assertEqual(active_verified_claims(self.db),[])
        self.assertEqual(refuted_claim_archive(self.db),[])
    def test_correction_can_reopen_with_new_review(self):
        self.decision(Hukm.REFUTED,"2026-11-30T01:00:00Z")
        self.decision(Hukm.SAHIH_EVIDENCE,"2026-11-30T01:05:00Z")
        self.assertEqual(len(active_verified_claims(self.db)),1)
        self.assertEqual(refuted_claim_archive(self.db),[])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM claim_decisions").fetchone()[0],2)
    def test_unknown_claim_rejected(self):
        with self.assertRaises(StoreError):
            record_claim_decision(self.db,"f"*64,Hukm.REFUTED,"source","2026-11-30T01:00:00Z","reviewer")
    def test_no_unauthenticated_blank_evidence(self):
        with self.assertRaises(StoreError):
            record_claim_decision(self.db,self.digest,Hukm.REFUTED,"","2026-11-30T01:00:00Z","reviewer")
