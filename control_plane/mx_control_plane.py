"""MX NEXUS shared control-plane API (stdlib prototype with durable SQLite state).

Run behind an HTTPS reverse proxy in production. Keep owner/worker tokens server-side.
"""
from __future__ import annotations
import hashlib, hmac, json, os, re, sqlite3, threading, time, uuid
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from control_plane.github_automation import GitHubAutomation, GitHubAutomationError

DB_PATH = Path(os.environ.get("MX_CONTROL_DB", "var/mx-control.sqlite3"))
HOST = os.environ.get("MX_CONTROL_HOST", "127.0.0.1")
PORT = int(os.environ.get("MX_CONTROL_PORT", "8787"))
OWNER_TOKEN = os.environ.get("MX_OWNER_TOKEN", "")
WORKER_TOKEN = os.environ.get("MX_WORKER_TOKEN", "")
LOCK = threading.Lock()
KNOWN_AGENTS = [
    ("qwen25","Qwen 2.5 0.5B","syntax"),("qwenCoder","Qwen 2.5 Coder 0.5B","types"),
    ("qwen3","Qwen 3 0.6B","logic"),("smollm","SmolLM2 360M","evidence"),
    ("tinyllama","TinyLlama 1.1B","runtime"),("lfm2","LFM2 350M","security"),
    ("lfm25","LFM2.5 1.2B","interoperability"),("gemma3","Gemma 3 270M","counterexamples"),
    ("deepseekR1","DeepSeek R1 Distill Qwen 1.5B","semantics"),("granite","Granite 3.3 2B","verification")
] + [
    ("coordinator-agent","Coordinator Agent","mission-orchestration"),
    ("contract-architecture-agent","Contract / Architecture Agent","independent-specification-review"),
    ("implementation-agent","Implementation Agent","isolated-patch-preparation"),
    ("adversarial-verification-agent","Adversarial Verification Agent","independent-patch-verification"),
    ("chatgpt-external-reviewer","ChatGPT External Reviewer","external-review-not-runner")
]

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db=sqlite3.connect(DB_PATH, timeout=20)
    db.row_factory=sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""CREATE TABLE IF NOT EXISTS missions(
      id TEXT PRIMARY KEY, task TEXT NOT NULL, source_sha TEXT NOT NULL,
      status TEXT NOT NULL, created REAL NOT NULL, updated REAL NOT NULL,
      research_worker TEXT, verify_worker TEXT, result_json TEXT,
      result_sha256 TEXT, verification_json TEXT, error TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS heartbeats(
      worker_id TEXT PRIMARY KEY, role TEXT NOT NULL, last_seen REAL NOT NULL,
      current_mission TEXT)""")
    db.commit()
    return db

@contextmanager
def database():
    db=connect()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def safe_json(handler):
    try:
        length=int(handler.headers.get("Content-Length","0"))
        if length<1 or length>65536: raise ValueError("invalid_body_size")
        obj=json.loads(handler.rfile.read(length))
        if not isinstance(obj,dict): raise ValueError("object_required")
        return obj
    except (ValueError, json.JSONDecodeError):
        raise ValueError("invalid_json")

class Handler(BaseHTTPRequestHandler):
    server_version="MXNexusControl/0.1"
    def log_message(self, fmt, *args):
        # Avoid request headers or bearer tokens in logs.
        print("%s - %s"%(self.log_date_time_string(),fmt%args))
    def send_json(self, code, data):
        raw=json.dumps(data,ensure_ascii=False,separators=(",",":")).encode()
        self.send_response(code);self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(raw)));self.send_header("Cache-Control","no-store")
        self.end_headers();self.wfile.write(raw)
    def auth(self, role):
        supplied=self.headers.get("Authorization","")
        token=OWNER_TOKEN if role=="owner" else WORKER_TOKEN
        if not token or not supplied.startswith("Bearer ") or not hmac.compare_digest(supplied[7:],token):
            self.send_json(401,{"error":"unauthorized"});return False
        return True
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/health":
            self.send_json(200,{"ok":True,"service":"mx-nexus-control-plane"});return
        if path=="/api/v1/github/runs":
            if not self.auth("owner"): return
            if not os.environ.get("MX_GITHUB_TOKEN"):
                self.send_json(503,{"error":"github_integration_not_configured"});return
            try:
                query=parse_qs(urlparse(self.path).query)
                repo=query.get("repo",[""])[0]
                payload=GitHubAutomation().list_workflow_runs(repo,20)
                runs=payload.get("workflow_runs",[])
                self.send_json(200,{"runs":[{"id":x.get("id"),"name":x.get("name"),"status":x.get("status"),"conclusion":x.get("conclusion"),"head_branch":x.get("head_branch"),"head_sha":x.get("head_sha"),"html_url":x.get("html_url")} for x in runs]})
            except GitHubAutomationError as e:self.send_json(502,{"error":str(e)});return
            return
        if path=="/api/v1/agents":
            now=time.time()
            with database() as db:
                beats={r["worker_id"]:r for r in db.execute("SELECT * FROM heartbeats")}
            rows=[]
            for aid,name,role in KNOWN_AGENTS:
                hb=beats.get(aid)
                live=bool(hb and now-hb["last_seen"]<45)
                rows.append({"id":aid,"name":name,"role":role,
                  "status":"busy" if live and hb["current_mission"] else "active" if live else
                           "unverified" if aid in ("coordinator-agent","contract-architecture-agent","implementation-agent","adversarial-verification-agent","chatgpt-external-reviewer") else "not_connected",
                  "last_heartbeat":hb["last_seen"] if hb else None,
                  "current_task":hb["current_mission"] if hb else None})
            self.send_json(200,{"agents":rows,"generated_at":now});return
        agent_research=re.fullmatch(r"/api/v1/agents/([a-zA-Z0-9-]+)/research",path)
        if agent_research:
            if not self.auth("owner"): return
            agent_id=agent_research.group(1)
            aliases={"qwenCoder":"research-worker-1","adversarial-verification-agent":"verification-worker-2"}
            valid_ids={x[0] for x in KNOWN_AGENTS}|{"research-worker-1","verification-worker-2"}
            if agent_id not in valid_ids:
                self.send_json(404,{"error":"agent_not_found"});return
            worker_id=aliases.get(agent_id,agent_id)
            with database() as db:
                rows=db.execute("SELECT id,task,source_sha,status,created,updated,research_worker,verify_worker,result_json,result_sha256,verification_json FROM missions WHERE research_worker=? OR verify_worker=? ORDER BY created DESC LIMIT 100",(worker_id,worker_id)).fetchall()
            history=[]
            for row in rows:
                item=dict(row)
                for key in ("result_json","verification_json"):
                    if item.get(key):
                        try:item[key]=json.loads(item[key])
                        except (TypeError,ValueError):pass
                history.append(item)
            self.send_json(200,{"agent_id":agent_id,"count":len(history),"research":history});return
        match=re.fullmatch(r"/api/v1/missions/([a-f0-9-]{36})",path)
        if match:
            if not self.auth("owner"): return
            with database() as db: row=db.execute("SELECT * FROM missions WHERE id=?",(match.group(1),)).fetchone()
            if not row:self.send_json(404,{"error":"mission_not_found"});return
            self.send_json(200,dict(row));return
        self.send_json(404,{"error":"not_found"})
    def do_POST(self):
        path=urlparse(self.path).path
        if path=="/api/v1/github/branches":
            if not self.auth("owner"): return
            if not os.environ.get("MX_GITHUB_TOKEN"):
                self.send_json(503,{"error":"github_integration_not_configured"});return
            try: obj=safe_json(self)
            except ValueError as e:self.send_json(400,{"error":str(e)});return
            try:
                payload=GitHubAutomation().create_mirror_branch(obj.get("repo"),obj.get("branch"),obj.get("base_sha"))
                self.send_json(201,{"created":True,"ref":payload.get("ref"),"sha":payload.get("object",{}).get("sha")})
            except GitHubAutomationError as e:self.send_json(422,{"error":str(e)})
            return
        if path=="/api/v1/github/draft-pr":
            if not self.auth("owner"): return
            if not os.environ.get("MX_GITHUB_TOKEN"):
                self.send_json(503,{"error":"github_integration_not_configured"});return
            try: obj=safe_json(self)
            except ValueError as e:self.send_json(400,{"error":str(e)});return
            try:
                payload=GitHubAutomation().create_draft_pr(obj.get("repo"),obj.get("title"),obj.get("body",""),obj.get("head"),obj.get("base"))
                self.send_json(201,{"created":True,"number":payload.get("number"),"html_url":payload.get("html_url"),"draft":payload.get("draft")})
            except GitHubAutomationError as e:self.send_json(422,{"error":str(e)})
            return
        if path=="/api/v1/missions":
            if not self.auth("owner"): return
            try: obj=safe_json(self)
            except ValueError as e:self.send_json(400,{"error":str(e)});return
            task=obj.get("task");sha=obj.get("source_sha")
            if not isinstance(task,str) or not task.strip() or len(task)>1800 or not isinstance(sha,str) or not re.fullmatch(r"[0-9a-f]{40}",sha):
                self.send_json(422,{"error":"task_and_pinned_source_sha_required"});return
            mid=str(uuid.uuid4());now=time.time()
            with database() as db: db.execute("INSERT INTO missions(id,task,source_sha,status,created,updated) VALUES(?,?,?,?,?,?)",(mid,task.strip(),sha,"queued",now,now))
            self.send_json(201,{"mission_id":mid,"status":"queued"});return
        if path=="/api/v1/workers/heartbeat":
            if not self.auth("worker"):return
            try:obj=safe_json(self)
            except ValueError as e:self.send_json(400,{"error":str(e)});return
            wid,role=obj.get("worker_id"),obj.get("role")
            if wid not in ("research-worker-1","verification-worker-2") or role not in ("research","verify"):
                self.send_json(422,{"error":"unknown_worker_identity"});return
            with database() as db:db.execute("INSERT INTO heartbeats VALUES(?,?,?,?) ON CONFLICT(worker_id) DO UPDATE SET role=excluded.role,last_seen=excluded.last_seen,current_mission=excluded.current_mission",(wid,role,time.time(),obj.get("current_mission")))
            self.send_json(200,{"ok":True});return
        claim=re.fullmatch(r"/api/v1/workers/(research|verify)/claim",path)
        if claim:
            if not self.auth("worker"):return
            role=claim.group(1);wid="research-worker-1" if role=="research" else "verification-worker-2"
            with LOCK,connect() as db:
                status="queued" if role=="research" else "awaiting_verification"
                row=db.execute("SELECT * FROM missions WHERE status=? ORDER BY created LIMIT 1",(status,)).fetchone()
                if not row:self.send_json(200,{"mission":None});return
                col="research_worker" if role=="research" else "verify_worker"
                db.execute(f"UPDATE missions SET status=?,{col}=?,updated=? WHERE id=?",( "researching" if role=="research" else "verifying",wid,time.time(),row["id"]))
                row=db.execute("SELECT * FROM missions WHERE id=?",(row["id"],)).fetchone()
            self.send_json(200,{"mission":dict(row)});return
        result=re.fullmatch(r"/api/v1/missions/([a-f0-9-]{36})/(research-result|verification)",path)
        if result:
            if not self.auth("worker"):return
            try:obj=safe_json(self)
            except ValueError as e:self.send_json(400,{"error":str(e)});return
            mid,action=result.groups()
            with database() as db:
                row=db.execute("SELECT * FROM missions WHERE id=?",(mid,)).fetchone()
                if not row:self.send_json(404,{"error":"mission_not_found"});return
                if action=="research-result":
                    if row["status"]!="researching" or row["research_worker"]!="research-worker-1":
                        self.send_json(409,{"error":"invalid_worker_transition"});return
                    result_obj=obj.get("result")
                    if not isinstance(result_obj,dict):self.send_json(422,{"error":"result_object_required"});return
                    raw=json.dumps(result_obj,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
                    db.execute("UPDATE missions SET status='awaiting_verification',result_json=?,result_sha256=?,updated=? WHERE id=?",(raw.decode(),digest(raw),time.time(),mid))
                    db.commit()
                    self.send_json(200,{"status":"awaiting_verification","result_sha256":digest(raw)});return
                if row["status"]!="verifying" or row["verify_worker"]!="verification-worker-2":
                    self.send_json(409,{"error":"invalid_worker_transition"});return
                verdict=obj.get("verdict")
                if verdict not in ("verified","rejected"):self.send_json(422,{"error":"valid_verdict_required"});return
                report={"verdict":verdict,"checks":obj.get("checks",[]),"verified_at":time.time(),"verifier":"verification-worker-2"}
                db.execute("UPDATE missions SET status=?,verification_json=?,updated=? WHERE id=?",(verdict,json.dumps(report),time.time(),mid))
            self.send_json(200,{"status":verdict});return
        self.send_json(404,{"error":"not_found"})

if __name__=="__main__":
    if not OWNER_TOKEN or not WORKER_TOKEN:
        raise SystemExit("Set MX_OWNER_TOKEN and MX_WORKER_TOKEN before starting the API")
    print(f"MX NEXUS Control Plane listening on {HOST}:{PORT}",flush=True)
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
