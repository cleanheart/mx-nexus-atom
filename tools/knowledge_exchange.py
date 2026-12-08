"""Build a cautious peer-learning pack from admitted agents and distinct-model reviews."""
import datetime
import hashlib
import json
import pathlib

AGENT_ROOT=pathlib.Path("output/inputs")
REVIEW_ROOT=pathlib.Path("output/review-inputs")
OUT=pathlib.Path("output/knowledge-exchange")
OUT.mkdir(parents=True,exist_ok=True)

def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError,ValueError):
        return None

def collect_agents():
    rows=[]
    for path in sorted(AGENT_ROOT.glob("mx-agent-*/agent-*.json")):
        item=read_json(path)
        if item:
            rows.append(item)
    return rows

def collect_reviews():
    rows=[]
    for path in sorted(REVIEW_ROOT.glob("mx-agent-review-*/reviewer-*.json")):
        item=read_json(path)
        if item:
            rows.append(item)
    return rows

def build_knowledge_pack(agents,reviews,mission_id=""):
    by_id={x.get("agent_id"):x for x in agents}
    accepted={}
    disputed=[]
    for reviewer in reviews:
        reviewer_id=reviewer.get("reviewer_agent_id")
        reviewer_model=reviewer.get("reviewer_model")
        for item in reviewer.get("reviews",[]):
            if item.get("review_status")!="VALIDATED":
                continue
            builder_id=item.get("builder_agent_id")
            builder=by_id.get(builder_id)
            if not builder or builder.get("admission_status")!="ADMITTED" or builder.get("status")!="responded":
                continue
            if reviewer_id==builder_id or reviewer_model==builder.get("model_identifier"):
                continue
            critique=item.get("review",{})
            row={
                "reviewer_agent_id":reviewer_id,
                "reviewer_model":reviewer_model,
                "assessment":critique.get("assessment"),
                "recommendation":critique.get("reviewer_recommendation"),
                "teaching_note":critique.get("teaching_note"),
                "learner_exercise":critique.get("learner_exercise"),
                "answer_key":critique.get("answer_key"),
                "knowledge_topics":critique.get("knowledge_topics"),
                "counterexample":critique.get("specific_counterexample"),
                "falsifiable_test":critique.get("falsifiable_test"),
                "review_response_sha256":item.get("raw_response_sha256"),
            }
            if row["recommendation"]=="ACCEPT_LESSON" and row["assessment"]=="correct":
                accepted.setdefault(builder_id,[]).append(row)
            else:
                disputed.append({"builder_agent_id":builder_id,**row})
    resources=[]
    for builder_id,rows in sorted(accepted.items()):
        distinct={x["reviewer_model"] for x in rows if x.get("reviewer_model")}
        if len(distinct)<2:
            continue
        builder=by_id[builder_id]
        resources.append({
            "resource_id":"KX-"+hashlib.sha256(
                (builder_id+str(builder.get("response_sha256"))).encode()
            ).hexdigest()[:16].upper(),
            "topic":builder.get("role","general"),
            "teacher_candidate_agent_id":builder_id,
            "teacher_candidate_model":builder.get("model_identifier"),
            "source_response_sha256":builder.get("response_sha256"),
            "source_lesson":builder.get("response",""),
            "independent_reviewer_count":len(distinct),
            "reviews":rows,
            "status":"PEER_REVIEWED_TEACHER_CANDIDATE",
            "verification_boundary":"Not execution-verified; requires domain-specific test and Project Owner acceptance.",
            "safe_to_execute":False,
        })
    pack={
        "schema_version":"1.0.0",
        "mission_id":mission_id,
        "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "policy":{
            "teacher_selection":"At least two distinct model identities independently recommend ACCEPT_LESSON and assess the source as correct.",
            "status_meaning":"PEER_REVIEWED_TEACHER_CANDIDATE is provisional, not proof of truth or execution correctness.",
            "owner_approval_required":True,
            "untrusted_ai_output":True,
            "automatic_execution":False,
        },
        "teacher_candidates":resources,
        "disputed_or_revision_required":disputed,
        "resource_count":len(resources),
    }
    return pack


def render_knowledge_brief(pack,max_resources=5):
    """Render a compact, explicitly provisional teaching pack for the next mission."""
    lines=[
        "# MX-ATOM Peer-Learning Brief",
        "",
        "Status: provisional teaching material. Peer review is not proof of truth or execution correctness.",
        "Only candidates accepted by at least two distinct model identities are included below.",
        "A domain-specific test and Project Owner acceptance are still required.",
        "",
    ]
    resources=pack.get("teacher_candidates",[])[:max_resources]
    if not resources:
        lines.append("No teacher candidate met the two-distinct-model acceptance threshold in the previous run.")
    for resource in resources:
        lines.extend([
            "## "+str(resource.get("topic","general"))+" — "+str(resource.get("teacher_candidate_agent_id")),
            "Model: "+str(resource.get("teacher_candidate_model")),
            "Status: PEER_REVIEWED_TEACHER_CANDIDATE (not execution-verified)",
            "Source response SHA256: "+str(resource.get("source_response_sha256")),
        ])
        for review in resource.get("reviews",[])[:2]:
            lines.extend([
                "### Teaching note from "+str(review.get("reviewer_agent_id")),
                str(review.get("teaching_note",""))[:500],
                "Exercise: "+str(review.get("learner_exercise",""))[:300],
                "Answer key: "+str(review.get("answer_key",""))[:300],
                "Counterexample: "+str(review.get("counterexample",""))[:300],
                "Test: "+str(review.get("falsifiable_test",""))[:300],
            ])
        lines.append("")
    if pack.get("disputed_or_revision_required"):
        lines.append("## Disputed material to re-check")
        for item in pack["disputed_or_revision_required"][:5]:
            lines.append(
                "- "+str(item.get("builder_agent_id"))+" reviewed by "
                +str(item.get("reviewer_agent_id"))+": "
                +str(item.get("recommendation"))+" / "+str(item.get("assessment"))
                +"; "+str(item.get("counterexample",""))[:220]
            )
    return "\n".join(lines)+"\n"

def main():
    agents=collect_agents()
    reviews=collect_reviews()
    mission_ids={x.get("mission_id") for x in agents if x.get("mission_id")}
    mission_id=sorted(mission_ids)[0] if len(mission_ids)==1 else "MULTI_OR_UNKNOWN"
    pack=build_knowledge_pack(agents,reviews,mission_id)
    path=OUT/"knowledge-pack.json"
    path.write_text(json.dumps(pack,ensure_ascii=False,indent=2),encoding="utf-8")
    summary={
        "mission_id":mission_id,
        "agents":len(agents),
        "reviewer_runs":len(reviews),
        "teacher_candidate_count":len(pack["teacher_candidates"]),
        "disputed_review_count":len(pack["disputed_or_revision_required"]),
        "status":"PEER_LEARNING_PACK_CREATED" if pack["teacher_candidates"] else "NO_QUALIFIED_TEACHER_CANDIDATE",
        "knowledge_pack_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    (OUT/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
