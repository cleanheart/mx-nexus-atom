import hashlib
import json
import unittest
import zipfile
import os
import urllib.error
from email.message import Message
from io import BytesIO
from unittest.mock import patch
from mx.github_controller import GitHubController, EvidenceBlocked, UrllibTransport, ControllerError


H="1"*40; B="2"*40; M="3"*40; D="a"*64

class FakeTransport:
    def __init__(self, mapping, artifact=b"zip"):
        self.mapping=mapping; self.artifact=artifact
    def json(self, path):
        if path not in self.mapping: raise RuntimeError("missing_fake_response")
        return self.mapping[path]
    def artifact_zip(self, artifact_id, repository): return self.artifact

def fixtures():
    pr={"number":7,"state":"open","head":{"sha":H},
        "base":{"sha":B,"repo":{"full_name":"cleanheart/mx-nexus-atom"}},
        "merge_commit_sha":M}
    run={"id":90,"repository":{"full_name":"cleanheart/mx-nexus-atom"},
         "event":"pull_request","head_sha":H,"status":"completed","conclusion":"success",
         "pull_requests":[{"number":7,"head":{"sha":H},"base":{"sha":B}}]}
    commit_h={"sha":H}; commit_b={"sha":B}; commit_m={"sha":M}
    job={"id":91,"run_id":90,"name":"tests","status":"completed","conclusion":"success",
         "steps":[{"name":"checkout","status":"completed","conclusion":"success"}]}
    return {
      "/repos/cleanheart/mx-nexus-atom/pulls/7":pr,
      "/repos/cleanheart/mx-nexus-atom/actions/runs/90":run,
      f"/repos/cleanheart/mx-nexus-atom/commits/{H}":commit_h,
      f"/repos/cleanheart/mx-nexus-atom/commits/{B}":commit_b,
      f"/repos/cleanheart/mx-nexus-atom/commits/{M}":commit_m,
      "/repos/cleanheart/mx-nexus-atom/actions/runs/90/jobs?per_page=100":
        {"total_count":1,"jobs":[job]},
      "/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100":
        {"total_count":1,"artifacts":[{"id":92,"name":"evidence","expired":False,
         "digest":"sha256:"+D,"workflow_run":{"id":90}}]}
    }

