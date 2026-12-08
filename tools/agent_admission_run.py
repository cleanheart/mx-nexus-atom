"""Real inference runner: initial admission -> salam -> coaching -> retry -> lesson."""
import datetime, json, os, pathlib, sys, time, urllib.request
from tools.lesson_quality import evaluate_lesson
from tools.agent_admission import (
    admitted, admission_outcome, coaching_prompt, digest, prompt,
    retry_prompt, salam_prompt, task_prompt, commitment_status, lesson_repair_prompt
)
from tools.cleanheart import CLEANHEART_FIRST_LESSON, cleanheart_prompt, validate_plan, plan_evidence, plan_repair_prompt

MODEL=os.environ["MX_MODEL_REF"]
SLOT=os.environ["MX_MODEL_SLOT"]
ROLE=os.environ["MX_RESEARCH_ROLE"]
MISSION_ID=os.getenv("MX_MISSION_ID","MX-ATOM-AI-COLLAB-FOUNDATION-001")
RESEARCH_QUESTION=os.getenv("MX_RESEARCH_QUESTION","Develop the MX-ATOM AI collaboration network.")
OWNER_CONTEXT=os.getenv("MX_OWNER_CONTEXT","")
OUT=pathlib.Path("output")/("agent-"+SLOT+".json")
OUT.parent.mkdir(exist_ok=True,parents=True)

