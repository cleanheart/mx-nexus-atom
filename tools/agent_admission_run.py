"""Real inference: admission first, task only after ADMITTED."""
import datetime,json,os,pathlib,sys,time,urllib.request
from tools.agent_admission import admitted,digest,prompt
MODEL=os.environ["MX_MODEL_REF"];SLOT=os.environ["MX_MODEL_SLOT"];ROLE=os.environ["MX_RESEARCH_ROLE"]
OUT=pathlib.Path("output")/("agent-"+SLOT+".json");OUT.parent.mkdir(exist_ok=True,parents=True)
def request(url,body=None,timeout=95):
 data=None if body is None else json.dumps(body).encode()
 req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json"},method="GET" if body is None else "POST")
 with urllib.request.urlopen(req,timeout=timeout) as r:return json.loads(r.read(250000).decode())
def ask(text,tokens=220):
 x=request("http://127.0.0.1:8080/v1/chat/completions",{"model":"mx-current","messages":[{"role":"user","content":text}],"stream":False,"temperature":0.15,"max_tokens":tokens})
 s=x["choices"][0]["message"]["content"]
 if not isinstance(s,str) or not s.strip():raise RuntimeError("empty_response")
 return s.strip()
r={"agent_id":"MXA-"+SLOT,"model_identifier":MODEL,"role":ROLE,"runtime":"llama.cpp CPU/Hugging Face GGUF","task_id":None,"github_sha":os.getenv("GITHUB_SHA"),"run_id":os.getenv("GITHUB_RUN_ID"),"timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"admission_status":"PENDING","status":"not_started","admission_response_sha256":None,"response_sha256":None,"response":None,"failure":None}
def save():OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
save()
try:
 for _ in range(100):
  try:
   if request("http://127.0.0.1:8080/health",timeout=2).get("status")=="ok":break
  except (OSError,ValueError,TimeoutError):pass
  time.sleep(1)
 else:raise RuntimeError("model_server_not_ready")
 first=ask(prompt(MODEL),90);r["admission_response"]=first[:500];r["admission_response_sha256"]=digest(first)
 if not admitted(first):
  r.update(admission_status="DISQUALIFIED",status="disqualified",failure="first_visible_response_not_bismillah")
  save();print(json.dumps({"agent":r["agent_id"],"status":r["status"]}),flush=True);sys.exit(0)
 r["admission_status"]="ADMITTED"
 task=("MX-ATOM research task. Your runtime model identifier is "+MODEL+". State this identifier in your response. Role: "+ROLE+". Provide one specific claim, one counterexample or risk, and one falsifiable test. Do not claim code execution. Max 140 words.")
 answer=ask(task,240);r.update(status="responded",response=answer[:3000],response_sha256=digest(answer))
except Exception as e:
 r.update(status="error",failure=type(e).__name__+":"+str(e)[:160]);save();print(json.dumps({"agent":r["agent_id"],"status":"error"}),flush=True);sys.exit(1)
save();print(json.dumps({"agent":r["agent_id"],"admission":r["admission_status"],"status":r["status"]}),flush=True)
