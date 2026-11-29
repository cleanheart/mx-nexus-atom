"""Run exactly one real, distinct, open-weight model inference per CI job.

Trust boundary: research text is untrusted and never merged or executed.
The manifest is declared by the caller and the runtime loads the corresponding
GGUF repository. The model name printed here alone is not proof of an inference;
GitHub job logs and the server process are additional independent evidence.
"""
import datetime, hashlib, json, os, pathlib, sys, time, urllib.request, urllib.error

MODEL = os.environ["MX_MODEL_REF"]
ROLE = os.environ["MX_RESEARCH_ROLE"]
OUTPUT = pathlib.Path("output") / ("distinct-" + os.environ["MX_MODEL_SLOT"] + ".json")
OUTPUT.parent.mkdir(exist_ok=True,parents=True)

prompt = (
 "MX ATOM Language research, independent critique. You are the "+ROLE+". "
 "Current mathematical evidence: SUM_EVEN([10**15]*9999+[2]) = 9999000000000000002 "
 "as an exact integer in the Python reference implementation; it is larger than "
 "signed Int64 and cannot be represented exactly as IEEE-754 binary64. "
 "For the future ATOM language specification, propose one deterministic, testable "
 "semantic rule for exact integers and one counterexample. "
 "Use two brief lines: Rule: ... Test: ... . Do not claim you executed code. "
 "If uncertain, say so."
)

def request(url, body=None, timeout=8):
    data=None if body is None else json.dumps(body).encode("utf-8")
    req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json"},
                               method="GET" if body is None else "POST")
    with urllib.request.urlopen(req,timeout=timeout) as res:
        raw=res.read(220000)
    return json.loads(raw.decode("utf-8"))

def report(data):
    OUTPUT.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")

start=datetime.datetime.now(datetime.timezone.utc).isoformat()
result={
  "model_ref":MODEL,"role":ROLE,"slot":os.environ["MX_MODEL_SLOT"],
  "github_sha":os.getenv("GITHUB_SHA"),"run_id":os.getenv("GITHUB_RUN_ID"),
  "timestamp_utc":start,"source":"llama.cpp CPU localhost GGUF",
  "status":"not_started","paid_ai_api_calls":0
}
report(result)
try:
    for _ in range(100):
        try:
            health=request("http://127.0.0.1:8080/health",timeout=2)
            if health.get("status")=="ok":break
        except (TimeoutError,OSError,ValueError):
            pass
        time.sleep(1)
    else:
        raise RuntimeError("model_server_not_ready")
    user_prompt = ("/no_think\n" + prompt) if "Qwen3" in MODEL else prompt
    reply=request("http://127.0.0.1:8080/v1/chat/completions",
        {"model":"mx-current","messages":[{"role":"user","content":user_prompt}],
         "stream":False,"temperature":0.15,"max_tokens":350 if "Qwen3" in MODEL else 128},timeout=95)
    text=reply["choices"][0]["message"]["content"]
    if not isinstance(text,str) or len(text.strip()) < 15:
        raise RuntimeError("empty_model_response")
    result["status"]="responded"
    result["response"]=text.strip()[:2000]
    result["response_sha256"]=hashlib.sha256(text.strip().encode("utf-8")).hexdigest()
except Exception as exc:
    result["status"]="error"
    result["error_type"]=type(exc).__name__
    result["error"]=str(exc)[:150]
finally:
    report(result)
print(json.dumps({"slot":result["slot"],"model_ref":MODEL,"status":result["status"]}),flush=True)
if result["status"]!="responded":
    sys.exit(1)
