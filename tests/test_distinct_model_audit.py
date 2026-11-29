import unittest
from hashlib import sha256
from tools.audit_distinct_research import audit

def entry(slot,model,text):
    return {"slot":slot,"model_ref":model,"response":text,"status":"responded",
            "response_sha256":sha256(text.encode()).hexdigest()}

class ModelReceiptAuditTests(unittest.TestCase):
    def test_ten_distinct_models(self):
        reports=[entry(str(i),f"vendor/model{i}",f"actual reply #{i}") for i in range(10)]
        self.assertTrue(audit(reports)["complete"])
    def test_nine_not_ten(self):
        reports=[entry(str(i),f"vendor/model{i}",f"reply{i}") for i in range(9)]
        self.assertFalse(audit(reports)["complete"])
    def test_same_model_ten_roles_not_ten(self):
        r=[entry(str(i),"vendor/same",f"reply{i}") for i in range(10)]
        self.assertEqual(audit(r)["valid_distinct_models"],1)
    def test_mock_not_counted(self):
        r=entry("01","vendor/a","hello");r["status"]="mock"
        self.assertEqual(audit([r])["valid_distinct_models"],0)
    def test_wrong_sha_not_counted(self):
        r=entry("01","vendor/a","hello");r["response_sha256"]="0"*64
        self.assertEqual(audit([r])["valid_distinct_models"],0)
    def test_duplicate_slot_not_counted(self):
        r=[entry("01","vendor/a","hello"),entry("01","vendor/b","world")]
        self.assertFalse(audit(r)["complete"])
        self.assertEqual(audit(r)["valid_distinct_models"],1)
    def test_failure_not_counted(self):
        r=entry("02","vendor/b","hello");r["status"]="error"
        self.assertEqual(audit([r])["valid_distinct_models"],0)
    def test_mixed_sources(self):
        r=[entry("01","model/a","a"),entry("02","model/b","b")]
        self.assertEqual(audit(r)["valid_distinct_models"],2)

if __name__=="__main__":unittest.main()
