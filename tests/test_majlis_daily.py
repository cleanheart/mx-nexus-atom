import hashlib, json, tempfile, unittest
from pathlib import Path
from tools.majlis_daily import assess,write_digest
class MajlisDailyTests(unittest.TestCase):
    def test_empty_is_not_fake_research(self):
        r=assess([])
        self.assertEqual(r["distinct_claimed_model_ids"],0)
        self.assertEqual(r["primary_responses"],0)
        self.assertFalse(r["ten_by_ten_complete"])
    def test_model_report_counts_receipt_not_authentication(self):
        with tempfile.TemporaryDirectory() as d:
            text="A real generated research statement sample."
            p=Path(d)/"a.json"
            p.write_text(json.dumps({"model_ref":"vendor/model","status":"responded",
                "response":text,"response_sha256":hashlib.sha256(text.encode()).hexdigest()}))
            r=assess([p])
            self.assertEqual(r["distinct_claimed_model_ids"],1)
            self.assertEqual(r["independently_authenticated_model_calls"],0)
            self.assertEqual(r["scholarly_accepted_claims"],0)
    def test_tampered_answer_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"b.json";p.write_text(json.dumps({"model_ref":"model","status":"responded",
                    "response":"body changed unexpectedly","response_sha256":"a"*64}))
            r=assess([p]);self.assertEqual(r["responses_with_valid_local_digest"],0)
            self.assertEqual(r["errors"][0]["error"],"digest_mismatch")
    def test_report_written_original_arabic(self):
        with tempfile.TemporaryDirectory() as d:
            write_digest(assess([]),Path(d))
            self.assertTrue((Path(d)/"REPORT_AR.md").read_text().startswith("بِسْمِ"))
