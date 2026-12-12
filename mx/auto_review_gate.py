"""Fail-closed evidence validator for MX-ATOM automated AI review rounds.

This module validates captured evidence only. It does not call providers, execute
reviewer output, run source code, upload artifacts, or authorize a merge.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime
from typing import Any

from mx.review_gate_hardening import (
    EvidenceError, strict_json_loads, canonical_finding_hash,
    verify_trusted_registry, verify_returned_model, GitHubEvidenceController,
    verify_ci_evidence, verify_artifact_bytes,
)

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
HASH_RE = re.compile(r"^[0-9a-f]{64}$")
REQUIRED_ROLES = {
    "semantic_integrity",
    "compiler_architecture",
    "security_adversarial",
    "independent_qa",
}
SEVERITIES = {"critical", "high", "medium", "low", "info"}
RECEIPT_STATUSES = {"responded", "error", "timeout", "invalid_response",
                    "identity_mismatch", "not_configured", "not_attempted"}
FINDING_FIELDS = {
    "finding_id", "severity", "file", "line_start", "line_end",
    "reviewed_sha", "reproduction_steps", "expected", "actual",
    "root_cause", "proposed_correction", "regression_test",
}


def _is_sha(value: Any) -> bool:
    return isinstance(value, str) and SHA_RE.fullmatch(value) is not None


def _is_hash(value: Any) -> bool:
    return isinstance(value, str) and HASH_RE.fullmatch(value) is not None


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _utc_timestamp(value: Any) -> bool:
    if not _nonempty(value):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None
    except (ValueError, TypeError):
        return False


def _finding_signature(finding: dict) -> str:
    """Stable duplicate key; severity is omitted to expose severity disagreements."""
    fields = (
        finding["file"].strip().replace("\\", "/").lower(),
        str(finding["line_start"]),
        str(finding["line_end"]),
        " ".join(finding["expected"].lower().split()),
        " ".join(finding["actual"].lower().split()),
        " ".join(finding["root_cause"].lower().split()),
    )
    return hashlib.sha256("\\x1f".join(fields).encode("utf-8")).hexdigest()


def _validate_finding(finding: Any, head_sha: str) -> str | None:
    if not isinstance(finding, dict) or set(finding) != FINDING_FIELDS:
        return "finding_schema_invalid"
    if not _nonempty(finding["finding_id"]) or not isinstance(finding["severity"], str) or finding["severity"] not in SEVERITIES:
        return "finding_identity_or_severity_invalid"
    if not _nonempty(finding["file"]):
        return "finding_file_invalid"
    start, end = finding["line_start"], finding["line_end"]
    if type(start) is not int or type(end) is not int or start < 1 or end < start:
        return "finding_line_range_invalid"
    if finding["reviewed_sha"] != head_sha:
        return "finding_sha_mismatch"
    for key in ("reproduction_steps", "expected", "actual", "root_cause",
                "proposed_correction", "regression_test"):
        value = finding[key]
        if not (_nonempty(value) or (key == "reproduction_steps" and
                                    isinstance(value, list) and value and
                                    all(_nonempty(x) for x in value))):
            return "finding_required_text_missing"
    return None


def _parse_response(response: Any, head_sha: str) -> tuple[list[dict], str | None]:
    if not isinstance(response, str) or not response.strip():
        return [], "response_missing"
    try:
        payload = json.loads(response)
    except (json.JSONDecodeError, TypeError):
        return [], "response_json_invalid"
    if (not isinstance(payload, dict) or set(payload) - {"findings", "summary"} or
            not isinstance(payload.get("findings"), list) or
            ("summary" in payload and not isinstance(payload["summary"], str))):
        return [], "response_schema_invalid"
    findings = payload["findings"]
    for finding in findings:
        error = _validate_finding(finding, head_sha)
        if error:
            return [], error
    # Reviewer prose/instructions are data. No command, tool, or code is executed.
    return findings, None


def evaluate_gate(bundle: dict, *, trusted_registry_bytes: bytes | None = None,
                   trusted_registry_source_sha: str | None = None,
                   trusted_registry_digest: str | None = None,
                   owner_approved_registry_version: str | None = None,
                   github_evidence_controller: GitHubEvidenceController | None = None) -> dict:
    """Return PASS only when all automated preconditions and repair evidence hold.

    PASS means eligible for Main Controller audit, never merge approval.
    Missing, malformed, stale, duplicate, or unverifiable evidence fails closed.
    """
    errors: list[str] = []
    if not isinstance(bundle, dict):
        return {"status": "BLOCKED", "errors": ["bundle_invalid"],
                "eligible_for_controller_audit": False, "owner_decision": "PENDING"}

    head_sha = bundle.get("head_sha")
    base_sha = bundle.get("base_sha")
    if not _is_sha(head_sha) or not _is_sha(base_sha):
        errors.append("pr_sha_invalid")
    if bundle.get("head_unchanged") is not True or bundle.get("current_pr_head_sha") != head_sha:
        errors.append("head_not_confirmed_unchanged")

    diff_hash = bundle.get("diff_sha256")
    if not _is_hash(diff_hash):
        errors.append("diff_hash_invalid")

    registry_roles = {}
    trusted_registry = None
    if (not isinstance(trusted_registry_bytes, bytes) or
            not _is_sha(trusted_registry_source_sha) or
            not _is_hash(trusted_registry_digest) or
            not _nonempty(owner_approved_registry_version)):
        errors.append("trusted_registry_controller_input_missing")
    else:
        try:
            trusted_registry = verify_trusted_registry(
                base_sha=base_sha,
                trusted_source_sha=trusted_registry_source_sha,
                trusted_registry_bytes=trusted_registry_bytes,
                expected_digest=trusted_registry_digest,
                bundle_registry=None,
                owner_approved_version=owner_approved_registry_version,
            )
            registry_roles = trusted_registry["roles"]
        except EvidenceError as exc:
            errors.append("trusted_registry_" + str(exc))


    receipts = bundle.get("reviewers")
    accepted: list[dict] = []
    identities: set[str] = set()
    model_fingerprints: set[str] = set()
    model_lineages: set[str] = set()
    reviewer_ids: set[str] = set()
    roles: set[str] = set()
    all_findings: list[tuple[str, dict]] = []

    if not isinstance(receipts, list):
        receipts = []
        errors.append("reviewer_receipts_missing")

    for index, receipt in enumerate(receipts):
        prefix = f"reviewer_{index}"
        if not isinstance(receipt, dict):
            errors.append(prefix + "_receipt_invalid")
            continue
        status = receipt.get("status")
        if not isinstance(status, str) or status not in RECEIPT_STATUSES:
            errors.append(prefix + "_status_invalid")
            continue
        if status != "responded":
            errors.append(prefix + "_not_responded")
            continue
        provider, model = receipt.get("provider"), receipt.get("returned_model")
        requested_model = receipt.get("requested_model")
        reviewer_id = receipt.get("reviewer_id")
        fingerprint = receipt.get("model_fingerprint")
        role = receipt.get("role")
        if (not isinstance(provider, str) or not isinstance(model, str) or
                not isinstance(requested_model, str) or not isinstance(reviewer_id, str) or
                not isinstance(fingerprint, str) or not all(_nonempty(x) for x in
                (provider, model, requested_model, reviewer_id, fingerprint))):
            errors.append(prefix + "_identity_missing")
            continue
        identity = f"{provider.strip().lower()}:{model.strip().lower()}"
        if identity in identities:
            errors.append(prefix + "_duplicate_model_identity")
            continue
        identities.add(identity)
        # Fingerprints are self-declared labels, not cryptographic model identity.
        model_fingerprints.add(fingerprint)
        if reviewer_id in reviewer_ids:
            errors.append(prefix + "_duplicate_reviewer_id")
            continue
        reviewer_ids.add(reviewer_id)
        if not isinstance(role, str) or role not in REQUIRED_ROLES or role in roles:
            errors.append(prefix + "_role_missing_or_duplicate")
            continue
        roles.add(role)
        expected_identity = registry_roles.get(role) if isinstance(registry_roles, dict) else None
        if not isinstance(expected_identity, dict):
            errors.append(prefix + "_trusted_registry_identity_mismatch")
        else:
            try:
                identity_status = verify_returned_model(
                    role=role, provider=provider, requested_model=requested_model,
                    returned_model=model, registry=trusted_registry or {})
                if identity_status != "IDENTITY_VERIFIED":
                    errors.append(prefix + "_IDENTITY_UNVERIFIED")
                lineage = expected_identity.get("lineage_id")
                if isinstance(lineage, str) and lineage:
                    if lineage in model_lineages:
                        errors.append(prefix + "_duplicate_model_lineage")
                    model_lineages.add(lineage)
            except EvidenceError:
                errors.append(prefix + "_trusted_registry_identity_mismatch")
        if receipt.get("reviewed_sha") != head_sha:
            errors.append(prefix + "_sha_mismatch")
        if receipt.get("base_sha") != base_sha:
            errors.append(prefix + "_base_sha_mismatch")
        prompt = receipt.get("prompt")
        if (receipt.get("diff_sha256") != diff_hash or not isinstance(prompt, str) or
                head_sha not in prompt or base_sha not in prompt or diff_hash not in prompt or
                not _is_hash(receipt.get("prompt_sha256")) or
                hashlib.sha256(prompt.encode("utf-8")).hexdigest() != receipt.get("prompt_sha256")):
            errors.append(prefix + "_prompt_or_diff_binding_invalid")
        if not _utc_timestamp(receipt.get("timestamp_utc")):
            errors.append(prefix + "_timestamp_invalid")
        if type(receipt.get("attempts")) is not int or receipt["attempts"] < 1:
            errors.append(prefix + "_attempt_count_invalid")
        response = receipt.get("response")
        if not isinstance(response, str) or not response.strip():
            errors.append(prefix + "_response_missing")
            continue
        actual_hash = hashlib.sha256(response.encode("utf-8")).hexdigest()
        if receipt.get("response_sha256") != actual_hash:
            errors.append(prefix + "_response_hash_mismatch")
            continue
        findings, parse_error = _parse_response(response, head_sha)
        if parse_error:
            errors.append(prefix + "_" + parse_error)
            continue
        for finding in findings:
            all_findings.append((identity, finding))
        accepted.append(receipt)

    if roles != REQUIRED_ROLES:
        errors.append("required_reviewer_roles_incomplete")
    if len(accepted) != 4 or len(identities) != 4:
        errors.append("four_distinct_responding_reviewers_required")

    finding_ids: dict[str, str] = {}
    finding_hashes: set[str] = set()
    for _, finding in all_findings:
        fid = finding["finding_id"]
        content_hash = canonical_finding_hash(finding)
        if fid in finding_ids:
            errors.append("duplicate_finding_id")
            if finding_ids[fid] != content_hash:
                errors.append("duplicate_finding_id_content_conflict")
        finding_ids[fid] = content_hash
        if content_hash in finding_hashes:
            errors.append("duplicate_finding_content")
        finding_hashes.add(content_hash)

    grouped: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    for identity, finding in all_findings:
        grouped[_finding_signature(finding)].append((identity, finding))

    duplicates = []
    disagreements = []
    unresolved_high = []
    canonical_findings = []
    for signature, rows in sorted(grouped.items()):
        first = rows[0][1]
        severities = sorted({row[1]["severity"] for row in rows})
        canonical = {
            "canonical_id": "F-" + signature[:16],
            "source_finding_ids": sorted({row[1]["finding_id"] for row in rows}),
            "reporters": sorted({row[0] for row in rows}),
            "severity": severities[0] if len(severities) == 1 else "disputed",
            "severity_values": severities,
            "file": first["file"],
            "line_start": first["line_start"],
            "line_end": first["line_end"],
            "reviewed_sha": first["reviewed_sha"],
        }
        canonical_findings.append(canonical)
        if len(rows) > 1:
            duplicates.append(canonical)
        if len(severities) > 1:
            disagreements.append({"canonical_id": canonical["canonical_id"],
                                   "field": "severity", "values": severities,
                                   "reporters": canonical["reporters"]})
        if any(s in {"critical", "high"} for s in severities):
            unresolved_high.append(canonical["canonical_id"])

    ci = bundle.get("ci")
    if not isinstance(ci, dict) or ci.get("conclusion") != "success":
        errors.append("ci_not_success")
    else:
        if ci.get("head_sha") != head_sha:
            errors.append("ci_sha_mismatch")
        if ci.get("event") != "pull_request" or type(ci.get("run_id")) is not int or type(ci.get("job_id")) is not int:
            errors.append("ci_identity_incomplete")
        steps = ci.get("steps")
        if not isinstance(steps, list) or not steps:
            errors.append("ci_steps_missing")
        elif any(not isinstance(step, dict) or step.get("status") != "completed" or
                 step.get("conclusion") != "success" for step in steps):
            errors.append("ci_step_not_success")

    artifact = bundle.get("artifact")
    if not isinstance(artifact, dict) or artifact.get("uploaded") is not True:
        errors.append("artifact_not_uploaded")
    else:
        if not _nonempty(artifact.get("name")) or type(artifact.get("id")) is not int:
            errors.append("artifact_identity_incomplete")
        if (not _is_hash(artifact.get("sha256")) or
                artifact.get("github_digest") != "sha256:" + str(artifact.get("sha256")) or
                artifact.get("verified_download_sha256") != artifact.get("sha256")):
            errors.append("artifact_hash_invalid_or_unverified")

    if github_evidence_controller is None:
        errors.append("github_evidence_controller_missing")
    else:
        errors.extend(verify_ci_evidence(
            bundle, github_evidence_controller,
            expected_event="pull_request", expected_head_sha=head_sha))
        if isinstance(artifact, dict) and type(artifact.get("id")) is int:
            errors.extend(verify_artifact_bytes(
                artifact["id"], artifact.get("sha256", ""),
                github_evidence_controller))
        else:
            errors.append("artifact_controller_binding_missing")

    if unresolved_high:
        errors.append("unresolved_critical_or_high_findings")
    verification_rows = bundle.get("finding_verifications", [])
    if not isinstance(verification_rows, list):
        verification_rows = []
        errors.append("finding_verification_records_invalid")
    verified_bindings = set()
    seen_verification_bindings = set()
    for verification in verification_rows:
        if not isinstance(verification, dict):
            errors.append("finding_verification_record_invalid")
            continue
        fid = verification.get("finding_id")
        content_hash = verification.get("content_sha256")
        reviewer_identity = verification.get("reviewer_identity")
        reviewed_sha = verification.get("reviewed_sha")
        binding = (fid, content_hash, reviewer_identity, reviewed_sha)
        if binding in seen_verification_bindings:
            errors.append("duplicate_finding_verification_record")
        seen_verification_bindings.add(binding)
        if (not _nonempty(fid) or not _is_hash(content_hash) or
                not _nonempty(reviewer_identity) or reviewed_sha != head_sha or
                verification.get("verification_sha") != head_sha or
                verification.get("reproduction_status") != "verified" or
                verification.get("repair_status") != "verified" or
                not _nonempty(verification.get("test_name")) or
                not isinstance(ci, dict) or verification.get("ci_run_id") != ci.get("run_id")):
            errors.append("finding_verification_record_unverified")
            continue
        verified_bindings.add(binding)
    required_bindings = {
        (finding["finding_id"], canonical_finding_hash(finding), identity, head_sha)
        for identity, finding in all_findings
    }
    if not required_bindings.issubset(verified_bindings):
        errors.append("finding_reproductions_or_repairs_not_verified")

    errors = sorted(set(errors))
    status = "PASS" if not errors else "BLOCKED"
    return {
        "status": status,
        "errors": errors,
        "eligible_for_controller_audit": status == "PASS",
        "owner_decision": "PENDING",
        "automatic_merge": False,
        "reviewer_count": len(accepted),
        "distinct_model_count": len(identities),
        "roles_received": sorted(roles),
        "finding_count": len(all_findings),
        "canonical_finding_count": len(canonical_findings),
        "duplicates": duplicates,
        "disagreements": disagreements,
        "unresolved_critical_or_high": unresolved_high,
        "canonical_findings": canonical_findings,
    }