def request(url, body=None, timeout=180):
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
 "task_id":MISSION_ID+"-"+SLOT,
 "mission_id":MISSION_ID,
 "research_question":RESEARCH_QUESTION,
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

    initial_prompt=prompt(MODEL)
    if ROLE=="cleanheart-coordinator":
        initial_prompt += "\n\n"+CLEANHEART_FIRST_LESSON
    first=ask(initial_prompt,90)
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
    knowledge_path=os.getenv("MX_KNOWLEDGE_PACK_PATH","")
    knowledge_pack=""
    if knowledge_path and pathlib.Path(knowledge_path).is_file():
        knowledge_pack=pathlib.Path(knowledge_path).read_text(encoding="utf-8")[:1800]
    coordinator_plan=""
    plan_path=os.getenv("MX_CLEANHEART_PLAN_PATH","")
    if plan_path and pathlib.Path(plan_path).is_file():
        try:
            prior=json.loads(pathlib.Path(plan_path).read_text(encoding="utf-8"))
            coordinator_plan=json.dumps(prior.get("parsed_plan") or prior,
                                        ensure_ascii=False,indent=2)
        except (ValueError,OSError):
            coordinator_plan=pathlib.Path(plan_path).read_text(encoding="utf-8")[:1800]
    lesson=ask(task_prompt(
        MODEL,ROLE,mission_id=MISSION_ID,research_question=RESEARCH_QUESTION,
        owner_context=OWNER_CONTEXT,coordinator_plan=coordinator_plan,
        knowledge_pack=knowledge_pack
    ),1500)
    if not lesson:
        raise RuntimeError("empty_training_lesson_response")
    first_lesson=lesson
    quality=evaluate_lesson(lesson)
    repair_status="NOT_NEEDED"
    repair_response=""
    if quality.get("status")!="STRUCTURE_PASS_REVIEW_REQUIRED":
        repair_status="ATTEMPTED"
        repair_response=ask(
            lesson_repair_prompt(first_lesson,quality.get("reasons",[]),ROLE),1300
        )
        if repair_response:
            repaired_quality=evaluate_lesson(repair_response)
            if repaired_quality.get("status")=="STRUCTURE_PASS_REVIEW_REQUIRED":
                lesson=repair_response
                quality=repaired_quality
                repair_status="PASS"
            else:
                quality=repaired_quality
                repair_status="FAILED"
        else:
            repair_status="FAILED_EMPTY_RESPONSE"
    r.update(
        status="responded" if quality.get("status")=="STRUCTURE_PASS_REVIEW_REQUIRED" else "lesson_structure_fail",
        first_lesson_response=first_lesson[:7000],
        first_lesson_response_sha256=digest(first_lesson),
        lesson_repair_attempts=1 if repair_status!="NOT_NEEDED" else 0,
        lesson_repair_status=repair_status,
        lesson_repair_response=repair_response[:7000] if repair_response else None,
        lesson_repair_response_sha256=digest(repair_response) if repair_response else None,
        response=lesson[:9000],
        response_sha256=digest(lesson),
        lesson_quality=quality,
        knowledge_pack_sha256=digest(knowledge_pack) if knowledge_pack else None,
        coordinator_plan_sha256=digest(coordinator_plan) if coordinator_plan else None,
        commitment_status=commitment_status(lesson),
        commitment_evidence_sha256=digest(lesson) if commitment_status(lesson)!="UNDECLARED" else None
    )
    lesson_failed=r["status"]!="responded"
    if lesson_failed and ROLE!="cleanheart-coordinator":
        save()
        print(json.dumps({"agent":r["agent_id"],"status":r["status"],
                          "repair_status":repair_status,
                          "reasons":quality.get("reasons",[])}),flush=True)
        sys.exit(1)
    if ROLE=="cleanheart-coordinator":
        raw_plan=ask(cleanheart_prompt(
            MISSION_ID,RESEARCH_QUESTION,OWNER_CONTEXT,knowledge_pack
        ),1100)
        if not raw_plan:
            raise RuntimeError("cleanheart_plan_response_empty")
        initial_raw_plan=raw_plan
        def parse_plan_response(value):
            try:
                return json.loads(value)
            except ValueError:
                import re
                match=re.search(r"\{.*\}",value,re.S)
                if match:
                    try:
                        return json.loads(match.group(0))
                    except ValueError:
                        return None
                return None
        parsed=parse_plan_response(raw_plan)
        validation=validate_plan(parsed,MISSION_ID)
        plan_repair_status="NOT_NEEDED"
        if not validation["valid"]:
            plan_repair_status="ATTEMPTED"
            repaired_raw=ask(plan_repair_prompt(raw_plan,validation["reasons"],MISSION_ID,RESEARCH_QUESTION,OWNER_CONTEXT),900)
            if repaired_raw:
                repaired_parsed=parse_plan_response(repaired_raw)
                repaired_validation=validate_plan(repaired_parsed,MISSION_ID)
                if repaired_validation["valid"]:
                    raw_plan=repaired_raw
                    parsed=repaired_parsed
                    validation=repaired_validation
                    plan_repair_status="PASS"
                else:
                    raw_plan=repaired_raw
                    parsed=repaired_parsed
                    validation=repaired_validation
                    plan_repair_status="FAILED"
            else:
                plan_repair_status="FAILED_EMPTY_RESPONSE"
        evidence=plan_evidence(raw_plan,parsed,validation)
        evidence["initial_raw_response"]=initial_raw_plan
        evidence["initial_raw_response_sha256"]=digest(initial_raw_plan)
        evidence["repair_status"]=plan_repair_status
        cleanheart_dir=pathlib.Path("output/cleanheart")
        cleanheart_dir.mkdir(parents=True,exist_ok=True)
        (cleanheart_dir/"mission-plan.json").write_text(
            json.dumps(evidence,ensure_ascii=False,indent=2),encoding="utf-8"
        )
        r["cleanheart_plan_status"]=evidence["status"]
        r["cleanheart_plan_sha256"]=evidence["raw_response_sha256"]
        r["cleanheart_plan_valid"]=validation["valid"]
        r["cleanheart_plan_repair_status"]=plan_repair_status
        save()
    if lesson_failed:
        save()
        print(json.dumps({"agent":r["agent_id"],"status":r["status"],
                          "repair_status":repair_status,
                          "reasons":quality.get("reasons",[]),
                          "cleanheart_plan_status":r.get("cleanheart_plan_status")}),flush=True)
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
