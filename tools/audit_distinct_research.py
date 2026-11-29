"""Verify ten distinct-model CI receipts; model IDs and content hashes must differ.

No simulated, role-only or partial output counts toward the 10-model milestone.
CLI: python -m tools.audit_distinct_research output/distinct-*.json
"""
import hashlib, json, pathlib, sys

def audit(reports):
    valid={}
    errors=[]
    for report in reports:
        slot=report.get("slot")
        model=report.get("model_ref")
        response=report.get("response")
        digest=report.get("response_sha256")
        if not isinstance(slot,str) or not isinstance(model,str):
            errors.append("unidentified_receipt")
            continue
        if report.get("status")!="responded" or not isinstance(response,str) or not isinstance(digest,str):
            errors.append(f"{slot}:not_actual_response")
            continue
        if hashlib.sha256(response.strip().encode()).hexdigest()!=digest:
            errors.append(f"{slot}:hash_mismatch")
            continue
        if slot in valid:
            errors.append(f"{slot}:duplicate_slot")
            continue
        if any(x["model_ref"]==model for x in valid.values()):
            errors.append(f"{slot}:duplicate_model")
            continue
        valid[slot]={"slot":slot,"model_ref":model,"response_sha256":digest,"response":response}
    return {"target":10,"valid_distinct_models":len(valid),"complete":len(valid)==10 and not errors,
            "errors":errors,"receipts":[valid[k] for k in sorted(valid)]}

def main():
    paths=[pathlib.Path(p) for p in sys.argv[1:]]
    reports=[json.loads(path.read_text(encoding="utf-8")) for path in paths]
    result=audit(reports)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    raise SystemExit(0 if result["complete"] else 1)

if __name__=="__main__":
    main()
