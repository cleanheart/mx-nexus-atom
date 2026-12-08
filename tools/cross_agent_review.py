"""Each admitted reviewer critiques every other admitted model's Arabic/ATOM lesson."""
import datetime, hashlib, json, os, pathlib, re, sys, time, urllib.request

ROOT=pathlib.Path("output/inputs")
SLOT=os.environ["REVIEWER_SLOT"]
MODEL=os.environ["REVIEW_MODEL"]
OUT=pathlib.Path("output/reviews")/("reviewer-"+SLOT+".json")
OUT.parent.mkdir(parents=True,exist_ok=True)

def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def wait_for_server(seconds=120):
    for _ in range(seconds):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8080/health",timeout=2) as response:
                if json.loads(response.read(10000).decode()).get("status")=="ok":
                    return
        except (OSError,ValueError,TimeoutError):
            pass
        time.sleep(1)
    raise RuntimeError("review_model_server_not_ready")

def ask(prompt):
    body={"model":"mx-peer-reviewer","messages":[{"role":"user","content":prompt}],
          "stream":False,"temperature":0.1,"max_tokens":520}
    request=urllib.request.Request(
        "http://127.0.0.1:8080/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json"},method="POST")
    with urllib.request.urlopen(request,timeout=150) as response:
        payload=json.loads(response.read(300000).decode())
    value=payload["choices"][0]["message"]["content"]
    if not isinstance(value,str) or not value.strip():
        raise RuntimeError("empty_peer_review")
    return value.strip()

def parse_json(raw):
    try:
        return json.loads(raw)
    except ValueError:
        match=re.search(r"\{.*\}",raw,re.S)
        if not match:
            raise RuntimeError("review_not_json")
        return json.loads(match.group(0))

def load_agents():
    result=[]
    for path in sorted(ROOT.glob("mx-agent-*/agent-*.json")):
        try:
            item=json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if item.get("admission_status")=="ADMITTED" and item.get("status")=="responded":
            result.append(item)
    return result

def main():
    reviewers=load_agents()
    reviewer=next((x for x in reviewers if x.get("agent_id")=="MXA-"+SLOT),None)
    record={
        "reviewer_agent_id":"MXA-"+SLOT,"reviewer_model":MODEL,
        "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status":"blocked","reviews":[]
    }
    try:
        if not reviewer:
            raise RuntimeError("reviewer_not_admitted_or_no_valid_lesson")
        if reviewer.get("model_identifier")!=MODEL:
            raise RuntimeError("reviewer_model_identity_mismatch")
        builders=[x for x in reviewers if x.get("agent_id")!=reviewer.get("agent_id")
                  and x.get("model_identifier")!=reviewer.get("model_identifier")]
        record["eligible_builder_count"]=len(builders)
        if not builders:
            record["status"]="no_distinct_admitted_peers"
            OUT.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")
            print(json.dumps({"reviewer":record["reviewer_agent_id"],"status":record["status"]}))
            return 0
        wait_for_server()
        for builder in builders:
            prompt=(
                "بسم الله. You are an independent MX-ATOM reviewer. Critique the other model's "
                "actual lesson, not your own. Do not merely praise it or write a new tutorial. "
                "Review Nahw, Sarf, Fasaaha, Balagha, Mantiq, the formal/mathematical encoding, "
                "and the compiler analogy. Check that Qur'anic text is not called code, tafsir "
                "is kept separate, qira'at/provenance are not invented, and numerical claims "
                "are not treated as proof without reproducible evidence. Check ATOM is described "
                "as a native programming language, not a Python/JS DSL. Identify one exact claim "
                "quoted verbatim from the builder, one substantive counterexample, and one "
                "falsifiable test. State uncertainties and whether the bounded commitment is "
                "actionable. Then teach the builder with a concise corrected explanation, one "
                "teach-back exercise, its answer key and 1-3 knowledge topic tags. Explain why "
                "the lesson is right or wrong; do not merely vote. Return JSON only with keys: builder_claim (exact quote), "
                "assessment (correct|incorrect|mixed|unclear), specific_counterexample, "
                "falsifiable_test, lesson_quality_issues (array), commitment_assessment, "
                "confidence (0..1 or short text), reviewer_recommendation "
                "(ACCEPT_LESSON|REVISE_LESSON|REJECT_LESSON), teaching_note, learner_exercise, "
                "answer_key, knowledge_topics (array).\n\nBUILDER_ID: "
                +str(builder.get("agent_id"))+"\nBUILDER_MODEL: "
                +str(builder.get("model_identifier"))+"\nBUILDER_RESPONSE_SHA256: "
                +str(builder.get("response_sha256"))+"\nBUILDER LESSON:\n"
                +str(builder.get("response",""))[:6500]
            )
            raw=ask(prompt)
            critique=parse_json(raw)
            required={"builder_claim","assessment","specific_counterexample","falsifiable_test",
                      "lesson_quality_issues","commitment_assessment","confidence",
                      "reviewer_recommendation","teaching_note","learner_exercise",
                      "answer_key","knowledge_topics"}
            if not required.issubset(critique):
                raise RuntimeError("review_missing_required_fields:"+str(builder.get("agent_id")))
            if critique["assessment"] not in {"correct","incorrect","mixed","unclear"}:
                raise RuntimeError("invalid_assessment:"+str(builder.get("agent_id")))
            if critique["reviewer_recommendation"] not in {
                "ACCEPT_LESSON","REVISE_LESSON","REJECT_LESSON"
            }:
                raise RuntimeError("invalid_recommendation:"+str(builder.get("agent_id")))
            claim=str(critique["builder_claim"]).strip()
            if len(claim)<12 or claim.casefold() not in str(builder.get("response","")).casefold():
                raise RuntimeError("claim_not_quoted:"+str(builder.get("agent_id")))
            if len(str(critique["specific_counterexample"]).strip())<15:
                raise RuntimeError("counterexample_not_substantive:"+str(builder.get("agent_id")))
            if len(str(critique["falsifiable_test"]).strip())<15:
                raise RuntimeError("test_not_falsifiable:"+str(builder.get("agent_id")))
            if not isinstance(critique["lesson_quality_issues"],list):
                raise RuntimeError("issues_not_array:"+str(builder.get("agent_id")))
            if not isinstance(critique["knowledge_topics"],list) or not critique["knowledge_topics"]:
                raise RuntimeError("knowledge_topics_missing:"+str(builder.get("agent_id")))
            for key in ("teaching_note","learner_exercise","answer_key"):
                if len(str(critique[key]).strip())<20:
                    raise RuntimeError(key+"_not_substantive:"+str(builder.get("agent_id")))
            record["reviews"].append({
                "builder_agent_id":builder.get("agent_id"),
                "builder_model":builder.get("model_identifier"),
                "builder_response_sha256":builder.get("response_sha256"),
                "review":critique,"raw_response_sha256":digest(raw),
                "distinct_model_review":True,"review_status":"VALIDATED"
            })
        record["status"]="complete"
    except Exception as exc:
        record["status"]="partial_or_failed"
        record["failure"]=type(exc).__name__+":"+str(exc)[:240]
    OUT.write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"reviewer":record["reviewer_agent_id"],"status":record["status"],
                      "reviews":len(record["reviews"]),"failure":record.get("failure")}))
    return 0 if record["status"] in {"complete","no_distinct_admitted_peers"} else 1

if __name__=="__main__":
    sys.exit(main())
