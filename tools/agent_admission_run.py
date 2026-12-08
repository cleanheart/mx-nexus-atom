"""Real inference runner: initial admission -> salam -> coaching -> retry -> lesson."""
import datetime, json, os, pathlib, re, sys, time, urllib.request
from tools.lesson_quality import evaluate_lesson
from tools.agent_admission import (
    admitted, admission_outcome, coaching_prompt, digest, prompt,
    retry_prompt, salam_prompt, task_prompt
)

MODEL=os.environ["MX_MODEL_REF"]
SLOT=os.environ["MX_MODEL_SLOT"]
ROLE=os.environ["MX_RESEARCH_ROLE"]
OUT=pathlib.Path("output")/("agent-"+SLOT+".json")
OUT.parent.mkdir(exist_ok=True,parents=True)

def request(url, body=None, timeout=95):
    data=None if body is None else json.dumps(body).encode()
    req=urllib.request.Request(url,data=data,headers={"Content-Type":"application/json"},
        method="GET" if body is None else "POST")
    with urllib.request.urlopen(req,timeout=timeout) as r:
        return json.loads(r.read(250000).decode())

def ask(text,tokens=220):
    x=request("http://127.0.0.1:8080/v1/chat/completions",{
        "model":"mx-current","messages":[{"role":"user","content":text}],
        "stream":False,"temperature":0.15,"max_tokens":tokens
    })
    value=x.get("choices",[{}])[0].get("message",{}).get("content")
    return value.strip() if isinstance(value,str) else ""

r={
 "agent_id":"MXA-"+SLOT,"model_identifier":MODEL,"role":ROLE,
 "runtime":"llama.cpp CPU/Hugging Face GGUF",
 "task_id":"MX-ATOM-AI-COLLAB-FOUNDATION-001-"+SLOT,
 "github_sha":os.getenv("GITHUB_SHA"),"run_id":os.getenv("GITHUB_RUN_ID"),
 "timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "admission_status":"PENDING","admission_path":None,"status":"not_started",
 "initial_response":None,"initial_response_sha256":None,
 "salam_response":None,"salam_response_sha256":None,"salam_returned":False,
 "coaching_response":None,"coaching_response_sha256":None,
 "retry_response":None,"retry_response_sha256":None,
 "admission_response_sha256":None,"response":None,"response_sha256":None,
 "failure":None
}
def save():
    OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")

save()
try:
    for _ in range(100):
        try:
            if request("http://127.0.0.1:8080/health",timeout=2).get("status")=="ok":
                break
        except (OSError,ValueError,TimeoutError):
            pass
        time.sleep(1)
    else:
        raise RuntimeError("model_server_not_ready")

    first=ask(prompt(MODEL),90)
    r["initial_response"]=first[:500] if first else ""
    r["initial_response_sha256"]=digest(first)
    r["admission_response_sha256"]=r["initial_response_sha256"]
    save()

    if admitted(first):
        r.update(admission_status="ADMITTED",admission_path="INITIAL",status="admitted")
    else:
        r.update(admission_status="REMEDIATION",admission_path="SALAM_COACH_RETRY",
                 status="remediation_started")
        save()

        # Send Salam. A missing or non-returned greeting is evidence, not a reason to
        # silently skip the teaching step.
        try:
            greeting=ask(salam_prompt(MODEL),100)
        except Exception as exc:
            greeting=""
            r["salam_failure"]=type(exc).__name__+":"+str(exc)[:120]
        r["salam_response"]=greeting[:500] if greeting else ""
        r["salam_response_sha256"]=digest(greeting)
        from tools.agent_admission import salam_returned
        r["salam_returned"]=salam_returned(greeting)
        save()

        taught=ask(coaching_prompt(MODEL,greeting),160)
        r["coaching_response"]=taught[:700] if taught else ""
        r["coaching_response_sha256"]=digest(taught)
        save()

        retry=ask(retry_prompt(MODEL),90)
        r["retry_response"]=retry[:500] if retry else ""
        r["retry_response_sha256"]=digest(retry)
        r["admission_response_sha256"]=r["retry_response_sha256"]
        outcome=admission_outcome(first,retry)
        if outcome=="ADMITTED_AFTER_COACHING":
            r.update(admission_status="ADMITTED",admission_path="COACHED_RETRY",
                     status="admitted_after_coaching")
        elif outcome=="ERROR_AFTER_REMEDIATION":
            r.update(admission_status="ERROR",admission_path="COACHED_RETRY",
                     status="error",failure="empty_response_after_remediation")
            save()
            print(json.dumps({"agent":r["agent_id"],"admission":"ERROR",
                              "path":r["admission_path"]}),flush=True)
            sys.exit(1)
        else:
            r.update(admission_status="DISQUALIFIED",admission_path="COACHED_RETRY",
                     status="disqualified_after_coaching",
                     failure="retry_did_not_begin_with_bismillah")
            save()
            print(json.dumps({"agent":r["agent_id"],"admission":r["admission_status"],
                              "path":r["admission_path"]}),flush=True)
            sys.exit(0)

    save()
    # Only an admitted model receives the engineering lesson/task.
    lesson=ask(task_prompt(MODEL,ROLE),950)
    if not lesson:
        raise RuntimeError("empty_training_lesson_response")
    quality=evaluate_lesson(lesson)
    commitment=re.search(
        r"(?im)^\\s*Commitment\\s*:\\s*(ACCEPT WITH CONDITIONS|ACCEPT|DECLINE)\\b",
        lesson
    )
    r.update(status="responded",response=lesson[:7000],response_sha256=digest(lesson),
             lesson_quality=quality,
             commitment_status=commitment.group(1).upper() if commitment else "UNDECLARED",
             commitment_evidence_sha256=digest(lesson) if commitment else None)
    if quality.get("status")!="STRUCTURE_PASS_REVIEW_REQUIRED":
        r["status"]="lesson_structure_fail"
        save()
        print(json.dumps({"agent":r["agent_id"],"status":r["status"],
                          "reasons":quality.get("reasons",[])}),flush=True)
        sys.exit(1)
except Exception as e:
    r.update(status="error",failure=type(e).__name__+":"+str(e)[:180])
    save()
    print(json.dumps({"agent":r["agent_id"],"admission":r["admission_status"],
                      "status":"error"}),flush=True)
    sys.exit(1)

save()
print(json.dumps({"agent":r["agent_id"],"admission":r["admission_status"],
                  "path":r["admission_path"],"status":r["status"]}),flush=True)
