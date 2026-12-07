import unittest
from mx.free_researchers import (ResearchError,free_text_models,roster,call_free_model,research_report)

MODEL="supplier/alpha:free"
class FreeResearchers(unittest.TestCase):
    def catalog(self):
        return {"data":[{"id":MODEL,"pricing":{"prompt":"0","completion":"0"},"architecture":{"modality":"text->text"}},
           {"id":"supplier/paid","pricing":{"prompt":"0.1","completion":"0.1"}},
           {"id":"supplier/image:free","pricing":{"prompt":"0","completion":"0"},"architecture":{"modality":"image->text"}}]}
    def test_free_catalog(self): self.assertEqual(free_text_models(self.catalog()),[MODEL])
    def test_boolean_pricing_rejected(self):
        for field in ("prompt", "completion"):
            for value in (False, True):
                with self.subTest(field=field, value=value):
                    catalog = self.catalog()
                    catalog["data"][0]["pricing"][field] = value
                    self.assertNotIn(MODEL, free_text_models(catalog))
    def test_numeric_zero_pricing_accepted(self):
        for value in ("0", 0, 0.0):
            with self.subTest(value=value):
                catalog = self.catalog()
                catalog["data"][0]["pricing"] = {"prompt": value, "completion": value}
                self.assertEqual(free_text_models(catalog), [MODEL])
    def test_paid_excluded(self): self.assertNotIn("supplier/paid",free_text_models(self.catalog()))
    def test_image_excluded(self): self.assertNotIn("supplier/image:free",free_text_models(self.catalog()))
    def test_catalog_invalid(self):
        with self.assertRaises(ResearchError): free_text_models({})
    def test_ten_seats(self): self.assertEqual(len(roster([])),10)
    def test_pending_not_active(self): self.assertEqual(research_report([MODEL])["active_verified"],0)
    def test_duplicate_rejected(self):
        with self.assertRaises(ResearchError): roster([MODEL,MODEL])
    def test_paid_call_refused(self):
        with self.assertRaises(ResearchError): call_free_model("paid/model","prompt","key")
    def test_no_key_refused(self):
        with self.assertRaises(ResearchError): call_free_model(MODEL,"prompt","")
    def test_actual_response_record(self):
        def reply(req,timeout):
            self.assertEqual(req.full_url,"https://openrouter.ai/api/v1/chat/completions")
            return b'{"model":"supplier/alpha:free","choices":[{"message":{"content":"Review completed"}}]}'
        self.assertEqual(call_free_model(MODEL,"prompt","not-real-key",opener=reply),"Review completed")
        r=research_report([MODEL],key="not-real-key",enabled=True,opener=reply)
        self.assertEqual(r["active_verified"],0)
        self.assertEqual(r["members"][0]["status"],"synthetic_response")
    def test_model_mismatch_refused(self):
        with self.assertRaises(ResearchError):
            call_free_model(MODEL,"prompt","key",opener=lambda req,timeout:b'{"model":"other","choices":[{"message":{"content":"x"}}]}')
    def test_empty_answer_refused(self):
        with self.assertRaises(ResearchError):
            call_free_model(MODEL,"prompt","key",opener=lambda req,timeout:b'{"choices":[{"message":{"content":""}}]}')
    def test_missing_model_identity_refused(self):
        import json
        for identity in (None, "", 123, [], {}):
            with self.subTest(identity=identity):
                payload={"choices":[{"message":{"content":"Review"}}]}
                if identity is not None: payload["model"]=identity
                opener=lambda req,timeout:json.dumps(payload).encode()
                with self.assertRaises(ResearchError):
                    call_free_model(MODEL,"prompt","fake",opener=opener)
                self.assertEqual(research_report([MODEL],key="fake",enabled=True,opener=opener)["active_verified"],0)
    def test_full_response_hash_preserves_legacy_limit(self):
        import hashlib
        import json
        from mx.free_researchers import MAX_RETURN
        prefix = "a" * MAX_RETURN
        hashes = []
        for suffix in ("ب", "ت"):
            content = prefix + suffix
            def reply(req, timeout):
                return json.dumps({"model": MODEL, "choices": [
                    {"message": {"content": content}}]}).encode("utf-8")
            self.assertEqual(call_free_model(MODEL, "prompt", "fake", opener=reply), prefix)
            member = research_report([MODEL], key="fake", enabled=True, opener=reply)["members"][0]
            self.assertEqual(member["excerpt"], prefix[:250])
            self.assertEqual(member["response_sha256"], hashlib.sha256(content.encode("utf-8")).hexdigest())
            hashes.append(member["response_sha256"])
        self.assertNotEqual(*hashes)
    def test_malformed_architecture_rejected(self):
        for value in (None, [], "text->text", {}, {"modality": None}, {"modality": ["text->text"]}):
            with self.subTest(value=value):
                catalog = self.catalog()
                catalog["data"][0]["architecture"] = value
                self.assertNotIn(MODEL, free_text_models(catalog))
        catalog = self.catalog()
        del catalog["data"][0]["architecture"]
        self.assertNotIn(MODEL, free_text_models(catalog))

    def test_exact_text_modality_required(self):
        for value in ("notext->notext", "text->image", "text->text ", "text+image->text"):
            with self.subTest(value=value):
                catalog = self.catalog()
                catalog["data"][0]["architecture"]["modality"] = value
                self.assertNotIn(MODEL, free_text_models(catalog))
        self.assertEqual(free_text_models(self.catalog()), [MODEL])
    def test_non_boolean_authorization(self):
        from unittest.mock import Mock, patch
        for value in (False, None, 0, 1, "false", "true", [], [True], {}):
            with self.subTest(value=value):
                opener = Mock(side_effect=AssertionError("network forbidden"))
                with patch("mx.free_researchers.urlopen", side_effect=AssertionError("network forbidden")) as network:
                    report = research_report([MODEL], key="fake", enabled=value, opener=opener)
                    opener.assert_not_called()
                    network.assert_not_called()
                self.assertEqual(report["active_verified"], 0)
                self.assertEqual(report["members"][0]["status"], "candidate_not_activated")

    def test_candidate_count_bounds(self):
        for count in (-1, 11, True, False, None, 1.0, "1"):
            with self.subTest(count=count):
                with self.assertRaisesRegex(ResearchError, "invalid_candidate_count"):
                    free_text_models(self.catalog(), count=count)
        self.assertEqual(free_text_models(self.catalog(), count=0), [])
        self.assertEqual(free_text_models(self.catalog(), count=10), [MODEL])

    def test_roster_overflow_fails_before_inference(self):
        from unittest.mock import Mock, patch
        candidates = [f"supplier/model{i}:free" for i in range(11)]
        self.assertEqual(len(roster(candidates[:10])), 10)
        with self.assertRaisesRegex(ResearchError, "candidate_overflow"):
            roster(candidates)
        opener = Mock(side_effect=AssertionError("network forbidden"))
        with patch("mx.free_researchers.urlopen", side_effect=AssertionError("network forbidden")) as network:
            with self.assertRaisesRegex(ResearchError, "candidate_overflow"):
                research_report(candidates, key="fake", enabled=True, opener=opener)
            opener.assert_not_called()
            network.assert_not_called()

    def test_duplicate_catalog_ids_fail_closed(self):
        import copy
        for pricing in ({"prompt": "1", "completion": "0"}, None, {"prompt": "0", "completion": "0"}):
            for reverse in (False, True):
                with self.subTest(pricing=pricing, reverse=reverse):
                    catalog = self.catalog()
                    duplicate = copy.deepcopy(catalog["data"][0])
                    duplicate["pricing"] = pricing
                    catalog["data"].append(duplicate)
                    if reverse:
                        catalog["data"].reverse()
                    self.assertNotIn(MODEL, free_text_models(catalog))

    def test_live_inference_fails_closed(self):
        from unittest.mock import patch
        with patch("mx.free_researchers.urlopen", side_effect=AssertionError("network forbidden")) as network:
            with self.assertRaisesRegex(ResearchError, "live_inference_disabled"):
                call_free_model(MODEL, "prompt", "fake")
            report = research_report([MODEL], key="fake", enabled=True)
            self.assertEqual(report["members"][0]["reason"], "live_inference_disabled")
            self.assertEqual(report["active_verified"], 0)
            network.assert_not_called()

if __name__=="__main__":unittest.main()
