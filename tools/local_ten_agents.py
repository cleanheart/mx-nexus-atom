"""Run ten separate LOCAL AI agent sessions against an actual local inference server.
One Qwen model shared by ten roles; NOT ten different underlying AI models.
Outputs are untrusted hypotheses, not verified findings.
"""
from __future__ import annotations
import datetime, hashlib, json, pathlib, time, urllib.request, urllib.error
from mx.free_researchers import ROLES

ENDPOINT="http://127.0.0.1:8080/v1/chat/completions"
HEALTH="http://127.0.0.1:8080/health"
MODEL_SOURCE="Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF:Q4_K_M"
EVIDENCE=("MX native `Int` currently evaluates [10**15]*9999+[2] as "
          "9999000000000000002. This exceeds signed Int64 and loses the last 2 "
          "if converted to IEEE-754 float. The interpreter uses Python exact ints. "
          "Question: how should the MX language define exact cross-runtime integer semantics?")

def request_json(url,data=None, timeout=90):
    req=urllib.request.Request(url,
         data=None if data is None else json.dumps(data).encode("utf-8"),
         headers={"Content-Type":"application/json"},
         method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req,timeout=timeout) as r:
        raw=r.read(250_000)
    return json.loads(raw.decode("utf-8"))

def await_server(seconds=50):
    for _ in range(seconds):
        try:
            obj=request_json(HEALTH,timeout=2)
            if obj.get("status")=="ok": return
        except (OSError,ValueError):
            pass
        time.sleep(1)
    raise RuntimeError("Local model inference server did not become ready")

def one(role,seat):
    prompt=(f"Agent seat {seat}, role {role}. Research MX ATOM language precision. "
      f"Evidence: {EVIDENCE} "
      "Give exactly: Risk: ..., Test: ..., Recommendation: ... . "
      "Do not assert a test ran or claim to be another model. Under 75 words.")
    body={"model":MODEL_SOURCE,"messages":[{"role":"system","content":
      "You are one independent role-prompt session of a shared open-source model. "
      "No source code execution or web access. Be precise and skeptical."},
      {"role":"user","content":prompt}],"max_tokens":110,"temperature":0.3,
      "stream":False}
    result=request_json(ENDPOINT,body,timeout=90)
    msg=result["choices"][0]["message"]["content"]
    if not isinstance(msg,str) or len(msg.strip())<15:
        raise RuntimeError("Empty or invalid local model result")
    return msg.strip()[:2000]

def main():
    out=pathlib.Path("output");out.mkdir(exist_ok=True)
    rows=[]
    report={"timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "actual_distinct_model_count":1,"model":MODEL_SOURCE,
            "ten_separate_role_sessions":True,
            "sessions":rows,"verified_model_responses":0,
            "source_evidence":EVIDENCE,
            "status":"partial","no_external_paid_api_calls":True}
    (out/"local_ten_agents.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    await_server()
    for seat,role in enumerate(ROLES,1):
        started=time.monotonic()
        item={"seat":seat,"role":role,"model":MODEL_SOURCE}
        try:
            response=one(role,seat)
            item["status"]="responded"
            item["response"]=response
            item["response_sha256"]=hashlib.sha256(response.encode()).hexdigest()
        except (OSError,ValueError,KeyError,IndexError,TypeError,RuntimeError) as exc:
            item["status"]="error"
            item["error"]=type(exc).__name__
        item["elapsed_seconds"]=round(time.monotonic()-started,2)
        rows.append(item)
        report["verified_model_responses"]=sum(r["status"]=="responded" for r in rows)
        report["status"]="complete" if report["verified_model_responses"]==10 else "partial"
        (out/"local_ten_agents.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
        print(f"Agent {seat}/{len(ROLES)}: {item['status']}",flush=True)
    print(json.dumps({"AI_role_responses":report["verified_model_responses"],
                      "distinct_models":1,"status":report["status"]}),flush=True)
    if report["verified_model_responses"]<10: raise SystemExit(1)
if __name__=="__main__":main()
