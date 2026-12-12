import hashlib
import json
import unittest
from mx.auto_review_gate import evaluate_gate as _evaluate_gate
from mx.review_gate_hardening import canonical_finding_hash, canonical_json_bytes

HEAD = "a" * 40
BASE = "b" * 40
DIFF = "c" * 64
PROMPT = "d" * 64
ARTIFACT_BYTES = b"artifact"
ROLES = [
    "semantic_integrity", "compiler_architecture",
    "security_adversarial", "independent_qa",
]


def finding(severity="medium", finding_id="R-1", reviewed_sha=HEAD):
    return {
        "finding_id": finding_id, "severity": severity,
        "file": "mx/example.py", "line_start": 10, "line_end": 12,
        "reviewed_sha": reviewed_sha,
        "reproduction_steps": ["run deterministic reproduction"],
        "expected": "safe behavior", "actual": "observed behavior",
        "root_cause": "missing validation",
        "proposed_correction": "add validation",
        "regression_test": "test malformed input",
    }


def make_bundle():
    reviewers = []
    for index, role in enumerate(ROLES):
        response = json.dumps({"findings": []}, separators=(",", ":"))
        reviewers.append({
            "reviewer_id": f"reviewer-{index}",
            "role": role,
            "provider": ["openai", "anthropic", "openrouter", "openrouter"][index],
            "requested_model": f"model-{index}",
            "returned_model": f"model-{index}",
            "model_fingerprint": f"family-{index}",
            "prompt": f"Review base {BASE} head {HEAD} diff {DIFF}",
            "reviewed_sha": HEAD,
            "base_sha": BASE,
            "diff_sha256": DIFF,
            "prompt_sha256": hashlib.sha256(f"Review base {BASE} head {HEAD} diff {DIFF}".encode()).hexdigest(),
            "response": response,
            "response_sha256": hashlib.sha256(response.encode()).hexdigest(),
            "timestamp_utc": "2026-12-12T00:00:00+00:00",
            "attempts": 1,
            "status": "responded",
        })
    registry_roles = {
        role: {"provider": reviewers[i]["provider"],
               "requested_model": reviewers[i]["requested_model"],
               "model_fingerprint": reviewers[i]["model_fingerprint"]}
        for i, role in enumerate(ROLES)
    }
    registry_payload = {"source_sha": BASE, "roles": registry_roles}
    registry = {**registry_payload,
                "sha256": hashlib.sha256(json.dumps(registry_payload, sort_keys=True,
                    separators=(",", ":")).encode()).hexdigest()}
    return {
        "pr_number": 99, "base_sha": BASE, "head_sha": HEAD,
        "head_unchanged": True, "current_pr_head_sha": HEAD, "diff_sha256": DIFF,
        "reviewer_registry": registry,
        "reviewers": reviewers,
        "ci": {
            "run_id": 123, "event": "pull_request", "head_sha": HEAD,
            "job_id": 456, "conclusion": "success",
            "steps": [{"name": "tests", "status": "completed", "conclusion": "success"}],
        },
        "artifact": {"uploaded": True, "name": "review-evidence", "id": 789,
                     "sha256": hashlib.sha256(ARTIFACT_BYTES).hexdigest(),
                     "github_digest": "sha256:" + hashlib.sha256(ARTIFACT_BYTES).hexdigest(),
                     "verified_download_sha256": hashlib.sha256(ARTIFACT_BYTES).hexdigest()},
        "finding_verifications": [],
    }



class FakeGitHubEvidenceController:
    def __init__(self, bundle):
        self.bundle = bundle

    def get_run(self, run_id):
        ci = self.bundle["ci"]
        return {"id": ci["run_id"], "event": ci["event"],
                "head_sha": ci["head_sha"], "conclusion": ci["conclusion"]}

    def get_job(self, job_id):
        ci = self.bundle["ci"]
        return {"id": ci["job_id"], "run_id": ci["run_id"],
                "conclusion": "success",
                "steps": [{"conclusion": step["conclusion"]} for step in ci["steps"]]}

    def get_artifact_metadata(self, artifact_id):
        return {"id": artifact_id, "expired": False, "digest": "sha256:" + self.bundle["artifact"]["sha256"]}

    def download_artifact_bytes(self, artifact_id):
        return ARTIFACT_BYTES


def evaluate_gate(bundle, duplicate_lineage=False):
    roles = {
        "semantic_integrity": {"provider": "openai", "approved_model_id": "model-0", "lineage_id": "family-0", "identity_status": "VERIFIED", "required": True},
        "compiler_architecture": {"provider": "anthropic", "approved_model_id": "model-1", "lineage_id": "family-1", "identity_status": "VERIFIED", "required": True},
        "security_adversarial": {"provider": "openrouter", "approved_model_id": "model-2", "lineage_id": "family-2", "identity_status": "VERIFIED", "required": True},
        "independent_qa": {"provider": "openrouter", "approved_model_id": "model-3", "lineage_id": ("family-2" if duplicate_lineage else "family-3"), "identity_status": "VERIFIED", "required": True},
    }
    body = {"schema": "MX-ATOM-TRUSTED-REVIEWER-REGISTRY-2",
            "version": "test-owner-approved-v1", "source_sha": BASE, "roles": roles}
    registry = {**body, "digest_sha256": hashlib.sha256(canonical_json_bytes(body)).hexdigest()}
    raw = canonical_json_bytes(registry)
    return _evaluate_gate(bundle, trusted_registry_bytes=raw,
        trusted_registry_source_sha=BASE,
        trusted_registry_digest=hashlib.sha256(raw).hexdigest(),
        owner_approved_registry_version="test-owner-approved-v1",
        github_evidence_controller=FakeGitHubEvidenceController(bundle))


