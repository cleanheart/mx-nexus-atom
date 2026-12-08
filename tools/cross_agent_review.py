"""Use admitted Agent 02 to critique Agent 01's response."""
import datetime,json,pathlib,urllib.request,hashlib,sys
root=pathlib.Path("output/inputs");out=pathlib.Path("output/cross-agent-review.json");out.parent.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_text(encoding="utf-8"))
r={"status":"blocked","builder":"MXA-01","reviewer":"MXA-02","reviewer_model":"Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF:Q4_K_M","created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
try:
 a=load(root/"mx-agent-01"/"agent-01.json");b=load(root/"mx-agent-02"/"agent-02.json")
 if a.get("admission_status")!="ADMITTED" or a.get("status")!="responded":raise RuntimeError("builder_not_admitted")
 if b.get("admission_status")!="ADMITTED" or b.get("status")!="responded":raise RuntimeError("reviewer_not_admitted")
 prompt="বিসমিল্লাহ। MX-ATOM Critic task: identify one counterexample, one unsupported claim and one falsifiable test in this untrusted proposal. Do not claim code execution.\n"+a["response"]
 body={"model":"mx-reviewer","messages":[{"role":"user","content":prompt}],"stream":False,"temperature":0.1,"max_tokens":260}
 q=urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
 with urllib.request.urlopen(q,timeout=100) as h:x=json.loads(h.read(250000).decode())
 answer=x["choices"][0]["message"]["content"]
 if not isinstance(answer,str) or not answer.strip():raise RuntimeError("empty_critique")
 r.update(status="reviewed",builder_response_sha256=a["response_sha256"],reviewer_response_sha256=b["response_sha256"],critique=answer.strip()[:3000],critique_sha256=hashlib.sha256(answer.strip().encode()).hexdigest(),distinct_model_review=True)
except Exception as e:r.update(status="error",failure=type(e).__name__+":"+str(e)[:160])
out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":r["status"]}),flush=True)
if r["status"]!="reviewed":sys.exit(1)
