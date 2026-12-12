"""Opt-in real GitHub read-only integration probe; never run by default."""
import os
import unittest
from mx.github_controller import GitHubController, ControllerError

@unittest.skipUnless(os.getenv("MX_GITHUB_LIVE_TEST") == "1",
                     "Live GitHub integration is explicitly opt-in")
class LiveGitHubControllerTests(unittest.TestCase):
    def test_live_repository_and_pr_reads(self):
        repo=os.environ["MX_GITHUB_REPOSITORY"]
        pr=int(os.environ["MX_GITHUB_PR_NUMBER"])
        controller=GitHubController(repo)
        result=controller.get_pr(pr)
        self.assertEqual(result["number"],pr)
        self.assertEqual(result["base"]["repo"]["full_name"],repo)
        # This is only an API connectivity/read test, not Live CI verification.
        self.assertIn(result["state"],{"open","closed"})

if __name__=="__main__": unittest.main()
