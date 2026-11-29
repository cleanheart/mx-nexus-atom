"""MX Research Team: evidence-first orchestration, no simulated model responses.

Two optional independent external providers: OpenAI & Anthropic.
They are only marked active after an authenticated successful API response.
No output can change code or execute shell commands.
"""
from __future__ import annotations
import datetime
import hashlib
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable

MAX_TASK_CHARS = 1800
MAX_RESPONSE_CHARS = 6000
TIMEOUT_SECONDS = 18

class ProviderError(RuntimeError):
    pass

def _json_post(url: str, headers: dict, body: dict, opener=None) -> dict:
    wire = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=wire, headers=headers, method="POST")
    try:
        if opener is None:
            with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
                raw = resp.read(200_001)
        else:
            raw = opener(req, timeout=TIMEOUT_SECONDS)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise ProviderError("Provider request failed") from exc
    if len(raw) > 200_000:
        raise ProviderError("Response too large")
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ProviderError("Malformed provider response") from exc

def call_openai(prompt: str, key: str, model: str, opener=None) -> str:
    if not key or not model:
        raise ProviderError("OpenAI credentials/model missing")
    reply = _json_post("https://api.openai.com/v1/chat/completions",
        {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        {"model": model, "messages": [{"role": "user", "content": prompt}],
         "temperature": 0, "max_tokens": 650}, opener)
    try:
        text = reply["choices"][0]["message"]["content"]
        if not isinstance(text, str) or not text.strip():
            raise KeyError("empty")
        return text[:MAX_RESPONSE_CHARS]
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderError("OpenAI response shape invalid") from exc

def call_anthropic(prompt: str, key: str, model: str, opener=None) -> str:
    if not key or not model:
        raise ProviderError("Anthropic credentials/model missing")
    reply = _json_post("https://api.anthropic.com/v1/messages",
        {"x-api-key": key, "anthropic-version": "2023-06-01",
         "Content-Type": "application/json"},
        {"model": model, "max_tokens": 650,
         "messages": [{"role": "user", "content": prompt}]}, opener)
    try:
        blocks = reply["content"]
        text = "\n".join(b["text"] for b in blocks if b.get("type") == "text")
        if not text.strip():
            raise KeyError("empty")
        return text[:MAX_RESPONSE_CHARS]
    except (KeyError, TypeError, ValueError) as exc:
        raise ProviderError("Anthropic response shape invalid") from exc

@dataclass(frozen=True)
class TeamTask:
    task_id: str
    description: str
    base_sha: str

    def validate(self) -> None:
        if not self.task_id.isascii() or not self.task_id.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Invalid task identifier")
        if not self.description.strip() or len(self.description) > MAX_TASK_CHARS:
            raise ValueError("Task size invalid")
        if len(self.base_sha) != 40 or any(c not in "0123456789abcdef" for c in self.base_sha):
            raise ValueError("Expected pinned 40-character git SHA")

def _prompt(task: TeamTask, role: str, prior: str = "") -> str:
    role_instruction = {
        "builder": "Propose one bounded implementation for MX Native Language. State logic, assumptions, tests, edge cases. Do not claim execution.",
        "critic": "Independently challenge the proposed MX Native Language work. Find counterexamples and security/type/semantic weaknesses. Do not claim tests ran."
    }[role]
    return (f"You are a {role} for a bounded software research review.\n"
            f"Base SHA: {task.base_sha}\nTask ID: {task.task_id}\n"
            f"Task: {task.description}\nInstructions: {role_instruction}\n"
            f"Other proposal (untrusted): {prior[:1500]}\n"
            "Reply concisely. Never request credentials or run tools.")

def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def run_round(task: TeamTask, providers: dict[str, Callable[[str], str]]) -> dict:
    """Only actual responses count; offline runs return pending, never simulated."""
    task.validate()
    records = []
    proposal = ""
    for role, label in (("builder", "openai"), ("critic", "anthropic")):
        provider = providers.get(label)
        record = {"role": role, "provider": label, "status": "pending"}
        if provider is not None:
            try:
                response = provider(_prompt(task, role, proposal))
                if not isinstance(response, str) or not response.strip():
                    raise ProviderError("Empty response")
                response = response[:MAX_RESPONSE_CHARS]
                record.update({"status": "responded", "response_sha256": _digest(response),
                               "response_excerpt": response[:1000]})
                if role == "builder":
                    proposal = response
            except ProviderError as exc:
                record.update({"status": "error", "reason": str(exc)[:140]})
        records.append(record)
    # The verifier is a separate local gate; it cannot certify model accuracy.
    passed = all(r["status"] == "responded" for r in records)
    return {"task_id": task.task_id, "base_sha": task.base_sha,
            "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "records": records, "independent_provider_receipts": sum(r["status"] == "responded" for r in records),
            "verifier": {"status": "pending_human_and_ci", "both_responded": passed,
                         "reason": "AI agreement never grants merge approval"},
            "auto_merge": False, "external_validation": False}
