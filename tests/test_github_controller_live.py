"""Opt-in read-only end-to-end GitHub Actions evidence verification.

Default test discovery skips this module. Explicit opt-in requires a token with
read-only Contents, Pull requests, Actions and Commit access. Never logs tokens.
"""
import os
import unittest

from mx.github_controller import GitHubController


LIVE = os.getenv("MX_GITHUB_LIVE_TEST") == "1"


@unittest.skipUnless(LIVE, "Live GitHub integration is explicitly opt-in")
class LiveGitHubControllerTests(unittest.TestCase):
    def test_live_pr_run_jobs_artifact_and_manifest(self):
        repo = os.environ["MX_GITHUB_REPOSITORY"]
        pr_number = int(os.environ["MX_GITHUB_PR_NUMBER"])
        run_id = int(os.environ["MX_GITHUB_RUN_ID"])
        artifact_id = int(os.environ["MX_GITHUB_ARTIFACT_ID"])
        expected_head = os.environ["MX_GITHUB_EXPECTED_HEAD_SHA"]
        expected_base = os.environ["MX_GITHUB_EXPECTED_BASE_SHA"]
        expected_merge = os.environ["MX_GITHUB_EXPECTED_MERGE_SHA"]
        expected_digest = os.environ["MX_GITHUB_EXPECTED_ARTIFACT_SHA256"]

        controller = GitHubController(repo)
        pr = controller.get_pr(pr_number)
        self.assertEqual(pr["number"], pr_number)
        self.assertEqual(pr["head"]["sha"], expected_head)
        self.assertEqual(pr["base"]["sha"], expected_base)
        self.assertEqual(pr["base"]["repo"]["full_name"], repo)

        evidence = controller.verify_pr_run(
            pr_number=pr_number,
            run_id=run_id,
            expected_head_sha=expected_head,
            expected_base_sha=expected_base,
            expected_merge_sha=expected_merge,
        )
        self.assertEqual(evidence.expected_merge_sha, expected_merge)
        self.assertEqual(evidence.run_event, "pull_request")
        self.assertEqual(evidence.run_head_sha, expected_head)

        jobs = controller.verify_jobs_and_steps(run_id)
        self.assertTrue(jobs)
        self.assertTrue(all(job["conclusion"] == "success" for job in jobs))

        artifact = controller.verify_artifact(
            run_id=run_id,
            artifact_id=artifact_id,
            expected_sha256=expected_digest,
            expected_manifest_sha=expected_head,
            expected_event_binding={
                "event": "pull_request",
                "pr_number": pr_number,
                "pr_head_sha": expected_head,
                "pr_base_sha": expected_base,
                "synthetic_merge_sha": expected_merge,
                "run_id": run_id,
            },
        )
        self.assertEqual(artifact.downloaded_sha256, expected_digest)
        manifest = controller.build_evidence_manifest(
            pr_run=evidence, jobs=jobs, artifact=artifact
        )
        self.assertEqual(manifest["controller_verdict"], "PASS")
        self.assertFalse(manifest["secrets_accessed"])
        self.assertFalse(manifest["automatic_merge"])


if __name__ == "__main__":
    unittest.main()
