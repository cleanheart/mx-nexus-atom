"""Use admitted Agent 07 to produce a structured critique of Agent 01."""
import datetime,json,pathlib,urllib.request,hashlib,sys,time
root=pathlib.Path("output/inputs");out=pathlib.Path("output/cross-agent-review.json");out.parent.mkdir(parents=True,exist_ok=True)
def load(p):return json.loads(p.read_text(encoding="utf-8"))
def wait_for_server(seconds=100):
 for _ in range(seconds):
  try:
   with urllib.request.urlopen("http://127.0.0.1:8080/health",timeout=2) as h:
    if json.loads(h.read(10000).decode()).get("status")=="ok":return
  except (OSError,ValueError,TimeoutError):pass
  time.sleep(1)
 raise RuntimeError("review_model_server_not_ready")
r={"status":"blocked","builder":"MXA-01","reviewer":"MXA-07","reviewer_model":"LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q4_K_M","created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
try:
 a=load(root/"mx-agent-01"/"agent-01.json");b=load(root/"mx-agent-07"/"agent-07.json")
 if a.get("admission_status")!="ADMITTED" or a.get("status")!="responded":raise RuntimeError("builder_not_admitted")
 if b.get("admission_status")!="ADMITTED" or b.get("status")!="responded":raise RuntimeError("reviewer_not_admitted")
 r.update(builder_response_sha256=a["response_sha256"],reviewer_response_sha256=b["response_sha256"])
 wait_for_server()
 n=9999000000000000002
 facts={"int64_max":2**63-1,"binary64_consecutive_integer_limit":2**53,
        "target_integer":n,"target_exceeds_int64":n>2**63-1,
        "target_exact_in_binary64":int(float(n))==n,
        "binary64_round_trip":str(int(float(n)))}
 prompt=("বিসমিল্লাহ। You are an independent critic, not the builder. MX-ATOM is a native "
 "programming language. Do NOT restate a generic solution. Inspect the Builder Response and "
 "return JSON only with keys: builder_claim (quote one specific claim), assessment "
 "(correct|incorrect|mixed|unclear), specific_counterexample, falsifiable_test, confidence. "
 "If the builder makes no testable claim, state that explicitly. The exact arithmetic facts "
 "are supplied separately for deterministic comparison: Int64 max=9223372036854775807; "
 "binary64 consecutive exact integer limit=9007199254740992; target=9999000000000000002.\n"
 "BUILDER RESPONSE:\n"+a["response"])
 body={"model":"mx-reviewer","messages":[{"role":"user","content":prompt}],"stream":False,"temperature":0.1,"max_tokens":300}
 q=urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
 with urllib.request.urlopen(q,timeout=100) as h:x=json.loads(h.read(250000).decode())
 raw=x["choices"][0]["message"]["content"]
 if not isinstance(raw,str) or not raw.strip():raise RuntimeError("empty_critique")
 try:critique=json.loads(raw.strip())
 except ValueError:raise RuntimeError("review_not_structured_json")
 required={"builder_claim","assessment","specific_counterexample","falsifiable_test","confidence"}
 if not required.issubset(critique):raise RuntimeError("review_missing_required_fields")
 if critique["assessment"] not in {"correct","incorrect","mixed","unclear"}:raise RuntimeError("review_invalid_assessment")
 r.update(status="reviewed",critique=critique,critique_raw=raw[:3000],
          critique_sha256=hashlib.sha256(raw.strip().encode()).hexdigest(),
          deterministic_verification=facts,distinct_model_review=True,
          review_quality_gate="PASS_STRUCTURED_CRITIQUE")
except Exception as e:r.update(status="review_quality_fail",failure=type(e).__name__+":"+str(e)[:180])
out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":r["status"],"reviewer":r["reviewer"]}),flush=True)
if r["status"]!="reviewed":sys.exit(1)
