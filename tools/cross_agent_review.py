"""Independent lesson critique: admitted Agent 07 reviews admitted Agent 01."""
import datetime, hashlib, json, pathlib, sys, time, urllib.request

root=pathlib.Path("output/inputs")
out=pathlib.Path("output/cross-agent-review.json")
out.parent.mkdir(parents=True,exist_ok=True)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def wait_for_server(seconds=100):
    for _ in range(seconds):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8080/health",timeout=2) as h:
                if json.loads(h.read(10000).decode()).get("status")=="ok":
                    return
        except (OSError,ValueError,TimeoutError):
            pass
        time.sleep(1)
    raise RuntimeError("review_model_server_not_ready")

r={
 "status":"blocked","builder":"MXA-01","reviewer":"MXA-07",
 "reviewer_model":"LiquidAI/LFM2.5-1.2B-Instruct-GGUF:Q4_K_M",
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()
}
try:
    a=load(root/"mx-agent-01"/"agent-01.json")
    b=load(root/"mx-agent-07"/"agent-07.json")
    if a.get("admission_status")!="ADMITTED" or a.get("status")!="responded":
        raise RuntimeError("builder_not_admitted")
    if b.get("admission_status")!="ADMITTED" or b.get("status")!="responded":
        raise RuntimeError("reviewer_not_admitted")
    if a.get("model_identifier")==b.get("model_identifier"):
        raise RuntimeError("reviewer_not_distinct_model")
    r.update(
        builder_model=a["model_identifier"],reviewer_model=b["model_identifier"],
        builder_response_sha256=a["response_sha256"],
        reviewer_response_sha256=b["response_sha256"]
    )
    wait_for_server()
    prompt=(
      "বিসমিল্লাহ। তুমি MX-ATOM-এর স্বাধীন Lesson Reviewer। Builder-এর উত্তরটি "
      "মনোযোগ দিয়ে যাচাই করো; generic প্রশংসা বা নিজের আলাদা tutorial লিখবে না। "
      "ATOM একটি Native Programming Language, Python/JavaScript DSL নয়। "
      "এই rubric ধরে Builder-এর Lesson 1 যাচাই করো: "
      "(1) lexer source থেকে meaningful tokens তৈরি করে, অক্ষর কপি করে না; "
      "(2) parser AST তৈরি করে; "
      "(3) binding/scope ও type checking-এর অবস্থান সঠিক, type checking সাধারণত compile-time; "
      "(4) Typed Flow IR/CFG/lowering/bytecode/VM-এর ক্রম সঠিক; "
      "(5) উদাহরণটি বাস্তব ATOM syntax নাকি স্পষ্টভাবে চিহ্নিত pseudocode; "
      "(6) positive/negative test ও expected result পরীক্ষাযোগ্য কি না। "
      "Builder-এর উত্তর থেকে একটি নির্দিষ্ট claim হুবহু quote করো, অন্তত একটি বাস্তব "
      "counterexample দাও, এবং একটি falsifiable test লেখো। JSON ছাড়া কিছু লিখবে না। "
      "JSON keys: builder_claim (exact quote), assessment (correct|incorrect|mixed|unclear), "
      "specific_counterexample, falsifiable_test, lesson_quality_issues (array), confidence "
      "(number 0..1 or short text).\n\nBUILDER LESSON:\n"+a["response"]
    )
    body={"model":"mx-reviewer","messages":[{"role":"user","content":prompt}],
          "stream":False,"temperature":0.1,"max_tokens":420}
    req=urllib.request.Request(
        "http://127.0.0.1:8080/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json"},method="POST"
    )
    with urllib.request.urlopen(req,timeout=120) as h:
        payload=json.loads(h.read(300000).decode())
    raw=payload["choices"][0]["message"]["content"]
    if not isinstance(raw,str) or not raw.strip():
        raise RuntimeError("empty_critique")
    try:
        critique=json.loads(raw.strip())
    except ValueError:
        raise RuntimeError("review_not_structured_json")
    required={"builder_claim","assessment","specific_counterexample",
              "falsifiable_test","lesson_quality_issues","confidence"}
    if not required.issubset(critique):
        raise RuntimeError("review_missing_required_fields")
    if critique["assessment"] not in {"correct","incorrect","mixed","unclear"}:
        raise RuntimeError("review_invalid_assessment")
    claim=str(critique["builder_claim"]).strip()
    if len(claim)<12 or claim.casefold() not in a["response"].casefold():
        raise RuntimeError("review_claim_not_quoted_from_builder")
    if len(str(critique["specific_counterexample"]).strip())<15:
        raise RuntimeError("review_counterexample_not_substantive")
    if len(str(critique["falsifiable_test"]).strip())<15:
        raise RuntimeError("review_test_not_falsifiable")
    issues=critique["lesson_quality_issues"]
    if not isinstance(issues,list):
        raise RuntimeError("review_issues_not_array")
    r.update(
        status="reviewed",critique=critique,critique_raw=raw[:5000],
        critique_sha256=hashlib.sha256(raw.strip().encode()).hexdigest(),
        distinct_model_review=True,review_quality_gate="PASS_STRUCTURED_REVIEW",
        lesson_acceptance="REVIEWER_RECOMMENDED_ACCEPT" if critique["assessment"]=="correct" else "REVISION_REQUIRED"
    )
except Exception as e:
    r.update(status="review_quality_fail",failure=type(e).__name__+":"+str(e)[:180])
out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":r["status"],"reviewer":r["reviewer"],
                  "lesson_acceptance":r.get("lesson_acceptance")}),flush=True)
if r["status"]!="reviewed":
    sys.exit(1)
