"""Read-only, fail-closed GitHub Actions evidence controller.

No mutations, secret reads, workflow dispatch, merge, release or deployment.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from dataclasses import asdict, dataclass
from io import BytesIO
from typing import Any, Mapping

API = "https://api.github.com"
API_VERSION = "2022-11-28"
SHA40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
MAX_JSON = 8 * 1024 * 1024
MAX_ARTIFACT = 100 * 1024 * 1024
MAX_ZIP_MEMBERS = 128
MAX_ZIP_UNCOMPRESSED = 32 * 1024 * 1024
MAX_ZIP_COMPRESSION_RATIO = 100.0
MAX_MANIFEST_BYTES = 64 * 1024


class ControllerError(RuntimeError):
    """Sanitized controller failure; never contains credentials or response secrets."""


class EvidenceBlocked(ControllerError):
    """Evidence is absent, ambiguous, stale, or does not satisfy policy."""


@dataclass(frozen=True)
class HTTPResult:
    status: int
    headers: Mapping[str, str]
    body: bytes
    url: str


@dataclass(frozen=True)
class PRRunEvidence:
    repository: str
    pr_number: int
    pr_state: str
    pr_head_sha: str
    pr_base_sha: str
    expected_merge_sha: str
    run_id: int
    run_event: str
    run_head_sha: str
    run_conclusion: str
    associated_pr_numbers: tuple[int, ...]


@dataclass(frozen=True)
class ArtifactEvidence:
    artifact_id: int
    run_id: int
    name: str
    expired: bool
    github_digest: str
    downloaded_sha256: str
    size_in_bytes: int


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class UrllibTransport:
    """Minimal HTTPS transport. Authorization never crosses the API host boundary."""

    def __init__(self, token: str, timeout: float = 15.0,
                 opener: Any | None = None):
        if not token or not token.strip():
            raise ControllerError("github_token_missing")
        if timeout <= 0 or timeout > 60:
            raise ValueError("timeout_out_of_range")
        self.__token = token.strip()
        self.timeout = timeout
        self.opener = opener or urllib.request.build_opener(_NoRedirectHandler())
        self.max_json = MAX_JSON

    def _request(self, url: str, *, accept: str, max_bytes: int) -> HTTPResult:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https" or parsed.hostname != "api.github.com":
            raise ControllerError("api_host_not_allowed")
        request = urllib.request.Request(
            url,
            headers={
                "Accept": accept,
                "Authorization": "Bearer " + self.__token,
                "X-GitHub-Api-Version": API_VERSION,
                "User-Agent": "MX-ATOM-Live-GitHub-Controller/1.0",
            },
            method="GET",
        )
        try:
            response = self.opener.open(request, timeout=self.timeout)
            with response:
                body = response.read(max_bytes + 1)
                if len(body) > max_bytes:
                    raise ControllerError("response_size_limit")
                return HTTPResult(response.status, dict(response.headers.items()),
                                  body, response.geturl())
        except urllib.error.HTTPError as exc:
            # Do not include body, request URL query, headers, or token in exceptions.
            code = exc.code
            exc.close()
            raise ControllerError("github_http_" + str(code)) from None
        except (TimeoutError, urllib.error.URLError, OSError):
            raise ControllerError("github_transport_failure_or_timeout") from None

    def json(self, path: str) -> dict:
        url = API + path
        result = self._request(url, accept="application/vnd.github+json",
                               max_bytes=self.max_json)
        if result.status != 200:
            raise ControllerError("github_http_" + str(result.status))
        try:
            value = json.loads(
                result.body.decode("utf-8", errors="strict"),
                object_pairs_hook=_unique_json_object,
                parse_constant=_reject_json_constant,
            )
        except (UnicodeDecodeError, ValueError):
            raise ControllerError("github_json_invalid") from None
        if not isinstance(value, dict):
            raise ControllerError("github_json_not_object")
        return value

    def artifact_zip(self, artifact_id: int, repository: str,
                     max_bytes: int = MAX_ARTIFACT) -> bytes:
        path = "/repos/" + repository + "/actions/artifacts/" + str(artifact_id) + "/zip"
        url = API + path
        # GitHub returns a redirect to a short-lived download host. Do not forward
        # credentials across hosts. Resolve the redirect with a separate unauthenticated
        # request only after validating the host.
        req = urllib.request.Request(
            url, headers={
                "Accept": "application/vnd.github+json",
                "Authorization": "Bearer " + self.__token,
                "X-GitHub-Api-Version": API_VERSION,
                "User-Agent": "MX-ATOM-Live-GitHub-Controller/1.0",
            }, method="GET")
        try:
            try:
                response = self.opener.open(req, timeout=self.timeout)
                with response:
                    data = response.read(max_bytes + 1)
            except urllib.error.HTTPError as redirect:
                if redirect.code not in (301, 302, 303, 307, 308):
                    raise ControllerError("artifact_download_http_" + str(redirect.code)) from None
                location = redirect.headers.get("Location")
                redirect.close()
                if not location:
                    raise ControllerError("artifact_redirect_location_missing") from None
                target = urllib.parse.urlparse(location)
                host = target.hostname or ""
                if target.scheme != "https" or not (
                    host.endswith(".blob.core.windows.net") or
                    host.endswith(".githubusercontent.com") or host == "github.com"
                ):
                    raise ControllerError("artifact_redirect_host_not_allowed") from None
                clean_req = urllib.request.Request(location, headers={
                    "User-Agent": "MX-ATOM-Live-GitHub-Controller/1.0"
                }, method="GET")
                clean_response = self.opener.open(clean_req, timeout=self.timeout)
                with clean_response:
                    data = clean_response.read(max_bytes + 1)
            if len(data) > max_bytes:
                raise ControllerError("artifact_size_limit")
            return data
        except urllib.error.HTTPError as exc:
            code = exc.code
            exc.close()
            raise ControllerError("artifact_download_http_" + str(code)) from None
        except (TimeoutError, urllib.error.URLError, OSError):
            raise ControllerError("artifact_download_failure_or_timeout") from None


def _require_mapping(value: Any, error: str) -> dict:
    if not isinstance(value, dict):
        raise EvidenceBlocked(error)
    return value


def _unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def _reject_json_constant(value: str):
    # Python's JSON decoder otherwise accepts non-standard NaN/Infinity tokens.
    raise ValueError("non_finite_json_number")


class GitHubController:
    """Read-only GitHub REST controller. Inject transport for offline tests."""

    def __init__(self, repository: str, transport: Any | None = None,
                 timeout: float = 15.0):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
            raise ValueError("repository_invalid")
        self.repository = repository
        if transport is None:
            token = os.environ.get("MX_GITHUB_TOKEN") or os.environ.get("GITHUB_TOKEN")
            transport = UrllibTransport(token or "", timeout=timeout)
        self.transport = transport

    def get_pr(self, number: int) -> dict:
        if type(number) is not int or number < 1:
            raise ValueError("pr_number_invalid")
        data = _require_mapping(self.transport.json(f"/repos/{self.repository}/pulls/{number}"),
                                "pr_response_not_object")
        base = _require_mapping(data.get("base"), "pr_base_schema_invalid")
        head = _require_mapping(data.get("head"), "pr_head_schema_invalid")
        base_repo = _require_mapping(base.get("repo"), "pr_base_repository_schema_invalid")
        if data.get("number") != number or base_repo.get("full_name") != self.repository:
            raise EvidenceBlocked("pr_repository_or_number_mismatch")
        if not isinstance(head.get("sha"), str) or not isinstance(base.get("sha"), str):
            raise EvidenceBlocked("pr_head_or_base_sha_missing")
        return data

    def get_commit(self, sha: str) -> dict:
        self._require_sha(sha, "commit_sha_invalid")
        data = _require_mapping(self.transport.json(f"/repos/{self.repository}/commits/{sha}"),
                                "commit_response_not_object")
        if data.get("sha") != sha:
            raise EvidenceBlocked("commit_sha_mismatch")
        return data

    def get_run(self, run_id: int) -> dict:
        if type(run_id) is not int or run_id < 1:
            raise ValueError("run_id_invalid")
        data = _require_mapping(self.transport.json(f"/repos/{self.repository}/actions/runs/{run_id}"),
                                "run_response_not_object")
        repository = _require_mapping(data.get("repository"), "run_repository_schema_invalid")
        if data.get("id") != run_id or repository.get("full_name") != self.repository:
            raise EvidenceBlocked("run_repository_or_id_mismatch")
        return data

    def get_jobs(self, run_id: int) -> list[dict]:
        data = _require_mapping(self.transport.json(f"/repos/{self.repository}/actions/runs/{run_id}/jobs?per_page=100"),
                                "jobs_response_not_object")
        jobs = data.get("jobs")
        if not isinstance(jobs, list):
            raise EvidenceBlocked("jobs_missing")
        if data.get("total_count") != len(jobs):
            raise EvidenceBlocked("jobs_pagination_incomplete")
        return jobs

    def get_artifacts(self, run_id: int) -> list[dict]:
        data = _require_mapping(self.transport.json(f"/repos/{self.repository}/actions/runs/{run_id}/artifacts?per_page=100"),
                                "artifacts_response_not_object")
        rows = data.get("artifacts")
        if not isinstance(rows, list):
            raise EvidenceBlocked("artifacts_missing")
        if data.get("total_count") != len(rows):
            raise EvidenceBlocked("artifacts_pagination_incomplete")
        return rows

    @staticmethod
    def _require_sha(value: Any, error: str) -> None:
        if not isinstance(value, str) or not SHA40.fullmatch(value):
            raise EvidenceBlocked(error)

    def verify_pr_run(self, *, pr_number: int, run_id: int,
                      expected_head_sha: str, expected_base_sha: str,
                      expected_merge_sha: str) -> PRRunEvidence:
        for value in (expected_head_sha, expected_base_sha, expected_merge_sha):
            self._require_sha(value, "expected_sha_invalid")
        if expected_head_sha == expected_merge_sha:
            raise EvidenceBlocked("head_and_merge_sha_must_be_distinct")
        pr = self.get_pr(pr_number)
        head = pr.get("head", {}).get("sha")
        base = pr.get("base", {}).get("sha")
        if pr.get("state") != "open":
            raise EvidenceBlocked("pr_not_open")
        if head != expected_head_sha or base != expected_base_sha:
            raise EvidenceBlocked("pr_head_or_base_sha_mismatch")
        # The GitHub PR API independently exposes the current test-merge SHA
        # for an open PR. Bind the caller's expected value to that API field;
        # the artifact manifest must not be its sole source.
        if pr.get("merge_commit_sha") != expected_merge_sha:
            raise EvidenceBlocked("pr_synthetic_merge_sha_mismatch")
        # GitHub Actions run.head_sha for pull_request is the PR head SHA.
        # GITHUB_SHA (synthetic merge SHA) is a distinct event-context value and
        # must be bound through the uploaded, digest-verified event manifest.
        run = self.get_run(run_id)
        if run.get("event") != "pull_request":
            raise EvidenceBlocked("run_event_mismatch")
        if run.get("head_sha") != expected_head_sha:
            raise EvidenceBlocked("run_pr_head_sha_mismatch")
        if run.get("status") != "completed" or run.get("conclusion") != "success":
            raise EvidenceBlocked("workflow_run_not_success")
        associations = run.get("pull_requests")
        if not isinstance(associations, list) or len(associations) != 1:
            raise EvidenceBlocked("run_pr_association_missing_or_ambiguous")
        association = _require_mapping(associations[0], "run_pr_association_schema_invalid")
        association_head = _require_mapping(association.get("head"), "run_pr_head_schema_invalid")
        association_base = _require_mapping(association.get("base"), "run_pr_base_schema_invalid")
        if association.get("number") != pr_number:
            raise EvidenceBlocked("run_pr_number_mismatch")
        if association_head.get("sha") != expected_head_sha:
            raise EvidenceBlocked("run_pr_head_sha_mismatch")
        if association_base.get("sha") != expected_base_sha:
            raise EvidenceBlocked("run_pr_base_sha_mismatch")
        self.get_commit(expected_head_sha)
        self.get_commit(expected_base_sha)
        return PRRunEvidence(
            repository=self.repository, pr_number=pr_number, pr_state=pr["state"],
            pr_head_sha=head, pr_base_sha=base, expected_merge_sha=expected_merge_sha,
            run_id=run_id, run_event=run["event"], run_head_sha=run["head_sha"],
            run_conclusion=str(run.get("conclusion") or "pending"),
            associated_pr_numbers=(pr_number,),
        )

    def verify_jobs_and_steps(self, run_id: int, required_steps: set[str] | None = None) -> list[dict]:
        jobs = self.get_jobs(run_id)
        if not jobs:
            raise EvidenceBlocked("run_has_no_jobs")
        successful = []
        for job in jobs:
            if not isinstance(job, dict):
                raise EvidenceBlocked("job_schema_invalid")
            if job.get("run_id") != run_id:
                raise EvidenceBlocked("job_run_binding_mismatch")
            steps = job.get("steps")
            if not isinstance(steps, list) or not steps:
                raise EvidenceBlocked("job_steps_missing")
            if any(not isinstance(s, dict) or not isinstance(s.get("name"), str) or not s.get("name")
                   for s in steps):
                raise EvidenceBlocked("job_step_schema_invalid")
            by_name = {s.get("name"): s for s in steps}
            if len(by_name) != len(steps):
                raise EvidenceBlocked("job_step_schema_or_name_ambiguous")
            if required_steps and not required_steps.issubset(by_name):
                raise EvidenceBlocked("required_step_missing")
            for step in steps:
                if step.get("status") != "completed":
                    raise EvidenceBlocked("job_step_not_completed")
                conclusion = step.get("conclusion")
                if conclusion == "success":
                    continue
                if conclusion == "skipped" and step.get("name") not in (required_steps or set()):
                    continue
                raise EvidenceBlocked("job_step_not_success")
            if job.get("status") != "completed" or job.get("conclusion") != "success":
                raise EvidenceBlocked("job_not_success")
            successful.append({
                "job_id": job.get("id"), "run_id": run_id,
                "name": job.get("name"), "status": job.get("status"),
                "conclusion": job.get("conclusion"),
                "steps": [{"name": s.get("name"), "status": s.get("status"),
                           "conclusion": s.get("conclusion")} for s in steps],
            })
        return successful

    def verify_artifact(self, *, run_id: int, artifact_id: int,
                        expected_sha256: str, expected_name: str | None = None,
                        expected_manifest_sha: str | None = None,
                        expected_event_binding: dict | None = None) -> ArtifactEvidence:
        if not HEX64.fullmatch(expected_sha256):
            raise EvidenceBlocked("expected_artifact_sha256_invalid")
        if expected_manifest_sha is not None:
            self._require_sha(expected_manifest_sha, "expected_manifest_sha_invalid")
        if expected_event_binding is not None and expected_manifest_sha is None:
            raise EvidenceBlocked("manifest_sha_required_for_event_binding")
        if type(artifact_id) is not int or artifact_id < 1:
            raise EvidenceBlocked("artifact_id_invalid")
        matches = [a for a in self.get_artifacts(run_id)
                   if isinstance(a, dict) and a.get("id") == artifact_id]
        if len(matches) != 1:
            raise EvidenceBlocked("artifact_missing_or_ambiguous")
        artifact = matches[0]
        if artifact.get("expired") is not False:
            raise EvidenceBlocked("artifact_expired_or_expiry_unknown")
        if not isinstance(artifact.get("name"), str) or not artifact.get("name"):
            raise EvidenceBlocked("artifact_name_missing")
        if expected_name is not None and artifact.get("name") != expected_name:
            raise EvidenceBlocked("artifact_name_mismatch")
        workflow_run = _require_mapping(artifact.get("workflow_run"),
                                        "artifact_workflow_run_schema_invalid")
        if workflow_run.get("id") != run_id:
            raise EvidenceBlocked("artifact_run_binding_mismatch")
        digest = artifact.get("digest")
        if digest != "sha256:" + expected_sha256:
            raise EvidenceBlocked("github_artifact_digest_mismatch")
        raw = self.transport.artifact_zip(artifact_id, self.repository)
        if len(raw) > MAX_ARTIFACT:
            raise EvidenceBlocked("artifact_size_limit")
        actual = hashlib.sha256(raw).hexdigest()
        if actual != expected_sha256:
            raise EvidenceBlocked("downloaded_artifact_digest_mismatch")
        manifest = None
        try:
            with zipfile.ZipFile(BytesIO(raw)) as zf:
                infos = zf.infolist()
                if len(infos) > MAX_ZIP_MEMBERS:
                    raise EvidenceBlocked("artifact_zip_member_count_limit")
                names = [info.filename for info in infos]
                if len(set(names)) != len(names):
                    raise EvidenceBlocked("artifact_zip_duplicate_member")
                total_uncompressed = 0
                for info in infos:
                    if info.file_size < 0 or info.compress_size < 0:
                        raise EvidenceBlocked("artifact_zip_invalid_size")
                    total_uncompressed += info.file_size
                    if total_uncompressed > MAX_ZIP_UNCOMPRESSED:
                        raise EvidenceBlocked("artifact_zip_uncompressed_size_limit")
                    if info.file_size:
                        if info.compress_size == 0:
                            raise EvidenceBlocked("artifact_zip_invalid_compression_ratio")
                        ratio = info.file_size / info.compress_size
                        if ratio > MAX_ZIP_COMPRESSION_RATIO:
                            raise EvidenceBlocked("artifact_zip_compression_ratio_limit")
                candidates = [info for info in infos
                              if info.filename.endswith("evidence-manifest.json")]
                if len(candidates) > 1:
                    raise EvidenceBlocked("artifact_manifest_missing_or_ambiguous")
                if expected_manifest_sha is not None and len(candidates) != 1:
                    raise EvidenceBlocked("artifact_manifest_missing_or_ambiguous")
                if candidates:
                    manifest_info = candidates[0]
                    if manifest_info.file_size > MAX_MANIFEST_BYTES:
                        raise EvidenceBlocked("artifact_manifest_size_limit")
                    if expected_manifest_sha is not None:
                        manifest = json.loads(
                            zf.read(manifest_info).decode("utf-8", errors="strict"),
                            object_pairs_hook=_unique_json_object,
                            parse_constant=_reject_json_constant,
                        )
                        if not isinstance(manifest, dict) or manifest.get("schema_version") != "MX-ATOM-CONTROLLER-CI-EVIDENCE-1":
                            raise EvidenceBlocked("artifact_manifest_schema_invalid")
        except EvidenceBlocked:
            raise
        except (zipfile.BadZipFile, UnicodeDecodeError, ValueError, OSError, RuntimeError):
            raise EvidenceBlocked("artifact_manifest_invalid") from None
        if expected_manifest_sha is not None:
            if manifest.get("tested_implementation_sha") != expected_manifest_sha:
                raise EvidenceBlocked("artifact_tested_sha_mismatch")
            if expected_event_binding is not None:
                if not isinstance(expected_event_binding, dict):
                    raise EvidenceBlocked("expected_event_binding_invalid")
                for key, value in expected_event_binding.items():
                    if manifest.get(key) != value:
                        raise EvidenceBlocked("artifact_event_binding_mismatch")
        return ArtifactEvidence(
            artifact_id=artifact_id, run_id=run_id, name=artifact["name"],
            expired=False, github_digest=digest, downloaded_sha256=actual,
            size_in_bytes=len(raw),
        )

    def build_evidence_manifest(self, *, pr_run: PRRunEvidence,
                                jobs: list[dict],
                                artifact: ArtifactEvidence | None,
                                test_execution: Mapping[str, Any] | None = None) -> dict:
        controller_pass = bool(
            artifact and jobs and pr_run.run_conclusion == "success"
        )
        execution_pass = False
        if isinstance(test_execution, Mapping):
            executed = test_execution.get("executed")
            passed = test_execution.get("passed")
            failed = test_execution.get("failed")
            errors = test_execution.get("errors")
            skipped = test_execution.get("skipped")
            tested_sha = test_execution.get("tested_sha")
            execution_pass = (
                type(executed) is int and executed > 0 and
                type(passed) is int and passed == executed and
                type(failed) is int and failed == 0 and
                type(errors) is int and errors == 0 and
                type(skipped) is int and skipped == 0 and
                tested_sha == pr_run.pr_head_sha
            )
        return {
            "schema_version": "MX-ATOM-LIVE-GITHUB-EVIDENCE-1",
            "repository": pr_run.repository,
            "pr": {
                "number": pr_run.pr_number, "state": pr_run.pr_state,
                "head_sha": pr_run.pr_head_sha, "base_sha": pr_run.pr_base_sha,
                "synthetic_merge_sha": pr_run.expected_merge_sha,
            },
            "workflow_run": {
                "id": pr_run.run_id, "event": pr_run.run_event,
                "head_sha": pr_run.run_head_sha,
                "conclusion": pr_run.run_conclusion,
            },
            "jobs": jobs,
            "artifact": asdict(artifact) if artifact else None,
            "controller_verdict": "PASS" if controller_pass else "BLOCKED",
            "test_execution_verdict": "PASS" if execution_pass else "NOT_VERIFIED",
            "test_execution": dict(test_execution) if isinstance(test_execution, Mapping) else None,
            "secrets_accessed": False,
            "automatic_merge": False,
        }
