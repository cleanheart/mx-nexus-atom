"""Discover up to 10 zero-priced researchers; optionally request real responses.
No API token / explicit opt-in -> zero real AI responses.
"""
import json
import os
from pathlib import Path
from mx.free_researchers import CATALOG_URL, _fetch_json, free_text_models, research_report, ResearchError

def main():
    out=Path("output");out.mkdir(exist_ok=True)
    try:
        catalog=_fetch_json(CATALOG_URL)
        models=free_text_models(catalog,10)
        discovery_error=None
    except ResearchError as e:
        models=[]
        discovery_error=str(e)
    allow=os.getenv("MX_ENABLE_FREE_MODEL_CALLS")=="true"
    key=os.getenv("OPENROUTER_API_KEY","")
    report=research_report(models,key=key,enabled=allow)
    report["catalog_error"]=discovery_error
    report["free_only"]=True
    report["enabled"]=allow and bool(key)
    (out/"free_researchers.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"candidate_count":len(models),"real_response_count":report["active_verified"],
                      "enabled":report["enabled"],"discovery_error":discovery_error}))
if __name__=="__main__":main()
