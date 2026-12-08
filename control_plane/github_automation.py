"""Least-privilege GitHub REST operations for MX NEXUS.

This module deliberately exposes no merge, release, delete, or deployment method.
The token must exist only on the server/worker environment.
"""
from __future__ import annotations
import json, os, re, urllib.error, urllib.request

API="https://api.github.com"
class GitHubAutomationError(RuntimeError): pass

class GitHubAutomation:
    def __init__(self, token=None, opener=None):
        self.token=token if token is not None else os.environ.get("MX_GITHUB_TOKEN","")
        self.opener=opener
        if not self.token: raise GitHubAutomationError("server_side_github_token_required")
    def _request(self,method,path,body=None):
        data=None if body is None else json.dumps(body).encode()
        req=urllib.request.Request(API+path,data=data,method=method,headers={
          "Authorization":"Bearer "+self.token,"Accept":"application/vnd.github+json",
          "X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json"})
        try:
            if self.opener: raw=self.opener(req,timeout=20)
            else:
                with urllib.request.urlopen(req,timeout=20) as response: raw=response.read(500000)
            return json.loads(raw.decode())
        except (urllib.error.URLError,TimeoutError,OSError,ValueError,UnicodeError) as exc:
            raise GitHubAutomationError("github_request_failed") from exc
    @staticmethod
    def _repo(repo):
        if not isinstance(repo,str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo):
            raise GitHubAutomationError("invalid_repository")
        return repo
    def create_mirror_branch(self,repo,branch,base_sha):
        repo=self._repo(repo)
        if not isinstance(branch,str) or not branch.startswith("mirror/") or ".." in branch or not re.fullmatch(r"[A-Za-z0-9._/-]+",branch):
            raise GitHubAutomationError("mirror_branch_required")
        if not isinstance(base_sha,str) or not re.fullmatch(r"[0-9a-f]{40}",base_sha):
            raise GitHubAutomationError("pinned_base_sha_required")
        return self._request("POST",f"/repos/{repo}/git/refs",{"ref":"refs/heads/"+branch,"sha":base_sha})
    def create_draft_pr(self,repo,title,body,head,base):
        repo=self._repo(repo)
        if not isinstance(head,str) or not head.startswith("mirror/"):
            raise GitHubAutomationError("mirror_head_required")
        if not isinstance(base,str) or not base or head==base:
            raise GitHubAutomationError("valid_base_required")
        if not isinstance(title,str) or not title.strip() or len(title)>200:
            raise GitHubAutomationError("invalid_title")
        if not isinstance(body,str) or len(body)>20000:
            raise GitHubAutomationError("invalid_body")
        return self._request("POST",f"/repos/{repo}/pulls",{
          "title":title.strip(),"body":body,"head":head,"base":base,"draft":True})
    def list_workflow_runs(self,repo,per_page=20):
        repo=self._repo(repo)
        if type(per_page) is not int or not 1<=per_page<=100:
            raise GitHubAutomationError("invalid_page_size")
        return self._request("GET",f"/repos/{repo}/actions/runs?per_page={per_page}")
