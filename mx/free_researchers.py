"""MX free-tier research roster and proof-of-participation gate.

Discovery of publicly listed zero-priced models is NOT a model inference call.
Only authenticated, successful, nonempty model replies count as participation.
All remote calls are disabled unless explicitly enabled by runner configuration.
"""
from __future__ import annotations
import datetime
import hashlib
import json
import os
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

CATALOG_URL = "https://openrouter.ai/api/v1/models"
CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"
ROLES = (
    "grammar-designer", "unicode-reviewer", "typed-ir-reviewer",
    "semantic-reasoner", "logic-reviewer", "evidence-auditor",
    "security-adversary", "runtime-reviewer", "interop-reviewer",
    "independent-verifier",
)
MAX_PROMPT = 1700
MAX_RETURN = 1000

class ResearchError(RuntimeError):
    pass

def _fetch_json(url: str, *, data=None, headers=None, opener=None):
    req = Request(url, data=None if data is None else json.dumps(data).encode("utf-8"),
                  headers=headers or {}, method="POST" if data is not None else "GET")
    try:
        if opener is not None:
            raw = opener(req, timeout=20)
        else:
            with urlopen(req, timeout=20) as res:
                raw = res.read(12000001)
        if len(raw) > 12000000: raise ResearchError("response_too_large")
        return json.loads(raw.decode("utf-8"))
    except (URLError, HTTPError, OSError, UnicodeError, ValueError) as e:
        raise ResearchError("network_or_response_error") from e

def free_text_models(catalog: dict, count=10) -> list[str]:
    """Conservative: only explicitly free :free model ids, with zero prompt/completion prices."""
    if type(count) is not int or not 0 <= count <= len(ROLES):
        raise ResearchError("invalid_candidate_count")
    if not isinstance(catalog, dict) or not isinstance(catalog.get("data"), list):
        raise ResearchError("invalid_catalog")
    result = []
    seen = set()
    duplicates = set()
    for row in catalog["data"]:
        if isinstance(row, dict) and isinstance(row.get("id"), str):
            mid = row["id"]
            if mid in seen:
                duplicates.add(mid)
            seen.add(mid)
    for row in catalog["data"]:
        if not isinstance(row, dict):
            continue
        mid = row.get("id")
        pricing = row.get("pricing")
        if not isinstance(mid,str) or not mid.endswith(":free") or not isinstance(pricing,dict):
            continue
        if any(type(pricing.get(field)) not in (str, int, float) or pricing.get(field) not in ("0", 0, 0.0) for field in ("prompt", "completion")):
            continue
        architecture = row.get("architecture")
        if not isinstance(architecture, dict):
            continue
        modality = architecture.get("modality")
        if not isinstance(modality, str) or modality != "text->text":
            continue
        result.append(mid)
    return sorted(set(result) - duplicates)[:count]

def roster(candidates: list[str]) -> list[dict]:
    """Not 'active' until actual authenticated inference response exists."""
    if len(candidates) > len(ROLES):
        raise ResearchError("candidate_overflow")
    if len(candidates) != len(set(candidates)):
        raise ResearchError("duplicate_models")
    return [{"seat":i+1,"role":role,"model":candidates[i] if i < len(candidates) else None,
             "status":"candidate_not_activated" if i<len(candidates) else "unfilled"}
            for i,role in enumerate(ROLES)]

def _call_full_response(model: str, prompt: str, api_key: str, opener=None) -> str:
    if not api_key or not model.endswith(":free") or not prompt.strip() or len(prompt)>MAX_PROMPT:
        raise ResearchError("invalid_or_nonfree_request")
    # Catalog prices alone cannot establish a zero-cost authorization.
    if opener is None:
        raise ResearchError("live_inference_disabled")
    payload={"model":model,"messages":[{"role":"user","content":prompt}],"max_tokens":250}
    answer=_fetch_json(CHAT_URL,data=payload,
          headers={"Authorization":"Bearer "+api_key,"Content-Type":"application/json"},opener=opener)
    try:
        result=answer["choices"][0]["message"]["content"]
        if not isinstance(result,str) or not result.strip():
            raise ResearchError("empty_reply")
        actual_model=answer.get("model")
        if type(actual_model) is not str or actual_model != model:
            raise ResearchError("model_identity_mismatch")
        return result
    except (KeyError,IndexError,TypeError):
        raise ResearchError("invalid_completion")

def call_free_model(model: str, prompt: str, api_key: str, opener=None) -> str:
    """Legacy bounded string API; reporting hashes the full response separately."""
    return _call_full_response(model, prompt, api_key, opener=opener)[:MAX_RETURN]

def research_report(candidates: list[str], *, key="", enabled=False, opener=None) -> dict:
    members=roster(candidates)
    for member in members:
        if member["model"] is None: continue
        if enabled is not True or not key: continue
        prompt=("MX Native Language independent research review. Role: "+member["role"]+
           ". Inspect the design of a typed, deterministic semantic language inspired by "
           "sarf/nahw/logic without claiming Arabic grammatical truth. Give one "
           "testable concern and one deterministic test idea. No credentials.")
        try:
            result=_call_full_response(member["model"],prompt,key,opener=opener)
            member["status"]="synthetic_response" if opener is not None else "receipt_unverified"
            member["response_sha256"]=hashlib.sha256(result.encode()).hexdigest()
            member["excerpt"]=result[:250]
        except ResearchError as e:
            member["status"]="error"
            member["reason"]=str(e)
    return {"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "required":10,"listed_candidates":len(candidates),"active_verified":sum(m["status"]=="responded" for m in members),
            "members":members,"claim":"Injected responses are synthetic; live responses require receipt verification before counting",
            "automatic_code_approval":False}
