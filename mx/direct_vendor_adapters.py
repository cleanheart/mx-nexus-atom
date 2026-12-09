"""Direct, vendor-specific HTTP adapters for the CleanHeart five-vendor review.

This module performs no calls at import time. CI tests must mock urlopen.
Secrets are supplied by the caller and are never included in exceptions.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

MAX_RESPONSE_BYTES = 200_000
TIMEOUT_SECONDS = 45
MAX_COMPLETION_TOKENS = 3500

@dataclass(frozen=True)
class ProviderResult:
    vendor_id: str
    provider_domain: str
    endpoint_host: str
    requested_model: str
    served_model: str | None
    provider_request_id: str | None
    text: str

class DirectProviderError(RuntimeError):
    """Sanitized transport or response error; never contains credentials/body."""

@dataclass(frozen=True)
class AdapterConfig:
    vendor_id: str
    domain: str
    endpoint_host: str
    secret_env: str

ADAPTERS = {
    "google_gemini": AdapterConfig("google_gemini", "google", "generativelanguage.googleapis.com", "GOOGLE_GEMINI_API_KEY"),
    "groq": AdapterConfig("groq", "groq", "api.groq.com", "GROQ_API_KEY"),
    "sambanova": AdapterConfig("sambanova", "sambanova", "api.sambanova.ai", "SAMBANOVA_API_KEY"),
    "cloudflare_workers_ai": AdapterConfig("cloudflare_workers_ai", "cloudflare", "api.cloudflare.com", "CLOUDFLARE_API_TOKEN"),
    "cohere": AdapterConfig("cohere", "cohere", "api.cohere.com", "COHERE_API_KEY"),
}

def _request_id(headers: Any, payload: dict) -> str | None:
    for name in ("x-request-id", "request-id", "x-goog-request-id", "cf-ray"):
        value = headers.get(name) if headers is not None else None
        if value:
            return str(value)[:200]
    for key in ("id", "request_id", "requestId"):
        value = payload.get(key)
        if isinstance(value, str) and value:
            return value[:200]
    return None

def _extract_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
        return "".join(parts)
    raise DirectProviderError("Provider response text field has an unsupported shape")

def _build_request(vendor_id: str, model: str, prompt: str, secret: str,
                   account_id: str | None = None) -> tuple[str, dict[str, str], dict]:
    if vendor_id not in ADAPTERS:
        raise DirectProviderError("Unknown direct provider")
    if not isinstance(model, str) or not model or len(model) > 200:
        raise DirectProviderError("Invalid model identifier")
    if not isinstance(prompt, str) or not prompt or len(prompt.encode("utf-8")) > 24_000:
        raise DirectProviderError("Prompt missing or exceeds configured limit")
    if not isinstance(secret, str) or not secret:
        raise DirectProviderError("Required provider credential is missing")

    common = {"Content-Type": "application/json"}
    chat_messages = [{"role": "user", "content": prompt}]

    if vendor_id == "google_gemini":
        if not re.fullmatch(r"[A-Za-z0-9._-]+", model):
            raise DirectProviderError("Invalid Google model identifier")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        headers = {**common, "x-goog-api-key": secret}
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0, "maxOutputTokens": MAX_COMPLETION_TOKENS}}
    elif vendor_id in ("groq", "sambanova"):
        if vendor_id == "groq":
            url = "https://api.groq.com/openai/v1/chat/completions"
        else:
            url = "https://api.sambanova.ai/v1/chat/completions"
        headers = {**common, "Authorization": "Bearer " + secret}
        body = {"model": model, "messages": chat_messages, "temperature": 0,
                "max_tokens": MAX_COMPLETION_TOKENS, "stream": False}
    elif vendor_id == "cloudflare_workers_ai":
        if not isinstance(account_id, str) or not re.fullmatch(r"[a-fA-F0-9]{32}", account_id):
            raise DirectProviderError("Cloudflare account ID is missing or invalid")
        if not re.fullmatch(r"@cf/[A-Za-z0-9._/-]+", model):
            raise DirectProviderError("Cloudflare model is not on the approved model path")
        encoded_model = urllib.parse.quote(model, safe="@/-._")
        url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{encoded_model}"
        headers = {**common, "Authorization": "Bearer " + secret}
        body = {"messages": chat_messages, "temperature": 0, "max_tokens": MAX_COMPLETION_TOKENS}
    else:  # Cohere v2
        url = "https://api.cohere.com/v2/chat"
        headers = {**common, "Authorization": "Bearer " + secret, "Cohere-Version": "2022-12-06"}
        body = {"model": model, "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}],
                "temperature": 0, "max_tokens": MAX_COMPLETION_TOKENS}

    return url, headers, body

def _parse_response(vendor_id: str, requested_model: str, payload: dict,
                    headers: Any) -> ProviderResult:
    config = ADAPTERS[vendor_id]
    request_id = _request_id(headers, payload)
    served_model = payload.get("model") or payload.get("modelVersion")
    if vendor_id == "google_gemini":
        try:
            text = _extract_text(payload["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError, TypeError):
            raise DirectProviderError("Google response is missing candidate content") from None
    elif vendor_id in ("groq", "sambanova"):
        try:
            text = _extract_text(payload["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError):
            raise DirectProviderError("Chat-completions response is missing message content") from None
    elif vendor_id == "cloudflare_workers_ai":
        result = payload.get("result")
        if not isinstance(result, dict):
            raise DirectProviderError("Cloudflare response is missing result object")
        text = _extract_text(result.get("response"))
        served_model = result.get("model") or served_model
    else:
        message = payload.get("message")
        if not isinstance(message, dict):
            raise DirectProviderError("Cohere response is missing message object")
        text = _extract_text(message.get("content"))
    if not isinstance(text, str) or not text:
        raise DirectProviderError("Provider returned an empty response")
    if len(text) > 12_000:
        text = text[:12_000]
    # Do not infer a served-model attestation from the requested model.
    if not isinstance(served_model, str) or not served_model:
        served_model = None
    return ProviderResult(vendor_id, config.domain, config.endpoint_host,
                          requested_model, served_model, request_id, text)

def call_direct_provider(vendor_id: str, model: str, prompt: str, secret: str,
                         account_id: str | None = None) -> ProviderResult:
    """Call exactly one allowlisted provider endpoint; never falls back to another vendor."""
    url, headers, body = _build_request(vendor_id, model, prompt, secret, account_id)
    request = urllib.request.Request(
        url, data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers=headers, method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            response_headers = response.headers
            status = getattr(response, "status", 200)
    except urllib.error.HTTPError as exc:
        # Do not include provider response bodies or request headers in exceptions.
        if exc.code in (402, 403):
            raise DirectProviderError("Provider denied access; free-tier or billing eligibility must be checked") from None
        if exc.code == 429:
            raise DirectProviderError("Provider free quota or rate limit reached; stop this seat") from None
        raise DirectProviderError(f"Provider HTTP failure ({exc.code})") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise DirectProviderError("Provider connection failed") from None
    if len(raw) > MAX_RESPONSE_BYTES:
        raise DirectProviderError("Provider response exceeded size limit")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        raise DirectProviderError("Provider returned malformed JSON") from None
    if not isinstance(payload, dict):
        raise DirectProviderError("Provider response must be a JSON object")
    if payload.get("error") or payload.get("success") is False:
        raise DirectProviderError("Provider returned an API error")
    if status < 200 or status >= 300:
        raise DirectProviderError(f"Provider HTTP failure ({status})")
    return _parse_response(vendor_id, model, payload, response_headers)