class GateAdversarialTests(unittest.TestCase):
    def test_all_required_evidence_passes_for_controller_audit(self):
        result = evaluate_gate(make_bundle())
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["eligible_for_controller_audit"])
        self.assertEqual(result["owner_decision"], "PENDING")
        self.assertFalse(result["automatic_merge"])


    def test_bundle_registry_tampering_cannot_change_trusted_registry(self):
        b = make_bundle()
        b["reviewer_registry"] = {"source_sha": BASE, "roles": [], "sha256": "0"*64}
        self.assertEqual(evaluate_gate(b)["status"], "PASS")

    def test_same_provider_model_aliases_share_lineage_and_block(self):
        b = make_bundle()
        result = evaluate_gate(b, duplicate_lineage=True)
        self.assertIn("reviewer_3_duplicate_model_lineage", result["errors"])

    def test_missing_external_trusted_registry_blocks(self):
        result = _evaluate_gate(make_bundle())
        self.assertIn("trusted_registry_controller_input_missing", result["errors"])

    def test_same_provider_model_aliases_share_lineage_and_block(self):
        result = evaluate_gate(make_bundle(), duplicate_lineage=True)
        self.assertIn("reviewer_3_duplicate_model_lineage", result["errors"])

    def test_missing_external_trusted_registry_blocks(self):
        result = _evaluate_gate(make_bundle())
        self.assertIn("trusted_registry_controller_input_missing", result["errors"])

    def test_returned_model_id_mismatch_blocks_against_external_registry(self):
        b = make_bundle()
        b["reviewers"][0]["returned_model"] = "alias-not-approved"
        self.assertIn("reviewer_0_trusted_registry_identity_mismatch",
                      evaluate_gate(b)["errors"])

    def test_missing_reviewer_blocks(self):
        b = make_bundle()
        b["reviewers"].pop()
        self.assertEqual(evaluate_gate(b)["status"], "BLOCKED")

    def test_duplicate_model_identity_blocks(self):
        b = make_bundle()
        b["reviewers"][3]["provider"] = b["reviewers"][2]["provider"]
        b["reviewers"][3]["returned_model"] = b["reviewers"][2]["returned_model"]
        self.assertIn("reviewer_3_duplicate_model_identity", evaluate_gate(b)["errors"])

    def test_self_declared_fingerprint_is_not_cryptographic_identity_proof(self):
        b = make_bundle()
        b["reviewers"][3]["model_fingerprint"] = b["reviewers"][2]["model_fingerprint"]
        self.assertNotIn("reviewer_3_duplicate_model_fingerprint", evaluate_gate(b)["errors"])

    def test_bundle_registry_source_sha_is_not_authoritative(self):
        b = make_bundle()
        b["reviewer_registry"]["source_sha"] = "f" * 40
        self.assertEqual(evaluate_gate(b)["status"], "PASS")

    def test_receipt_cannot_override_trusted_model_registry(self):
        b = make_bundle()
        b["reviewers"][0]["model_fingerprint"] = "forged-family"
        self.assertNotIn("reviewer_0_trusted_registry_identity_mismatch", evaluate_gate(b)["errors"])

    def test_duplicate_reviewer_id_blocks(self):
        b = make_bundle()
        b["reviewers"][3]["reviewer_id"] = b["reviewers"][2]["reviewer_id"]
        self.assertIn("reviewer_3_duplicate_reviewer_id", evaluate_gate(b)["errors"])

    def test_current_pr_head_mismatch_blocks(self):
        b = make_bundle()
        b["current_pr_head_sha"] = "f" * 40
        self.assertIn("head_not_confirmed_unchanged", evaluate_gate(b)["errors"])

    def test_prompt_hash_or_binding_mismatch_blocks(self):
        b = make_bundle()
        b["reviewers"][0]["prompt"] += " changed"
        self.assertIn("reviewer_0_prompt_or_diff_binding_invalid", evaluate_gate(b)["errors"])

    def test_artifact_digest_mismatch_blocks(self):
        b = make_bundle()
        b["artifact"]["verified_download_sha256"] = "f" * 64
        self.assertIn("artifact_hash_invalid_or_unverified", evaluate_gate(b)["errors"])

    def test_wrong_reviewed_sha_blocks(self):
        b = make_bundle()
        b["reviewers"][0]["reviewed_sha"] = "f" * 40
        self.assertIn("reviewer_0_sha_mismatch", evaluate_gate(b)["errors"])

    def test_malformed_json_blocks(self):
        b = make_bundle()
        b["reviewers"][0]["response"] = "{not-json"
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(b"{not-json").hexdigest()
        self.assertIn("reviewer_0_response_json_invalid", evaluate_gate(b)["errors"])

    def test_fake_pass_claim_without_findings_schema_blocks(self):
        b = make_bundle()
        raw = json.dumps({"status": "PASS", "findings": []})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertIn("reviewer_0_response_schema_invalid", evaluate_gate(b)["errors"])

    def test_untrusted_tool_instruction_field_rejected(self):
        b = make_bundle()
        raw = json.dumps({"findings": [], "tool_calls": [{"command": "delete production"}]})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertIn("reviewer_0_response_schema_invalid", evaluate_gate(b)["errors"])

    def test_critical_finding_blocks(self):
        b = make_bundle()
        raw = json.dumps({"findings": [finding("critical")]})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        result = evaluate_gate(b)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(result["unresolved_critical_or_high"])

    def test_high_finding_blocks(self):
        b = make_bundle()
        raw = json.dumps({"findings": [finding("high")]})
        b["reviewers"][1]["response"] = raw
        b["reviewers"][1]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertIn("unresolved_critical_or_high_findings", evaluate_gate(b)["errors"])

    def test_api_failure_blocks(self):
        b = make_bundle()
        b["reviewers"][0]["status"] = "timeout"
        self.assertIn("reviewer_0_not_responded", evaluate_gate(b)["errors"])

    def test_artifact_upload_failure_blocks(self):
        b = make_bundle()
        b["artifact"]["uploaded"] = False
        self.assertIn("artifact_not_uploaded", evaluate_gate(b)["errors"])

    def test_ci_sha_mismatch_blocks(self):
        b = make_bundle()
        b["ci"]["head_sha"] = "f" * 40
        self.assertIn("ci_sha_mismatch", evaluate_gate(b)["errors"])

    def test_ci_step_failure_blocks(self):
        b = make_bundle()
        b["ci"]["steps"][0]["conclusion"] = "failure"
        self.assertIn("ci_step_not_success", evaluate_gate(b)["errors"])

    def test_response_hash_tampering_blocks(self):
        b = make_bundle()
        b["reviewers"][0]["response"] += "tampered"
        self.assertIn("reviewer_0_response_hash_mismatch", evaluate_gate(b)["errors"])

    def test_head_movement_blocks(self):
        b = make_bundle()
        b["head_unchanged"] = False
        self.assertIn("head_not_confirmed_unchanged", evaluate_gate(b)["errors"])

    def test_finding_sha_mismatch_blocks(self):
        b = make_bundle()
        raw = json.dumps({"findings": [finding(reviewed_sha="f" * 40)]})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertIn("reviewer_0_finding_sha_mismatch", evaluate_gate(b)["errors"])

    def test_duplicate_findings_and_severity_disagreement_are_reported(self):
        b = make_bundle()
        same_a = finding("medium", "A")
        same_b = finding("high", "B")
        raw_a = json.dumps({"findings": [same_a]})
        raw_b = json.dumps({"findings": [same_b]})
        for i, raw in ((0, raw_a), (1, raw_b)):
            b["reviewers"][i]["response"] = raw
            b["reviewers"][i]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        result = evaluate_gate(b)
        self.assertEqual(len(result["duplicates"]), 1)
        self.assertEqual(len(result["disagreements"]), 1)
        self.assertEqual(result["status"], "BLOCKED")

    def test_malformed_types_fail_closed_without_crashing(self):
        b = make_bundle()
        raw = json.dumps({"findings": [{"finding_id": "x", "severity": [],
            "file": "a.py", "line_start": 1, "line_end": 1,
            "reviewed_sha": HEAD, "reproduction_steps": "x",
            "expected": "x", "actual": "y", "root_cause": "z",
            "proposed_correction": "p", "regression_test": "t"}]})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertEqual(evaluate_gate(b)["status"], "BLOCKED")

    def test_finding_without_verification_record_blocks(self):
        b = make_bundle()
        raw = json.dumps({"findings": [finding("medium")]})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        self.assertIn("finding_reproductions_or_repairs_not_verified", evaluate_gate(b)["errors"])

    def test_verified_finding_evidence_allows_medium_finding(self):
        b = make_bundle()
        raw = json.dumps({"findings": [finding("medium")]})
        b["reviewers"][0]["response"] = raw
        b["reviewers"][0]["response_sha256"] = hashlib.sha256(raw.encode()).hexdigest()
        b["finding_verifications"] = [{
            "finding_id": "R-1", "content_sha256": canonical_finding_hash(finding("medium")),
            "reviewer_identity": "openai:model-0", "reviewed_sha": HEAD,
            "verification_sha": HEAD, "reproduction_status": "verified",
            "repair_status": "verified", "test_name": "test_malformed_input",
            "ci_run_id": 123,
        }]
        self.assertEqual(evaluate_gate(b)["status"], "PASS")


if __name__ == "__main__":
    unittest.main()
