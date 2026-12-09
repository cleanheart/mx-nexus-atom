import json, os, tempfile, threading, unittest, urllib.error, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from control_plane import mx_control_plane as api
from control_plane.workers import verify_result

class ControlPlaneFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        api.DB_PATH=Path(cls.tmp.name)/"test.sqlite3"
        api.OWNER_TOKEN="test-owner-token"
        api.WORKER_TOKEN="test-worker-token"
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),api.Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.base="http://127.0.0.1:"+str(cls.server.server_address[1])
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=3);cls.tmp.cleanup()
    def request(self,method,path,body=None,token=None):
        data=None if body is None else json.dumps(body).encode()
        headers={"Content-Type":"application/json"}
        if token:headers["Authorization"]="Bearer "+token
        req=urllib.request.Request(self.base+path,data=data,headers=headers,method=method)
        try:
            with urllib.request.urlopen(req,timeout=5) as r:return r.status,json.loads(r.read())
        except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
    def test_two_worker_end_to_end(self):
        status,created=self.request("POST","/api/v1/missions",{"task":"Review ATOM integer semantics","source_sha":"a"*40},api.OWNER_TOKEN)
        self.assertEqual(status,201);mid=created["mission_id"]
        status,claim=self.request("POST","/api/v1/workers/research/claim",{},api.WORKER_TOKEN)
        self.assertEqual(status,200);self.assertEqual(claim["mission"]["id"],mid)
        result={"task_id":mid,"source_sha":"a"*40,"model_ref":"vendor/model:Q4","served_model":"mx-current",
          "response":"Hypothesis and falsifiable test are described here.","response_sha256":""
        }
        import hashlib
        result["response_sha256"]=hashlib.sha256(result["response"].encode()).hexdigest()
        result["created_utc"]="2026-12-09T00:00:00Z"
        status,submitted=self.request("POST",f"/api/v1/missions/{mid}/research-result",{"result":result},api.WORKER_TOKEN)
        self.assertEqual(status,200);self.assertEqual(submitted["status"],"awaiting_verification")
        status,verify_claim=self.request("POST","/api/v1/workers/verify/claim",{},api.WORKER_TOKEN)
        self.assertEqual(status,200)
        self.assertIsInstance(json.loads(verify_claim["mission"]["result_json"]),dict,msg=repr(verify_claim["mission"].get("result_json")))
        verdict=verify_result(verify_claim["mission"])
        self.assertEqual(verdict["verdict"],"verified",msg=repr(verdict))
        status,done=self.request("POST",f"/api/v1/missions/{mid}/verification",verdict,api.WORKER_TOKEN)
        self.assertEqual(status,200);self.assertEqual(done["status"],"verified")
        status,history=self.request("GET","/api/v1/agents/research-worker-1/research",token=api.OWNER_TOKEN)
        self.assertEqual(status,200);self.assertEqual(history["count"],1)
        self.assertEqual(history["research"][0]["id"],mid)
        self.assertEqual(history["research"][0]["result_json"]["model_ref"],"vendor/model:Q4")
        self.assertEqual(history["research"][0]["verification_json"]["verdict"],"verified")
    def test_agent_history_requires_owner_auth(self):
        status,body=self.request("GET","/api/v1/agents/research-worker-1/research")
        self.assertEqual(status,401);self.assertEqual(body["error"],"unauthorized")
    def test_owner_auth_required(self):
        status,body=self.request("POST","/api/v1/missions",{"task":"x","source_sha":"a"*40})
        self.assertEqual(status,401);self.assertEqual(body["error"],"unauthorized")
    def test_bad_source_sha_rejected(self):
        status,body=self.request("POST","/api/v1/missions",{"task":"x","source_sha":"not-a-commit"},api.OWNER_TOKEN)
        self.assertEqual(status,422)
    def test_unverified_five_seats_never_active_without_heartbeat(self):
        status,body=self.request("GET","/api/v1/agents")
        self.assertEqual(status,200)
        external=[x for x in body["agents"] if x["id"] in ("coordinator-agent","contract-architecture-agent","implementation-agent","adversarial-verification-agent","chatgpt-external-reviewer")]
        self.assertEqual(len(external),5)
        self.assertTrue(all(x["status"]=="unverified" for x in external))
    def test_github_runs_endpoint_requires_server_token(self):
        old=os.environ.pop("MX_GITHUB_TOKEN",None)
        try:
            status,body=self.request("GET","/api/v1/github/runs?repo=cleanheart/mx-nexus-atom",token=api.OWNER_TOKEN)
            self.assertEqual(status,503)
            self.assertEqual(body["error"],"github_integration_not_configured")
        finally:
            if old is not None:os.environ["MX_GITHUB_TOKEN"]=old
    def test_github_branch_endpoint_requires_server_token(self):
        old=os.environ.pop("MX_GITHUB_TOKEN",None)
        try:
            status,body=self.request("POST","/api/v1/github/branches",{"repo":"cleanheart/mx-nexus-atom","branch":"mirror/test","base_sha":"a"*40},api.OWNER_TOKEN)
            self.assertEqual(status,503)
        finally:
            if old is not None:os.environ["MX_GITHUB_TOKEN"]=old
    def test_verifier_rejects_digest_tampering(self):
        result={"id":"12345678-1234-1234-1234-123456789abc","source_sha":"a"*40,
          "result_json":json.dumps({"task_id":"12345678-1234-1234-1234-123456789abc","source_sha":"a"*40,
          "model_ref":"vendor/model","served_model":"mx-current","response":"A valid enough response text.",
          "response_sha256":"0"*64,"created_utc":"now"})}
        verdict=verify_result(result)
        self.assertEqual(verdict["verdict"],"rejected")
        self.assertIn("response_digest_mismatch",verdict["checks"])

if __name__=="__main__":unittest.main()
