"""Deterministically summarizes agent statements and cross-review; never auto-accepts."""
import datetime, json, os, pathlib, statistics
from collections import Counter

AGENT_ROOT=pathlib.Path("output/inputs")
REVIEW_ROOT=pathlib.Path("output/review-inputs")
OUT=pathlib.Path("output/consensus")
OUT.mkdir(parents=True,exist_ok=True)

def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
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

def summarize_builder(builder_id,reviews):
    selected=[]
    for reviewer in reviews:
        for row in reviewer.get("reviews",[]):
            if row.get("builder_agent_id")==builder_id and row.get("review_status")=="VALIDATED":
                selected.append({
                    "reviewer":reviewer.get("reviewer_agent_id"),
                    "assessment":row["review"].get("assessment"),
                    "recommendation":row["review"].get("reviewer_recommendation"),
                    "counterexample":row["review"].get("specific_counterexample"),
                    "test":row["review"].get("falsifiable_test"),
                    "issues":row["review"].get("lesson_quality_issues"),
                    "raw_response_sha256":row.get("raw_response_sha256")
                })
    assessments={x["assessment"] for x in selected}
    recommendations={x["recommendation"] for x in selected}
    if not selected:
        status="NO_INDEPENDENT_REVIEW"
    elif len(assessments)>1 or len(recommendations)>1:
        status="REVIEW_DISAGREEMENT"
    elif recommendations=={"ACCEPT_LESSON"}:
        status="REVIEWERS_CONVERGED_ACCEPT_RECOMMENDATION"
    elif recommendations=={"REVISE_LESSON"}:
        status="REVIEWERS_CONVERGED_REVISION_REQUIRED"
    elif recommendations=={"REJECT_LESSON"}:
        status="REVIEWERS_CONVERGED_REJECT_RECOMMENDATION"
    else:
        status="REVIEW_UNRESOLVED"
    return {"builder_agent_id":builder_id,"review_count":len(selected),
            "collective_review_status":status,"individual_reviews":selected,
            "owner_acceptance_required":True}


def build_registry_snapshot(base_registry,agents,builder_summaries,run_id,head_sha):
    """Create a run-specific registry snapshot; never writes back to tracked registry."""
    import copy
    snapshot=copy.deepcopy(base_registry)
    by_id={x.get("agent_id"):x for x in agents}
    reviews_by_id={x.get("builder_agent_id"):x for x in builder_summaries}
    for model in snapshot.get("models",[]):
        item=by_id.get(model.get("agent_id"))
        if not item:
            continue
        admission=item.get("admission_status","UNKNOWN")
        task_status=item.get("status","UNKNOWN")
        model["admission_status"]=admission
        model["latest_task_id"]=item.get("task_id")
        model["latest_response_sha256"]=item.get("response_sha256")
        model["latest_admission"]={
            "run_id":run_id,
            "head_sha":head_sha,
            "mission_id":item.get("mission_id"),
            "task_id":item.get("task_id"),
            "admission_status":admission,
            "admission_path":item.get("admission_path"),
            "initial_response_sha256":item.get("initial_response_sha256"),
            "salam_response_sha256":item.get("salam_response_sha256"),
            "coaching_response_sha256":item.get("coaching_response_sha256"),
            "retry_response_sha256":item.get("retry_response_sha256"),
            "response_sha256":item.get("response_sha256"),
        }
        model["test_review_status"]=task_status.upper()
        model["remediation_status"]={
            "lesson_repair":item.get("lesson_repair_status","NOT_RUN"),
            "plan_repair":item.get("cleanheart_plan_repair_status","NOT_APPLICABLE"),
        }
        review=reviews_by_id.get(model.get("agent_id"))
        if review:
            model["test_review_status"]=review.get("collective_review_status")
            model["latest_review_count"]=review.get("review_count",0)
        else:
            model["latest_review_count"]=0
        failure=item.get("failure")
        if failure or admission=="DISQUALIFIED" or task_status in {"error","lesson_structure_fail"}:
            history=model.setdefault("failure_history",[])
            history.append({
                "run_id":run_id,"head_sha":head_sha,"task_id":item.get("task_id"),
                "admission_status":admission,"task_status":task_status,
                "failure":failure,
                "lesson_repair_status":item.get("lesson_repair_status"),
            })
        model["latest_plan_status"]=item.get("cleanheart_plan_status")
    snapshot["last_run_id"]=run_id
    snapshot["last_head_sha"]=head_sha
    snapshot["last_mission_id"]=next(
        (x.get("mission_id") for x in agents if x.get("mission_id")),None
    )
    snapshot["registry_snapshot_type"]="RUN_EVIDENCE_SNAPSHOT_NOT_CANONICAL"
    return snapshot

