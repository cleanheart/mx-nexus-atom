"""Two independent MX NEXUS research workers.

Run as separate OS processes:
  python -m control_plane.workers research
  python -m control_plane.workers verify
No mock or fallback answer is generated if the model endpoint is unavailable.
"""
from __future__ import annotations
import argparse, hashlib, json, os, time, urllib.error, urllib.request

API=os.environ.get("MX_CONTROL_API","http://127.0.0.1:8787").rstrip("/")
TOKEN=os.environ.get("MX_WORKER_TOKEN","")
MODEL=os.environ.get("MX_MODEL_REF","")
MODEL_URL=os.environ.get("MX_MODEL_ENDPOINT","http://127.0.0.1:8080/v1/chat/completions")

def call(method,path,payload=None,timeout=25):
    if not TOKEN: raise RuntimeError("MX_WORKER_TOKEN is required")
    data=None if payload is None else json.dumps(payload).encode()
    req=urllib.request.Request(API+path,data=data,method=method,
       headers={"Authorization":"Bearer "+TOKEN,"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=timeout) as res:
        raw=res.read(200_000)
    return json.loads(raw.decode())

def model_response(task):
    if not MODEL: raise RuntimeError("MX_MODEL_REF is required; no model identity may be invented")
    prompt=("You are the MX NEXUS research executor. Research task: "+task["task"]+
      "\nPinned source commit: "+task["source_sha"]+
      "\nReturn a concise research hypothesis, one falsifiable test, and known limitations. "
      "Do not claim tests ran. If evidence is insufficient, state that.")
    body={"model":"mx-current","messages":[{"role":"user","content":prompt}],
          "temperature":0.1,"max_tokens":350,"stream":False}
    req=urllib.request.Request(MODEL_URL,data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(req,timeout=100) as res: reply=json.loads(res.read(200_000).decode())
    text=reply["choices"][0]["message"]["content"]
    if not isinstance(text,str) or len(text.strip())<20: raise RuntimeError("empty_or_invalid_model_response")
    served=reply.get("model")
    if not isinstance(served,str) or not served: raise RuntimeError("served_model_identity_missing")
    return {"task_id":task["id"],"source_sha":task["source_sha"],"model_ref":MODEL,
      "served_model":served,"response":text.strip()[:6000],
      "response_sha256":hashlib.sha256(text.strip().encode()).hexdigest(),
      "created_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),
      "source":"configured_local_model_endpoint","paid_api_calls":0}

def run_research(once=False):
    wid="research-worker-1"
    while True:
        call("POST","/api/v1/workers/heartbeat",{"worker_id":wid,"role":"research","current_mission":None})
        claim=call("POST","/api/v1/workers/research/claim",{})
        task=claim.get("mission")
        if task:
            try:
                result=model_response(task)
                call("POST",f"/api/v1/missions/{task['id']}/research-result",{"result":result})
                print(json.dumps({"worker":wid,"mission":task["id"],"status":"awaiting_verification"}),flush=True)
            except Exception as exc:
                print(json.dumps({"worker":wid,"mission":task["id"],"status":"error","error":type(exc).__name__}),flush=True)
                raise
        elif once: return
        else: time.sleep(4)

def verify_result(task):
    try: result=json.loads(task["result_json"])
    except (KeyError,TypeError,json.JSONDecodeError): return {"verdict":"rejected","checks":["result_json_invalid"]}
    checks=[]
    response=result.get("response")
    checks.append("response_nonempty" if isinstance(response,str) and len(response.strip())>=20 else "response_invalid")
    checks.append("task_id_match" if result.get("task_id")==task["id"] else "task_id_mismatch")
    checks.append("source_sha_match" if result.get("source_sha")==task["source_sha"] else "source_sha_mismatch")
    checks.append("model_identity_present" if isinstance(result.get("model_ref"),str) and result["model_ref"] and isinstance(result.get("served_model"),str) and result["served_model"] else "model_identity_missing")
    expected=hashlib.sha256(response.strip().encode()).hexdigest() if isinstance(response,str) else ""
    checks.append("response_digest_match" if result.get("response_sha256")==expected else "response_digest_mismatch")
    checks.append("timestamp_present" if isinstance(result.get("created_utc"),str) and result["created_utc"] else "timestamp_missing")
    ok=all(x.endswith("_match") or x.endswith("_present") or x=="response_nonempty" for x in checks)
    return {"verdict":"verified" if ok else "rejected","checks":checks,
      "note":"Machine provenance checks only; semantic correctness still requires independent review and CI."}

def run_verify(once=False):
    wid="verification-worker-2"
    while True:
        call("POST","/api/v1/workers/heartbeat",{"worker_id":wid,"role":"verify","current_mission":None})
        claim=call("POST","/api/v1/workers/verify/claim",{})
        task=claim.get("mission")
        if task:
            verdict=verify_result(task)
            call("POST",f"/api/v1/missions/{task['id']}/verification",verdict)
            print(json.dumps({"worker":wid,"mission":task["id"],"status":verdict["verdict"],"checks":verdict["checks"]}),flush=True)
        elif once: return
        else: time.sleep(4)

def main():
    p=argparse.ArgumentParser();p.add_argument("role",choices=("research","verify"));p.add_argument("--once",action="store_true")
    a=p.parse_args()
    (run_research if a.role=="research" else run_verify)(a.once)
if __name__=="__main__":main()