class ControllerFakeTests(unittest.TestCase):
    def setUp(self): self.transport=FakeTransport(fixtures(), b"zip")
    def controller(self): return GitHubController("cleanheart/mx-nexus-atom", self.transport)
    def test_exact_pr_run_binding(self):
        result=self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
        self.assertEqual(result.run_head_sha,H)
        self.assertEqual(result.pr_head_sha,H)
    def test_expected_merge_sha_is_preserved(self):
        result=self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
        self.assertEqual(result.expected_merge_sha,M)
        self.assertNotEqual(result.pr_head_sha,result.expected_merge_sha)

    def test_wrong_synthetic_merge_sha_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha="4"*40)

    def test_missing_pr_merge_sha_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/pulls/7"]["merge_commit_sha"]=None
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)

    def test_malformed_pr_response_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/pulls/7"]="not-an-object"
        with self.assertRaises(EvidenceBlocked):
            self.controller().get_pr(7)

    def test_malformed_pr_association_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["pull_requests"]=[None]
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)

    def test_malformed_job_entry_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/jobs?per_page=100"]={"total_count":1,"jobs":[None]}
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_jobs_and_steps(90)

    def test_missing_expected_sha_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=None,expected_base_sha=B,expected_merge_sha=M)

    def test_wrong_base_sha_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha="4"*40,expected_merge_sha=M)

    def test_missing_pr_association_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["pull_requests"]=[]
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)

    def test_wrong_pr_association_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["pull_requests"][0]["number"]=8
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)

    def test_stale_run_head_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["head_sha"]="4"*40
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)

    def test_wrong_event_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["event"]="push"
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
    def test_ambiguous_pr_association_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["pull_requests"].append(
            {"number":8,"head":{"sha":H},"base":{"sha":B}})
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
    def test_wrong_head_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha="4"*40,expected_base_sha=B,expected_merge_sha=M)
    def test_run_sha_is_pr_head_not_synthetic_merge(self):
        result=self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
        self.assertEqual(result.run_head_sha,H)

    def test_failed_run_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90"]["conclusion"]="failure"
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)

    def test_event_manifest_binding(self):
        buf=BytesIO()
        manifest={"schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
          "tested_implementation_sha":H,"event":"pull_request",
          "pr_number":7,"pr_head_sha":H,"pr_base_sha":B,
          "synthetic_merge_sha":M}
        with zipfile.ZipFile(buf,"w") as zf:
            zf.writestr("evidence-manifest.json",json.dumps(manifest))
        raw=buf.getvalue()
        digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        result=self.controller().verify_artifact(run_id=90,artifact_id=92,
          expected_sha256=digest,expected_manifest_sha=H,
          expected_event_binding={"event":"pull_request","pr_number":7,
            "pr_head_sha":H,"pr_base_sha":B,"synthetic_merge_sha":M})
        self.assertEqual(result.downloaded_sha256,digest)

    def test_steps_required_and_successful(self):
        jobs=self.controller().verify_jobs_and_steps(90,{"checkout"})
        self.assertEqual(jobs[0]["conclusion"],"success")
    def test_missing_required_step_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_jobs_and_steps(90,{"upload-artifact"})

    def test_optional_skipped_step_is_allowed(self):
        steps=self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/jobs?per_page=100"]["jobs"][0]["steps"]
        steps.append({"name":"optional-live-check","status":"completed","conclusion":"skipped"})
        jobs=self.controller().verify_jobs_and_steps(90,{"checkout"})
        self.assertEqual(jobs[0]["conclusion"],"success")

    def test_required_skipped_step_blocks(self):
        steps=self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/jobs?per_page=100"]["jobs"][0]["steps"]
        steps.append({"name":"upload-artifact","status":"completed","conclusion":"skipped"})
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_jobs_and_steps(90,{"checkout","upload-artifact"})
    def test_artifact_download_digest(self):
        digest=self._install_zip_artifact([("runner.log","verified")])
        result=self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)
        self.assertEqual(result.downloaded_sha256,digest)

    def test_zip_limits_apply_without_expected_manifest_sha(self):
        digest=self._install_zip_artifact([
            ("evidence-manifest.json",json.dumps({
                "schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
                "tested_implementation_sha":H,
                "padding":"x"*70_000
            }),zipfile.ZIP_STORED)
        ])
        with self.assertRaisesRegex(EvidenceBlocked,"artifact_manifest_size_limit"):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)

    def test_invalid_zip_blocks_without_expected_manifest_sha(self):
        raw=b"not-a-zip"
        digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        with self.assertRaisesRegex(EvidenceBlocked,"artifact_manifest_invalid"):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)

    def test_artifact_size_limit_is_enforced_after_transport(self):
        raw=b"1234"
        digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        with patch("mx.github_controller.MAX_ARTIFACT",3):
            with self.assertRaisesRegex(EvidenceBlocked,"artifact_size_limit"):
                self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)
    def test_artifact_digest_mismatch_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=D)
    def test_artifact_missing_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"]=[]
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=D)
    def test_missing_job_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/jobs?per_page=100"]={"total_count":0,"jobs":[]}
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_jobs_and_steps(90)

    def test_failed_step_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/jobs?per_page=100"]["jobs"][0]["steps"][0]["conclusion"]="failure"
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_jobs_and_steps(90)

    def test_expired_artifact_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["expired"]=True
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=D)

    def test_manifest_tampering_blocks(self):
        buf=BytesIO()
        manifest={"schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
          "tested_implementation_sha":H,"event":"push","pr_number":7,
          "pr_head_sha":H,"pr_base_sha":B,"synthetic_merge_sha":M,"run_id":90}
        with zipfile.ZipFile(buf,"w") as zf:
            zf.writestr("evidence-manifest.json",json.dumps(manifest))
        raw=buf.getvalue(); digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,
              expected_sha256=digest,expected_manifest_sha=H,
              expected_event_binding={"event":"pull_request","pr_number":7,
                "pr_head_sha":H,"pr_base_sha":B,"synthetic_merge_sha":M,"run_id":90})

    def test_duplicate_manifest_json_key_blocks(self):
        buf=BytesIO()
        raw_manifest='{"schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1","schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1","tested_implementation_sha":"'+H+'"}'
        with zipfile.ZipFile(buf,"w") as zf:
            zf.writestr("evidence-manifest.json",raw_manifest)
        raw=buf.getvalue(); digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,
              expected_sha256=digest,expected_manifest_sha=H)

    def test_missing_token_blocks(self):
        with self.assertRaises(ControllerError):
            UrllibTransport("")

    def test_api_403_and_404_are_sanitized(self):
        class ForbiddenOpener:
            def __init__(self, code): self.code=code
            def open(self, request, timeout):
                raise urllib.error.HTTPError(request.full_url,self.code,"blocked",Message(),None)
        for code in (403,404):
            with self.subTest(code=code):
                transport=UrllibTransport("dummy-token",opener=ForbiddenOpener(code))
                with self.assertRaisesRegex(ControllerError,f"github_http_{code}"):
                    transport.json("/repos/cleanheart/mx-nexus-atom")

    def test_api_timeout_blocks(self):
        class TimeoutOpener:
            def open(self, request, timeout):
                raise urllib.error.URLError(TimeoutError("timeout"))
        transport=UrllibTransport("dummy-token",opener=TimeoutOpener())
        with self.assertRaisesRegex(ControllerError,"github_transport_failure_or_timeout"):
            transport.json("/repos/cleanheart/mx-nexus-atom")

    def test_redirect_host_violation_blocks(self):
        class RedirectOpener:
            def open(self, request, timeout):
                headers=Message(); headers["Location"]="https://evil.example/steal"
                raise urllib.error.HTTPError(request.full_url,302,"redirect",headers,None)
        transport=UrllibTransport("dummy-token",opener=RedirectOpener())
        with self.assertRaisesRegex(ControllerError,"artifact_redirect_host_not_allowed"):
            transport.artifact_zip(92,"cleanheart/mx-nexus-atom")

    def test_allowed_artifact_redirect_does_not_forward_authorization(self):
        class Response:
            status=200
            headers=Message()
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def read(self,limit): return b"archive"
            def geturl(self): return "https://assets.blob.core.windows.net/archive"
        class RedirectOpener:
            def __init__(self): self.calls=[]
            def open(self,request,timeout):
                self.calls.append(request)
                if len(self.calls)==1:
                    headers=Message(); headers["Location"]="https://assets.blob.core.windows.net/archive"
                    raise urllib.error.HTTPError(request.full_url,302,"redirect",headers,None)
                return Response()
        opener=RedirectOpener()
        transport=UrllibTransport("dummy-token",opener=opener)
        self.assertEqual(transport.artifact_zip(92,"cleanheart/mx-nexus-atom"),b"archive")
        first_headers=dict((k.title(),v) for k,v in opener.calls[0].header_items())
        second_headers=dict((k.title(),v) for k,v in opener.calls[1].header_items())
        self.assertIn("Authorization",first_headers)
        self.assertNotIn("Authorization",second_headers)


    def _install_zip_artifact(self, entries):
        buf=BytesIO()
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as zf:
            for entry in entries:
                name,payload=entry[:2]
                compression=entry[2] if len(entry)>2 else zipfile.ZIP_DEFLATED
                zf.writestr(name,payload,compress_type=compression)
        raw=buf.getvalue()
        digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        return digest

    def test_api_json_duplicate_keys_rejected(self):
        class Response:
            status=200
            headers=Message()
            def __init__(self,body): self.body=body
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def read(self,limit): return self.body
            def geturl(self): return "https://api.github.com/repos/cleanheart/mx-nexus-atom"
        class Opener:
            def __init__(self,body): self.body=body
            def open(self,request,timeout): return Response(self.body)
        transport=UrllibTransport("dummy-token",opener=Opener(b'{"ok":true,"ok":false}'))
        with self.assertRaisesRegex(ControllerError,"github_json_invalid"):
            transport.json("/repos/cleanheart/mx-nexus-atom")

    def test_api_json_non_finite_numbers_rejected(self):
        class Response:
            status=200
            headers=Message()
            def __init__(self,body): self.body=body
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def read(self,limit): return self.body
            def geturl(self): return "https://api.github.com/repos/cleanheart/mx-nexus-atom"
        class Opener:
            def __init__(self,body): self.body=body
            def open(self,request,timeout): return Response(self.body)
        for token in (b'{"value":NaN}',b'{"value":Infinity}',b'{"value":-Infinity}'):
            with self.subTest(token=token):
                transport=UrllibTransport("dummy-token",opener=Opener(token))
                with self.assertRaisesRegex(ControllerError,"github_json_invalid"):
                    transport.json("/repos/cleanheart/mx-nexus-atom")


    def test_artifact_download_byte_limit_blocks(self):
        class Response:
            status=200
            headers=Message()
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def read(self,limit): return b"1234"
            def geturl(self): return "https://api.github.com/repos/cleanheart/mx-nexus-atom/actions/artifacts/92/zip"
        class Opener:
            def open(self,request,timeout): return Response()
        transport=UrllibTransport("dummy-token",opener=Opener())
        with self.assertRaisesRegex(ControllerError,"artifact_size_limit"):
            transport.artifact_zip(92,"cleanheart/mx-nexus-atom",max_bytes=3)

    def test_zip_member_count_limit_blocks(self):
        digest=self._install_zip_artifact(
            [(f"member-{i}.txt","x") for i in range(129)] +
            [("evidence-manifest.json",json.dumps({
                "schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
                "tested_implementation_sha":H
            }))]
        )
        with self.assertRaisesRegex(EvidenceBlocked,"artifact_zip_member_count_limit"):
            self.controller().verify_artifact(run_id=90,artifact_id=92,
                expected_sha256=digest,expected_manifest_sha=H)

    def test_zip_compression_ratio_limit_blocks(self):
        digest=self._install_zip_artifact([
            ("evidence-manifest.json",json.dumps({
                "schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
                "tested_implementation_sha":H
            })),
            ("high-ratio.txt","A"*200_000),
        ])
        with self.assertRaisesRegex(EvidenceBlocked,"artifact_zip_compression_ratio_limit"):
            self.controller().verify_artifact(run_id=90,artifact_id=92,
                expected_sha256=digest,expected_manifest_sha=H)

    def test_manifest_size_limit_blocks(self):
        digest=self._install_zip_artifact([
            ("evidence-manifest.json",json.dumps({
                "schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
                "tested_implementation_sha":H,
                "padding":"x"*70_000
            }),zipfile.ZIP_STORED)
        ])
        with self.assertRaisesRegex(EvidenceBlocked,"artifact_manifest_size_limit"):
            self.controller().verify_artifact(run_id=90,artifact_id=92,
                expected_sha256=digest,expected_manifest_sha=H)

    def test_zip_uncompressed_size_limit_blocks(self):
        digest=self._install_zip_artifact([
            ("evidence-manifest.json",json.dumps({
                "schema_version":"MX-ATOM-CONTROLLER-CI-EVIDENCE-1",
                "tested_implementation_sha":H
            })),
            ("payload.bin",os.urandom(32*1024*1024+1),zipfile.ZIP_STORED),
        ])
        with self.assertRaisesRegex(EvidenceBlocked,"artifact_zip_uncompressed_size_limit"):
            self.controller().verify_artifact(run_id=90,artifact_id=92,
                expected_sha256=digest,expected_manifest_sha=H)

    def test_controller_evidence_pass_does_not_imply_test_execution_pass(self):
        raw=b"verified artifact"
        digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        pr_run=self.controller().verify_pr_run(pr_number=7,run_id=90,
            expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
        jobs=self.controller().verify_jobs_and_steps(90,{"checkout"})
        artifact=self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)
        manifest=self.controller().build_evidence_manifest(
            pr_run=pr_run,jobs=jobs,artifact=artifact)
        self.assertEqual(manifest["controller_verdict"],"PASS")
        self.assertEqual(manifest["test_execution_verdict"],"NOT_VERIFIED")

    def test_test_execution_pass_requires_exact_sha_and_zero_skips(self):
        raw=b"verified artifact"
        digest=hashlib.sha256(raw).hexdigest()
        self.transport.artifact=raw
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"][0]["digest"]="sha256:"+digest
        pr_run=self.controller().verify_pr_run(pr_number=7,run_id=90,
            expected_head_sha=H,expected_base_sha=B,expected_merge_sha=M)
        jobs=self.controller().verify_jobs_and_steps(90,{"checkout"})
        artifact=self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)
        evidence={"tested_sha":H,"executed":12,"passed":12,"failed":0,"errors":0,"skipped":0}
        manifest=self.controller().build_evidence_manifest(
            pr_run=pr_run,jobs=jobs,artifact=artifact,test_execution=evidence)
        self.assertEqual(manifest["controller_verdict"],"PASS")
        self.assertEqual(manifest["test_execution_verdict"],"PASS")
        evidence["tested_sha"]=B
        mismatch=self.controller().build_evidence_manifest(
            pr_run=pr_run,jobs=jobs,artifact=artifact,test_execution=evidence)
        self.assertEqual(mismatch["test_execution_verdict"],"NOT_VERIFIED")

    def test_head_and_merge_must_differ(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=H)

if __name__=="__main__": unittest.main()
