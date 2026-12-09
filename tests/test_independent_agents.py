import unittest
import json
import tempfile
from pathlib import Path
from jsonschema import Draft202012Validator

from mx.independent_agents import (
    MISSION_ID, SEATS, ProviderError, build_prompt, collect_review_context, run_five_specialists,
)

BASE = "a" * 40
BRIEF = "Review workflow hardening, five specialist execution, and CleanHeart gates."
PREFIX = "বিসমিল্লাহ"

def credentials():
    return {
        "openai": {"api_key": "test-openai-key", "model": "test-openai-model"},
        "anthropic": {"api_key": "test-anthropic-key", "model": "test-anthropic-model"},
        "gemini": {"api_key": "test-gemini-key", "model": "test-gemini-model"},
    }

class IndependentAgentTests(unittest.TestCase):
    def test_review_context_hashes_actual_repository_files(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "mx" / "native.py"
            target.parent.mkdir(parents=True)
            target.write_text("source_for_review = True\\n", encoding="utf-8")
            context, manifest = collect_review_context(Path(directory))
            native = next(x for x in manifest if x["path"] == "mx/native.py")
            self.assertEqual(native["status"], "INCLUDED")
            self.assertEqual(len(native["sha256"]), 64)
            self.assertIn("source_for_review", context)

    def test_exactly_five_specialist_seats(self):
        self.assertEqual(len(SEATS), 5)
        self.assertEqual(len({s["agent_id"] for s in SEATS}), 5)
        self.assertEqual({s["provider"] for s in SEATS}, {"openai", "anthropic", "gemini"})

    def test_all_seats_receive_same_mission_and_admission_policy(self):
        prompts = []
        for seat in SEATS:
            prompt = build_prompt(MISSION_ID, BASE, BRIEF, seat)
            prompts.append(prompt)
            self.assertIn(f"Mission ID: {MISSION_ID}", prompt)
            self.assertIn(f"Pinned repository commit: {BASE}", prompt)
            self.assertIn("Evidence policy:", prompt)
            self.assertIn("বিসমিল্লাহ", prompt)
        self.assertEqual(len(prompts), 5)

    def test_five_real_provider_callbacks_create_five_receipts(self):
        calls = []
        def provider(prompt, key, model):
            calls.append((prompt, key, model))
            return PREFIX + "\nFindings\n- bounded review\nCounterexamples\n- edge case\nEvidence Needed\n- source line", "provider-request-123"
        r = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openai": provider, "anthropic": provider, "gemini": provider})
        self.assertEqual(len(calls), 5)
        self.assertEqual(r["actual_provider_calls"], 5)
        self.assertEqual(r["admitted_specialists"], 5)
        self.assertEqual(r["acceptance"], "PASS")
        self.assertTrue(all(x["status"] == "COMPLETED" for x in r["receipts"]))
        self.assertTrue(all(x["bismillah_admission"] == "PASS" for x in r["receipts"]))
        self.assertTrue(all(x["provider_request_id"] == "provider-request-123" for x in r["receipts"]))
        self.assertTrue(all(x["findings"] == ["- bounded review"] for x in r["receipts"]))
        self.assertTrue(all(x["counterexamples"] == ["- edge case"] for x in r["receipts"]))
        self.assertTrue(all(len(x["input_sha256"]) == 64 and len(x["output_sha256"]) == 64 for x in r["receipts"]))

    def test_completed_and_not_run_receipts_match_strict_schema(self):
        schema_path = Path(__file__).resolve().parents[1] / "research" / "cleanheart" / "independent-agent-run.schema.v0.2.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        def admitted(prompt, key, model):
            return PREFIX + "\\nFindings\\n- reviewed\\nCounterexamples\\n- none found", "provider-request-456"
        complete = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openai": admitted, "anthropic": admitted, "gemini": admitted})
        Draft202012Validator(schema).validate(complete)
        not_run = run_five_specialists(MISSION_ID, BASE, BRIEF, {},
            "github-actions:12346", {})
        Draft202012Validator(schema).validate(not_run)

    def test_missing_provider_credentials_are_not_run(self):
        r = run_five_specialists(MISSION_ID, BASE, BRIEF, {},
            "github-actions:12345", {})
        self.assertEqual(r["actual_provider_calls"], 0)
        self.assertEqual(r["admitted_specialists"], 0)
        self.assertEqual(r["acceptance"], "BLOCKED")
        self.assertTrue(all(x["status"] == "NOT_RUN" for x in r["receipts"]))

    def test_wrong_first_prefix_disqualifies_seat(self):
        def provider(prompt, key, model):
            return "Hello, review follows.", "request-1"
        r = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openai": provider, "anthropic": provider, "gemini": provider})
        self.assertEqual(r["actual_provider_calls"], 5)
        self.assertEqual(r["admitted_specialists"], 0)
        self.assertTrue(all(x["status"] == "DISQUALIFIED" for x in r["receipts"]))
        self.assertTrue(all(x["bismillah_admission"] == "FAIL" for x in r["receipts"]))

    def test_provider_errors_are_failed_not_fake_receipts(self):
        def provider(prompt, key, model):
            raise ProviderError("Provider connection failed")
        r = run_five_specialists(MISSION_ID, BASE, BRIEF, credentials(),
            "github-actions:12345", {"openai": provider, "anthropic": provider, "gemini": provider})
        self.assertEqual(r["actual_provider_calls"], 0)
        self.assertTrue(all(x["status"] == "FAILED" for x in r["receipts"]))
        self.assertTrue(all(x["output_sha256"] is None for x in r["receipts"]))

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
