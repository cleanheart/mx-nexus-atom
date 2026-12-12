import json, unittest
from control_plane.github_automation import GitHubAutomation, GitHubAutomationError

class GitHubAutomationTests(unittest.TestCase):
    def setUp(self):
        self.calls=[]
        def opener(req,timeout):
            body=req.data.decode() if req.data else None
            self.calls.append((req.method,req.full_url,req.headers,body))
            return b'{"ok":true,"draft":true}'
        self.client=GitHubAutomation(token="server-only-test-token",opener=opener)
    def test_mirror_branch_creation_is_scoped(self):
        out=self.client.create_mirror_branch("cleanheart/mx-nexus-atom","mirror/test-branch","a"*40)
        self.assertTrue(out["ok"])
        method,url,headers,body=self.calls[-1]
        self.assertEqual(method,"POST")
        self.assertIn("/git/refs",url)
        self.assertIn("Bearer server-only-test-token",headers["Authorization"])
        self.assertEqual(json.loads(body)["ref"],"refs/heads/mirror/test-branch")
    def test_non_mirror_branch_rejected(self):
        with self.assertRaises(GitHubAutomationError):
            self.client.create_mirror_branch("cleanheart/mx-nexus-atom","main","a"*40)
    def test_unpinned_sha_rejected(self):
        with self.assertRaises(GitHubAutomationError):
            self.client.create_mirror_branch("cleanheart/mx-nexus-atom","mirror/x","latest")
    def test_pr_always_draft(self):
        self.client.create_draft_pr("cleanheart/mx-nexus-atom","Test PR","Audit only","mirror/test","main")
        self.assertTrue(json.loads(self.calls[-1][3])["draft"])
    def test_pr_requires_mirror_head(self):
        with self.assertRaises(GitHubAutomationError):
            self.client.create_draft_pr("cleanheart/mx-nexus-atom","Test PR","Audit only","main","main")
    def test_no_merge_or_delete_surface(self):
        self.assertFalse(hasattr(self.client,"merge_pull_request"))
        self.assertFalse(hasattr(self.client,"delete_branch"))
if __name__=="__main__":unittest.main()
