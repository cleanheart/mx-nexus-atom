import unittest
import json
import os
import tempfile
from unittest.mock import patch
from pathlib import Path
from jsonschema import Draft202012Validator

from mx.independent_agents import (
    MISSION_ID, SEATS, ProviderError, build_prompt, collect_review_context,
    redact_review_excerpt, run_five_specialists, _validate_specialist_configuration,
)

BASE = "a" * 40
BRIEF = "Review workflow hardening, five specialist model sessions, and CleanHeart gates."
PREFIX = "বিসমিল্লাহ"
MODELS = {
    "OPENROUTER_MODEL_ARABIC": "google/gemma-4-26b-a4b-it:free",
    "OPENROUTER_MODEL_COMPILER": "recursive/flint-v1.1:free",
    "OPENROUTER_MODEL_MATH": "google/gemma-4-31b-it:free",
    "OPENROUTER_MODEL_SECURITY": "particle-ai/particle-1:free",
    "OPENROUTER_MODEL_SKEPTIC": "meta/muse-ember-1.1:free",
}

def credentials():
    return {"openrouter": {"api_key": "test-openrouter-key", "models": MODELS.copy()}}

class IndependentAgentTests(unittest.TestCase):
    def test_review_context_hashes_actual_repository_files(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "mx" / "native.py"
            target.parent.mkdir(parents=True)
            target.write_text("source_for_review = True\n", encoding="utf-8")
            context, manifest = collect_review_context(Path(directory))
            native = next(x for x in manifest if x["path"] == "mx/native.py")
            self.assertEqual(native["status"], "INCLUDED")
            self.assertEqual(len(native["sha256"]), 64)
            self.assertIn("source_for_review", context)

    def test_review_excerpt_redacts_common_credentials(self):
        raw = 'OPENROUTER_API_KEY = "sk-or-v1-abcdefghijklmnopqrstuvwxyz123456"'
        redacted = redact_review_excerpt(raw)
        self.assertNotIn("sk-or-v1-", redacted)
        self.assertIn("[REDACTED", redacted)
        user_id_redacted = redact_review_excerpt('{"user_id":"user_private_identifier"}')
        self.assertNotIn("user_private_identifier", user_id_redacted)

    def test_five_specialist_configuration_accepts_existing_single_gateway(self):
        with patch.dict(os.environ, MODELS):
            _validate_specialist_configuration()

    def test_specialist_configuration_rejects_paid_model_routes(self):
        paid = MODELS.copy()
        paid["OPENROUTER_MODEL_ARABIC"] = "vendor/model:paid"
        with patch.dict(os.environ, paid):
            with self.assertRaisesRegex(ValueError, "Paid or unverified"):
                _validate_specialist_configuration()

    def test_exactly_five_distinct_model_sessions_use_one_gateway(self):
        self.assertEqual(len(SEATS), 5)
        self.assertEqual(len({s["agent_id"] for s in SEATS}), 5)
        self.assertEqual({s["provider"] for s in SEATS}, {"openrouter"})
        self.assertEqual(len({s["model_env"] for s in SEATS}), 5)
        self.assertEqual(len(set(MODELS.values())), 5)

    def test_all_seats_receive_same_mission_and_admission_policy(self):
        for seat in SEATS:
            prompt = build_prompt(MISSION_ID, BASE, BRIEF, seat)
            self.assertIn(f"Mission ID: {MISSION_ID}", prompt)
            self.assertIn(f"Pinned repository commit: {BASE}", prompt)
            self.assertIn("Evidence policy:", prompt)
            self.assertIn("বিসমিল্লাহ", prompt)

    def test_five_model_callbacks_create_five_distinct_receipts(self):
        calls = []
        def model(prompt, key, requested_model):
            calls.append((prompt, key, requested_model))
            answer = PREFIX + "\n" + json.dumps({
                "findings": ["bounded review"], "counterexamples": ["edge case"],
                "evidence": ["mx/independent_agents.py:run_five_specialists"],
                "confidence": "MEDIUM", "risk_level": "LOW", "unresolved_questions": []
            })
            return answer, "openrouter-request-123", requested_model
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openrouter": model})
        self.assertEqual(len(calls), 5)
        self.assertEqual(result["actual_provider_calls"], 5)
        self.assertEqual(result["admitted_specialists"], 5)
        self.assertEqual(result["acceptance"], "PASS")
        self.assertFalse(result["policy"]["five_independent_vendors"])
        self.assertTrue(all(x["provider"] == "openrouter" for x in result["receipts"]))
        self.assertEqual({x["model"] for x in result["receipts"]}, set(MODELS.values()))
        self.assertEqual(len({x["independent_session_id"] for x in result["receipts"]}), 5)
        self.assertTrue(all(x["status"] == "COMPLETED" for x in result["receipts"]))
        self.assertTrue(all(x["bismillah_admission"] == "PASS" for x in result["receipts"]))
        self.assertTrue(all(x["provider_request_id"] == "openrouter-request-123" for x in result["receipts"]))
        self.assertTrue(all(len(x["input_sha256"]) == 64 and len(x["output_sha256"]) == 64 for x in result["receipts"]))
        self.assertTrue(result["policy"]["provider_sessions_via_single_gateway"])
        self.assertFalse(result["policy"]["five_independent_vendors"])

    def test_five_specialists_can_be_accepted_through_one_gateway(self):
        def model(prompt, key, requested_model):
            answer = PREFIX + "\n" + json.dumps({
                "findings": ["reviewed"], "counterexamples": [],
                "evidence": ["mx/independent_agents.py:run_five_specialists"],
                "confidence": "MEDIUM", "risk_level": "LOW", "unresolved_questions": []
            })
            return answer, "shared-gateway-request", requested_model
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:vendor-gate", {"openrouter": model})
        self.assertEqual(result["admitted_specialists"], 5)
        self.assertEqual(result["acceptance"], "PASS")
        self.assertFalse(result["policy"]["five_independent_vendors"])
        self.assertTrue(result["policy"]["independent_sessions"])

    def test_completed_and_not_run_receipts_match_v04_schema(self):
        schema_path = Path(__file__).resolve().parents[1] / "research" / "cleanheart" / "independent-agent-run.schema.v0.4.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        def admitted(prompt, key, requested_model):
            return PREFIX + "\n" + json.dumps({
                "findings": ["reviewed"], "counterexamples": [],
                "evidence": ["tests/test_independent_agents.py:test_completed_and_not_run_receipts_match_v04_schema"],
                "confidence": "MEDIUM", "risk_level": "LOW", "unresolved_questions": []
            }), "request-456", requested_model
        complete = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openrouter": admitted})
        Draft202012Validator(schema).validate(complete)
        not_run = run_five_specialists(MISSION_ID, BASE, BRIEF, {},
            "github-actions:12346", {})
        Draft202012Validator(schema).validate(not_run)

    def test_missing_openrouter_credentials_are_not_run(self):
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, {},
            "github-actions:12345", {})
        self.assertEqual(result["actual_provider_calls"], 0)
        self.assertEqual(result["admitted_specialists"], 0)
        self.assertEqual(result["acceptance"], "BLOCKED")
        self.assertTrue(all(x["status"] == "NOT_RUN" for x in result["receipts"]))

    def test_invalid_json_retries_next_model_before_disqualification(self):
        fallback_env = {
            seat["model_env"] + "_FALLBACKS": "fallback/recovery-model"
            for seat in SEATS
        }
        def model(prompt, key, requested_model):
            if requested_model != "fallback/recovery-model":
                return PREFIX + "\nThis is not JSON.", "request-invalid", requested_model
            answer = PREFIX + "\n" + json.dumps({
                "findings": ["fallback review completed"],
                "counterexamples": [],
                "evidence": ["mx/independent_agents.py:run_five_specialists"],
                "confidence": "MEDIUM",
                "risk_level": "LOW",
                "unresolved_questions": [],
            })
            return answer, "request-fallback-valid", requested_model

        with patch.dict(os.environ, fallback_env):
            result = run_five_specialists(
                MISSION_ID, BASE, BRIEF, credentials(),
                "github-actions:json-retry", {"openrouter": model},
            )
        self.assertEqual(result["actual_provider_calls"], 10)
        self.assertEqual(result["admitted_specialists"], 5)
        self.assertEqual(result["acceptance"], "PASS")
        for receipt in result["receipts"]:
            self.assertEqual(receipt["status"], "COMPLETED")
            self.assertEqual([attempt["status"] for attempt in receipt["attempts"]], ["FAILED", "SUCCESS"])
            self.assertEqual(receipt["model"], "fallback/recovery-model")

    def test_valid_fallback_cannot_repair_first_response_admission_failure(self):
        fallback_env = {
            seat["model_env"] + "_FALLBACKS": "fallback/recovery-model"
            for seat in SEATS
        }
        def model(prompt, key, requested_model):
            if requested_model != "fallback/recovery-model":
                return "Hello", "request-no-bismillah", requested_model
            answer = PREFIX + "\n" + json.dumps({
                "findings": ["fallback review completed"],
                "counterexamples": [],
                "evidence": ["mx/independent_agents.py:run_five_specialists"],
                "confidence": "MEDIUM",
                "risk_level": "LOW",
                "unresolved_questions": [],
            })
            return answer, "request-fallback-valid", requested_model

        with patch.dict(os.environ, fallback_env):
            result = run_five_specialists(
                MISSION_ID, BASE, BRIEF, credentials(),
                "github-actions:first-prefix-gate", {"openrouter": model},
            )
        self.assertEqual(result["actual_provider_calls"], 10)
        self.assertEqual(result["admitted_specialists"], 0)
        for receipt in result["receipts"]:
            self.assertEqual(receipt["status"], "DISQUALIFIED")
            self.assertEqual(receipt["bismillah_admission"], "FAIL")
            self.assertEqual(receipt["first_response_prefix"], "Hello")

    def test_bismillah_without_valid_json_is_disqualified(self):
        def model(prompt, key, requested_model):
            return PREFIX + "\nFindings\n- prose is not JSON", "request-invalid-json", requested_model
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12347", {"openrouter": model})
        self.assertEqual(result["admitted_specialists"], 0)
        self.assertTrue(all(x["status"] == "DISQUALIFIED" for x in result["receipts"]))
        self.assertTrue(all("valid JSON" in x["unresolved_questions"][0] for x in result["receipts"]))

    def test_unverifiable_evidence_path_is_disqualified(self):
        def model(prompt, key, requested_model):
            answer = PREFIX + "\n" + json.dumps({
                "findings": ["claimed finding"], "counterexamples": [],
                "evidence": ["made-up/private-source.py:99"],
                "confidence": "HIGH", "risk_level": "LOW", "unresolved_questions": []
            })
            return answer, "request-fake-evidence", requested_model
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12348", {"openrouter": model})
        self.assertEqual(result["admitted_specialists"], 0)
        self.assertTrue(all(x["status"] == "DISQUALIFIED" for x in result["receipts"]))
        self.assertTrue(all("pinned review snapshot" in x["unresolved_questions"][0] for x in result["receipts"]))

    def test_wrong_first_prefix_disqualifies_seat(self):
        def model(prompt, key, requested_model):
            return "Hello, review follows.", "request-1", requested_model
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openrouter": model})
        self.assertEqual(result["actual_provider_calls"], 15)
        self.assertEqual(result["admitted_specialists"], 0)
        self.assertTrue(all(x["status"] == "DISQUALIFIED" for x in result["receipts"]))
        self.assertTrue(all(x["bismillah_admission"] == "FAIL" for x in result["receipts"]))

    def test_provider_errors_are_failed_and_attempts_are_counted(self):
        def model(prompt, key, requested_model):
            raise ProviderError("OpenRouter connection failed")
        result = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openrouter": model})
        self.assertEqual(result["actual_provider_calls"], 15)
        self.assertTrue(all(x["status"] == "FAILED" for x in result["receipts"]))
        self.assertTrue(all(len(x["attempts"]) == 3 for x in result["receipts"]))
        self.assertTrue(all(x["output_sha256"] is None for x in result["receipts"]))

    def test_invalid_mission_and_sha_rejected(self):
        with self.assertRaises(ValueError):
            run_five_specialists("WRONG", BASE, BRIEF, credentials(), "run", {})
        with self.assertRaises(ValueError):
            run_five_specialists(MISSION_ID, "bad", BRIEF, credentials(), "run", {})

    def test_no_run_id_rejected(self):
        with self.assertRaises(ValueError):
            run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(), "", {})

if __name__ == "__main__":
    unittest.main()