def main():
    agents=collect_agents()
    reviewers=collect_reviews()
    by_id={x.get("agent_id"):x for x in agents}
    agent_rows=[]
    for item in agents:
        agent_rows.append({
            "agent_id":item.get("agent_id"),
            "model_identifier":item.get("model_identifier"),
            "task_id":item.get("task_id"),
            "mission_id":item.get("mission_id"),
            "admission_status":item.get("admission_status"),
            "admission_path":item.get("admission_path"),
            "first_lesson_response_sha256":item.get("first_lesson_response_sha256"),
            "lesson_repair_response_sha256":item.get("lesson_repair_response_sha256"),
            "task_status":item.get("status"),
            "response_sha256":item.get("response_sha256"),
            "lesson_quality":item.get("lesson_quality"),
            "commitment_status":item.get("commitment_status","UNDECLARED"),
            "commitment_evidence_sha256":item.get("commitment_evidence_sha256"),
            "cleanheart_plan_status":item.get("cleanheart_plan_status"),
            "cleanheart_plan_sha256":item.get("cleanheart_plan_sha256"),
            "cleanheart_plan_valid":item.get("cleanheart_plan_valid"),
            "cleanheart_plan_repair_status":item.get("cleanheart_plan_repair_status"),
            "lesson_repair_status":item.get("lesson_repair_status"),
            "failure":item.get("failure")
        })
    builder_summaries=[summarize_builder(x.get("agent_id"),reviewers) for x in agents
                       if x.get("admission_status")=="ADMITTED" and x.get("status")=="responded"]
    admission_counts=dict(Counter(x.get("admission_status","UNKNOWN") for x in agents))
    task_counts=dict(Counter(x.get("status","UNKNOWN") for x in agents))
    admitted=admission_counts.get("ADMITTED",0)
    declined=admission_counts.get("DISQUALIFIED",0)
    pending=admission_counts.get("PENDING",0)
    admission_errors=admission_counts.get("ERROR",0)
    task_errors=task_counts.get("error",0)
    lesson_structure_failures=task_counts.get("lesson_structure_fail",0)
    commitments={key:sum(1 for x in agents if x.get("commitment_status","UNDECLARED")==key)
                 for key in ("ACCEPT","ACCEPT WITH CONDITIONS","DECLINE","UNDECLARED")}
    report={
        "schema_version":"1.0.0",
        "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "interpretation":"Deterministic evidence summary only; no semantic truth or owner acceptance is inferred.",
        "agent_count":len(agents),"admitted_count":admitted,
        "disqualified_count":declined,"pending_admission_count":pending,
        "admission_error_count":admission_errors,
        "task_error_count":task_errors,
        "lesson_structure_fail_count":lesson_structure_failures,
        "admission_status_counts":admission_counts,
        "task_status_counts":task_counts,
        "commitment_counts":commitments,
        "agent_records":agent_rows,
        "reviewer_run_count":len(reviewers),
        "reviewer_complete_count":sum(1 for x in reviewers if x.get("status")=="complete"),
        "reviewer_failed_or_partial_count":sum(1 for x in reviewers if x.get("status")=="partial_or_failed"),
        "reviewer_records":[{"reviewer":x.get("reviewer_agent_id"),
                             "model":x.get("reviewer_model"),
                             "status":x.get("status"),
                             "reviews":len(x.get("reviews",[])),
                             "failure":x.get("failure")} for x in reviewers],
        "builder_consensus":builder_summaries,
        "cleanheart_coordinator":next((row for row in agent_rows if row.get("agent_id")=="MXA-11"),None),
        "overall_status":"EVIDENCE_COLLECTED_OWNER_REVIEW_REQUIRED",
        "production_or_main_changes_authorized":False
    }
    (OUT/"consensus.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    base_registry=json.loads(pathlib.Path("agents/registry.json").read_text(encoding="utf-8"))
    registry_snapshot=build_registry_snapshot(
        base_registry,agents,builder_summaries,
        os.getenv("GITHUB_RUN_ID",""),os.getenv("GITHUB_SHA","")
    )
    (OUT/"registry-snapshot.json").write_text(
        json.dumps(registry_snapshot,ensure_ascii=False,indent=2),encoding="utf-8"
    )
    lines=[
        "# MX-ATOM AI Collaboration — Evidence Consensus",
        "",
        f"- Agents with artifacts: {len(agents)}",
        f"- Admission statuses: {admission_counts}",
        f"- Task statuses: {task_counts}",
        f"- Lesson structure failures: {lesson_structure_failures}; task errors: {task_errors}",
        f"- Commitments: {commitments}",
        f"- Reviewer jobs with artifacts: {len(reviewers)}",
        f"- Completed reviewers: {report['reviewer_complete_count']}; partial/failed: {report['reviewer_failed_or_partial_count']}",
        "",
        "## Individual agent records"
    ]
    for row in agent_rows:
        lines.append(f"- {row['agent_id']} ({row['model_identifier']}): admission={row['admission_status']}; task={row['task_status']}; commitment={row['commitment_status']}; response_sha256={row['response_sha256']}; failure={row['failure']}")
    lines.extend(["","## Collective review by builder"])
    for row in builder_summaries:
        lines.append(f"- {row['builder_agent_id']}: {row['collective_review_status']} ({row['review_count']} distinct reviews)")
        for review in row["individual_reviews"]:
            lines.append(f"  - {review['reviewer']}: {review['assessment']} / {review['recommendation']}; counterexample={review['counterexample']}; test={review['test']}")
    lines.extend(["","## Acceptance boundary",
                  "This report records model responses and distinct-model critiques. A reviewer recommendation is not proof of correctness. Disagreement remains open; a converged recommendation is still subject to human/domain review and Project Owner acceptance. No source output is auto-executed or merged."])
    (OUT/"consensus.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(json.dumps({"agents":len(agents),"admitted":admitted,"reviewer_runs":len(reviewers),
                      "builder_summaries":len(builder_summaries),"status":report["overall_status"]}))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
