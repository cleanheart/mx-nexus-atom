import hashlib
import json
import unittest
import zipfile
from io import BytesIO
from mx.github_controller import GitHubController, EvidenceBlocked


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
    commit_h={"sha":H}; commit_m={"sha":M}
    job={"id":91,"run_id":90,"name":"tests","status":"completed","conclusion":"success",
         "steps":[{"name":"checkout","status":"completed","conclusion":"success"}]}
    return {
      "/repos/cleanheart/mx-nexus-atom/pulls/7":pr,
      "/repos/cleanheart/mx-nexus-atom/actions/runs/90":run,
      f"/repos/cleanheart/mx-nexus-atom/commits/{H}":commit_h,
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
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/pulls/7"]["merge_commit_sha"]=None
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
    def test_artifact_download_digest(self):
        digest=hashlib.sha256(b"zip").hexdigest()
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"][ "artifacts"][0]["digest"]="sha256:"+digest
        result=self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=digest)
        self.assertEqual(result.downloaded_sha256,digest)
    def test_artifact_digest_mismatch_blocks(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=D)
    def test_artifact_missing_blocks(self):
        self.transport.mapping["/repos/cleanheart/mx-nexus-atom/actions/runs/90/artifacts?per_page=100"]["artifacts"]=[]
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_artifact(run_id=90,artifact_id=92,expected_sha256=D)
    def test_head_and_merge_must_differ(self):
        with self.assertRaises(EvidenceBlocked):
            self.controller().verify_pr_run(pr_number=7,run_id=90,
             expected_head_sha=H,expected_base_sha=B,expected_merge_sha=H)

if __name__=="__main__": unittest.main()
