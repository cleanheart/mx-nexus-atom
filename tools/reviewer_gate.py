"""GitHub Actions gate: only a distinct admitted model may perform peer review."""
import json, os, pathlib

slot=os.environ["REVIEWER_SLOT"]
path=pathlib.Path("output/inputs")/("mx-agent-"+slot)/("agent-"+slot+".json")
eligible=False
reason="missing_agent_artifact"
if path.is_file():
    try:
        item=json.loads(path.read_text(encoding="utf-8"))
        eligible=item.get("admission_status")=="ADMITTED" and item.get("status")=="responded"
        reason="admitted_and_responded" if eligible else "not_admitted_or_no_lesson"
    except Exception as exc:
        reason="invalid_agent_artifact:"+type(exc).__name__
out=os.environ.get("GITHUB_OUTPUT")
if out:
    with open(out,"a",encoding="utf-8") as stream:
        stream.write("eligible="+str(eligible).lower()+"\n")
        stream.write("reason="+reason.replace("\n"," ")+"\n")
print(json.dumps({"reviewer_slot":slot,"eligible":eligible,"reason":reason}))
