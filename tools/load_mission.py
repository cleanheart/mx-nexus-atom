"""Resolve the Owner mission from workflow inputs or the branch mission file."""
import json
import os
import pathlib

DEFAULT_PATH=pathlib.Path("missions/active-mission.json")

def resolve_mission(environment=None,path=DEFAULT_PATH):
    env=environment or {}
    data={}
    if path.is_file():
        data=json.loads(path.read_text(encoding="utf-8"))
    mission_id=(env.get("MX_MISSION_ID") or data.get("mission_id") or "").strip()
    question=(env.get("MX_RESEARCH_QUESTION") or data.get("research_question") or "").strip()
    context=(env.get("MX_OWNER_CONTEXT") or data.get("owner_context") or "").strip()
    if not mission_id:
        raise ValueError("mission_id_missing")
    if not question:
        raise ValueError("research_question_missing")
    return {"mission_id":mission_id,"research_question":question,"owner_context":context}

def write_github_env(values,env_path=None):
    target=pathlib.Path(env_path or os.environ["GITHUB_ENV"])
    with target.open("a",encoding="utf-8") as stream:
        for key,value in values.items():
            safe=str(value).replace("\r"," ").replace("\n"," ")
            stream.write(key+"="+safe+"\n")

if __name__=="__main__":
    result=resolve_mission(os.environ)
    write_github_env({
        "MX_MISSION_ID":result["mission_id"],
        "MX_RESEARCH_QUESTION":result["research_question"],
        "MX_OWNER_CONTEXT":result["owner_context"],
    })
    print(json.dumps({"mission_id":result["mission_id"],
                      "research_question":result["research_question"],
                      "owner_context_present":bool(result["owner_context"])}))
