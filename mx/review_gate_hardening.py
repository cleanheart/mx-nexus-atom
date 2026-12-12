"""Strict, fail-closed primitives for MX-ATOM review-gate evidence.

This module validates evidence claims; only a Controller adapter may attest to
GitHub facts. Fingerprints are declared labels, never cryptographic lineage proof.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable

MAX_RESPONSE_BYTES = 256 * 1024
MAX_JSON_DEPTH = 32
REGISTRY_SCHEMA = "MX-ATOM-TRUSTED-REVIEWER-REGISTRY-2"
FINDING_CONTENT_FIELDS = (
    "severity", "file", "line_start", "line_end", "reviewed_sha",
    "reproduction_steps", "expected", "actual", "root_cause",
    "proposed_correction", "regression_test",
)

class EvidenceError(ValueError):
    pass


def _reject_constant(value: str):
    raise EvidenceError("non_finite_number")


def _pairs_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError("duplicate_json_key")
        result[key] = value
    return result


def _depth(value: Any, level: int = 0) -> int:
    if level > MAX_JSON_DEPTH:
        raise EvidenceError("json_nesting_limit")
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(key, str):
                raise EvidenceError("json_key_not_string")
            _depth(child, level + 1)
    elif isinstance(value, list):
        for child in value:
            _depth(child, level + 1)
    return level


def strict_json_loads(raw: str | bytes, *, max_bytes: int = MAX_RESPONSE_BYTES) -> Any:
    if isinstance(raw, bytes):
        if len(raw) > max_bytes:
            raise EvidenceError("response_too_large")
        try:
            raw = raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise EvidenceError("invalid_utf8") from exc
    elif isinstance(raw, str):
        try:
            encoded = raw.encode("utf-8", errors="strict")
        except UnicodeEncodeError as exc:
            raise EvidenceError("invalid_unicode") from exc
        if len(encoded) > max_bytes:
            raise EvidenceError("response_too_large")
    else:
        raise EvidenceError("response_type_invalid")
    try:
        value = json.loads(raw, object_pairs_hook=_pairs_no_duplicates,
                           parse_constant=_reject_constant)
    except EvidenceError:
        raise
    except (json.JSONDecodeError, TypeError, ValueError, RecursionError) as exc:
        raise EvidenceError("malformed_json") from exc
    _depth(value)
    return value


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def canonical_finding_hash(finding: dict) -> str:
    if not isinstance(finding, dict):
        raise EvidenceError("finding_not_object")
    payload = {key: finding.get(key) for key in FINDING_CONTENT_FIELDS}
    return sha256_bytes(canonical_json_bytes(payload))


def canonical_registry_from_legacy(legacy: dict, *, source_sha: str,
                                   owner_approved_version: str) -> dict:
    """Convert the repository's real roles-list format into canonical roles map.

    Runtime model variables are deliberately not resolved here. Such entries
    remain identity-unverified until an approved exact model and lineage exist.
    """
    if not isinstance(legacy, dict) or legacy.get("schema_version") != "MX-ATOM-AI-REVIEWER-REGISTRY-1":
        raise EvidenceError("legacy_registry_schema_invalid")
    if not isinstance(legacy.get("roles"), list):
        raise EvidenceError("legacy_registry_roles_not_list")
    roles = {}
    for row in legacy["roles"]:
        if not isinstance(row, dict):
            raise EvidenceError("legacy_registry_role_invalid")
        role = row.get("role")
        if not isinstance(role, str) or role in roles:
            raise EvidenceError("legacy_registry_duplicate_or_invalid_role")
        provider = row.get("preferred_provider")
        model = row.get("approved_model_id")
        lineage = row.get("lineage_id")
        # Do not promote preferred provider/runtime variables to trusted identity.
        verified = (isinstance(provider, str) and isinstance(model, str)
                    and isinstance(lineage, str) and bool(model.strip())
                    and bool(lineage.strip()))
        roles[role] = {
            "provider": provider if isinstance(provider, str) else None,
            "approved_model_id": model if verified else None,
            "lineage_id": lineage if verified else None,
            "identity_status": "VERIFIED" if verified else "IDENTITY_UNVERIFIED",
            "required": row.get("required") is True,
        }
    body = {
        "schema": REGISTRY_SCHEMA,
        "version": owner_approved_version,
        "source_sha": source_sha,
        "roles": roles,
    }
    return {**body, "digest_sha256": sha256_bytes(canonical_json_bytes(body))}


def verify_trusted_registry(*, base_sha: str, trusted_source_sha: str,
                            trusted_registry_bytes: bytes, expected_digest: str,
                            bundle_registry: Any = None,
                            owner_approved_version: str | None = None) -> dict:
    if base_sha != trusted_source_sha:
        raise EvidenceError("registry_base_sha_mismatch")
    actual = sha256_bytes(trusted_registry_bytes)
    if actual != expected_digest:
        raise EvidenceError("registry_digest_mismatch")
    registry = strict_json_loads(trusted_registry_bytes)
    if not isinstance(registry, dict) or registry.get("schema") != REGISTRY_SCHEMA:
        raise EvidenceError("trusted_registry_schema_invalid")
    if registry.get("source_sha") != trusted_source_sha:
        raise EvidenceError("registry_source_sha_mismatch")
    if registry.get("version") != owner_approved_version:
        raise EvidenceError("registry_owner_version_unapproved")
    required_roles = {
        "semantic_integrity", "compiler_architecture",
        "security_adversarial", "independent_qa",
    }
    roles = registry.get("roles")
    if not isinstance(roles, dict) or set(roles) != required_roles:
        raise EvidenceError("registry_roles_schema_invalid")
    required_role_fields = {
        "provider", "approved_model_id", "lineage_id",
        "identity_status", "required",
    }
    for role_name, role_data in roles.items():
        if not isinstance(role_data, dict) or set(role_data) != required_role_fields:
            raise EvidenceError("registry_role_entry_schema_invalid")
        if role_data.get("required") is not True:
            raise EvidenceError("registry_required_role_not_required")
        if role_data.get("identity_status") == "VERIFIED":
            if not all(isinstance(role_data.get(key), str) and role_data[key].strip()
                       for key in ("provider", "approved_model_id", "lineage_id")):
                raise EvidenceError("registry_verified_identity_incomplete")
        elif role_data.get("identity_status") == "IDENTITY_UNVERIFIED":
            if role_data.get("approved_model_id") is not None or role_data.get("lineage_id") is not None:
                raise EvidenceError("registry_unverified_identity_has_claimed_lineage")
        else:
            raise EvidenceError("registry_identity_status_invalid")
    body = {k: registry[k] for k in ("schema", "version", "source_sha", "roles")}
    if registry.get("digest_sha256") != sha256_bytes(canonical_json_bytes(body)):
        raise EvidenceError("registry_internal_digest_mismatch")
    # Bundle copy is informational only; it can never establish trust.
    if bundle_registry is not None and bundle_registry != registry:
        raise EvidenceError("bundle_registry_tampering")
    return registry


def verify_returned_model(*, role: str, provider: str, requested_model: str,
                          returned_model: str, registry: dict) -> str:
    roles = registry.get("roles", {}) if isinstance(registry, dict) else {}
    expected = roles.get(role) if isinstance(roles, dict) else None
    if not isinstance(expected, dict) or expected.get("identity_status") != "VERIFIED":
        return "IDENTITY_UNVERIFIED"
    if (provider != expected.get("provider")
            or requested_model != expected.get("approved_model_id")
            or returned_model != expected.get("approved_model_id")):
        raise EvidenceError("returned_model_identity_mismatch")
    lineage = expected.get("lineage_id")
    if not isinstance(lineage, str) or not lineage.strip():
        return "IDENTITY_UNVERIFIED"
    return "IDENTITY_VERIFIED"


def validate_finding_set(findings: list[dict], verifications: list[dict],
                         reviewer_identity: str, reviewed_sha: str) -> list[str]:
    errors = []
    ids, hashes, severity_by_hash = set(), set(), {}
    valid_verifications = {}
    for row in verifications if isinstance(verifications, list) else []:
        if not isinstance(row, dict):
            errors.append("verification_record_invalid")
            continue
        fid, digest = row.get("finding_id"), row.get("content_sha256")
        if not all(isinstance(x, str) and x for x in
                   (fid, digest, row.get("reviewer_identity"), row.get("reviewed_sha"))):
            errors.append("verification_binding_missing")
            continue
        key = (fid, digest, row["reviewer_identity"], row["reviewed_sha"])
        if key in valid_verifications:
            errors.append("duplicate_verification_record")
        valid_verifications[key] = True
    for finding in findings:
        if not isinstance(finding, dict):
            errors.append("finding_not_object")
            continue
        fid = finding.get("finding_id")
        digest = canonical_finding_hash(finding)
        if not isinstance(fid, str) or not fid:
            errors.append("finding_id_missing")
        elif fid in ids:
            errors.append("duplicate_finding_id")
        ids.add(fid)
        if digest in hashes:
            errors.append("duplicate_finding_content")
        hashes.add(digest)
        semantic_payload = {key: finding.get(key) for key in FINDING_CONTENT_FIELDS
                            if key != "severity"}
        semantic_hash = sha256_bytes(canonical_json_bytes(semantic_payload))
        previous = severity_by_hash.get(semantic_hash)
        if previous is not None and previous != finding.get("severity"):
            errors.append("finding_severity_disagreement")
        severity_by_hash[semantic_hash] = finding.get("severity")
        key = (fid, digest, reviewer_identity, reviewed_sha)
        if key not in valid_verifications:
            errors.append("finding_verification_forged_or_unbound")
    return sorted(set(errors))


class GitHubEvidenceController:
    """Interface only. Production implementation must call authenticated GitHub API."""
    def get_run(self, run_id: int) -> dict:
        raise NotImplementedError

    def get_job(self, job_id: int) -> dict:
        raise NotImplementedError

    def get_artifact_metadata(self, artifact_id: int) -> dict:
        raise NotImplementedError

    def download_artifact_bytes(self, artifact_id: int) -> bytes:
        raise NotImplementedError


def verify_ci_evidence(bundle: dict, controller: GitHubEvidenceController,
                       *, expected_event: str, expected_head_sha: str) -> list[str]:
    errors = []
    ci = bundle.get("ci", {}) if isinstance(bundle, dict) else {}
    try:
        run = controller.get_run(ci.get("run_id"))
        job = controller.get_job(ci.get("job_id"))
        if run.get("id") != ci.get("run_id") or job.get("id") != ci.get("job_id"):
            errors.append("github_ci_id_mismatch")
        if run.get("event") != expected_event:
            errors.append("github_ci_event_mismatch")
        if run.get("head_sha") != expected_head_sha:
            errors.append("github_ci_head_sha_mismatch")
        if run.get("conclusion") != "success" or job.get("conclusion") != "success":
            errors.append("github_ci_not_success")
        if job.get("run_id") != run.get("id"):
            errors.append("github_ci_job_run_binding_mismatch")
        steps = job.get("steps")
        if not isinstance(steps, list) or not steps or any(
            s.get("conclusion") != "success" for s in steps if isinstance(s, dict)
        ) or any(not isinstance(s, dict) for s in steps):
            errors.append("github_ci_steps_not_success")
    except Exception:
        errors.append("github_ci_api_verification_unavailable")
    return errors


def verify_artifact_bytes(artifact_id: int, expected_sha256: str,
                          controller: GitHubEvidenceController) -> list[str]:
    try:
        meta = controller.get_artifact_metadata(artifact_id)
        if meta.get("expired") is True:
            return ["artifact_expired"]
        if meta.get("id") != artifact_id:
            return ["artifact_id_mismatch"]
        if meta.get("digest") != "sha256:" + expected_sha256:
            return ["artifact_github_digest_mismatch"]
        raw = controller.download_artifact_bytes(artifact_id)
        if not isinstance(raw, bytes) or sha256_bytes(raw) != expected_sha256:
            return ["artifact_download_hash_mismatch"]
        return []
    except Exception:
        return ["artifact_missing_or_unavailable"]


def verify_evidence_manifest(manifest: dict, *, current_head_sha: str) -> list[str]:
    if not isinstance(manifest, dict):
        return ["evidence_manifest_invalid"]
    errors = []
    tested = manifest.get("tested_implementation_sha")
    report = manifest.get("report_only_sha")
    if tested != current_head_sha:
        errors.append("stale_tested_implementation_sha")
    if not isinstance(report, str) or len(report) != 40:
        errors.append("report_only_sha_invalid")
    if manifest.get("test_run_head_sha") != tested:
        errors.append("test_run_sha_binding_mismatch")
    if manifest.get("verdict_sha") not in {tested, report}:
        errors.append("verdict_sha_unbound")
    return errors


def validate_event_binding(*, event: str, github_sha: str,
                           pr_head_sha: str | None, checkout_sha: str,
                           ci_head_sha: str) -> list[str]:
    errors = []
    if event == "pull_request":
        if not isinstance(pr_head_sha, str) or len(pr_head_sha) != 40:
            return ["pr_head_sha_missing"]
        if checkout_sha != pr_head_sha or ci_head_sha != pr_head_sha:
            errors.append("pr_head_sha_mismatch")
        if github_sha == pr_head_sha:
            errors.append("synthetic_merge_sha_not_separated")
    elif event == "push":
        if checkout_sha != github_sha or ci_head_sha != github_sha:
            errors.append("push_sha_mismatch")
        if pr_head_sha is not None:
            errors.append("push_event_has_pr_head")
    else:
        errors.append("ci_event_unexpected")
    return errors


def validate_workflow_security(workflow: dict) -> list[str]:
    errors = []
    if not isinstance(workflow, dict):
        return ["workflow_invalid"]
    text = json.dumps(workflow, sort_keys=True)
    if "pull_request_target" in text:
        errors.append("unsafe_pull_request_target")
    if workflow.get("pull_request") is True and "secrets." in text:
        errors.append("fork_pr_secret_reference")
    permissions = workflow.get("permissions", {})
    if not isinstance(permissions, dict) or any(
        value not in {"read", "none"} for value in permissions.values()
    ):
        errors.append("workflow_permissions_escalated")
    return errors
