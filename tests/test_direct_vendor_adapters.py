import io
import json
import unittest
from unittest.mock import patch

from mx.direct_vendor_adapters import (
    ADAPTERS, DirectProviderError, call_direct_provider, _build_request,
)

class FakeResponse:
    def __init__(self, payload, headers=None, status=200):
        self.payload = json.dumps(payload).encode("utf-8")
        self.headers = headers or {"x-request-id": "request-test-001"}
        self.status = status
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self, size=-1):
        return self.payload[:size]

class DirectVendorAdapterTests(unittest.TestCase):
    """Offline-only contract checks; never call real vendor endpoints."""
    def test_five_vendors_have_five_distinct_direct_hosts(self):
        self.assertEqual(len(ADAPTERS), 5)
        self.assertEqual(len({x.endpoint_host for x in ADAPTERS.values()}), 5)

    def test_each_vendor_has_a_separate_secret_environment_name(self):
        names = {item.secret_env for item in ADAPTERS.values()}
        self.assertEqual(len(names), 5)
        self.assertNotIn('OPENROUTER_API_KEY', names)

    def test_google_request_uses_google_native_endpoint_and_header(self):
        url, headers, body = _build_request(
            "google_gemini", "gemini-flash", "prompt", "google-secret"
        )
        self.assertEqual(url, "https://generativelanguage.googleapis.com/v1beta/models/gemini-flash:generateContent")
        self.assertEqual(headers["x-goog-api-key"], "google-secret")
        self.assertNotIn("google-secret", json.dumps(body))

    def test_openai_compatible_vendors_use_separate_direct_hosts(self):
        groq = _build_request("groq", "qwen-model", "prompt", "groq-secret")
        samba = _build_request("sambanova", "gpt-oss-120b", "prompt", "samba-secret")
        self.assertEqual(groq[0], "https://api.groq.com/openai/v1/chat/completions")
        self.assertEqual(samba[0], "https://api.sambanova.ai/v1/chat/completions")
        self.assertEqual(groq[1]["Authorization"], "Bearer groq-secret")
        self.assertEqual(samba[1]["Authorization"], "Bearer samba-secret")

    def test_cloudflare_requires_account_id_and_scoped_model(self):
        with self.assertRaisesRegex(DirectProviderError, "account ID"):
            _build_request("cloudflare_workers_ai", "@cf/meta/model", "prompt", "token")
        with self.assertRaises(DirectProviderError):
            _build_request("cloudflare_workers_ai", "https://evil.invalid", "prompt", "token", "a" * 32)
        url, headers, _ = _build_request(
            "cloudflare_workers_ai", "@cf/meta/model", "prompt", "cf-token", "a" * 32
        )
        self.assertIn("/accounts/" + "a" * 32 + "/ai/run/", url)
        self.assertEqual(headers["Authorization"], "Bearer cf-token")

    def test_cohere_uses_native_v2_endpoint(self):
        url, headers, body = _build_request("cohere", "command-model", "prompt", "cohere-secret")
        self.assertEqual(url, "https://api.cohere.com/v2/chat")
        self.assertEqual(headers["Authorization"], "Bearer cohere-secret")
        self.assertEqual(body["messages"][0]["content"][0]["text"], "prompt")

    def test_each_provider_response_is_parsed_without_model_guessing(self):
        payloads = {
            "google_gemini": {"modelVersion": "gemini-flash-actual", "candidates": [{"content": {"parts": [{"text": "বিসমিল্লাহ\n{}"}]}}]},
            "groq": {"id": "g-1", "model": "groq-served", "choices": [{"message": {"content": "বিসমিল্লাহ\n{}"}}]},
            "sambanova": {"id": "s-1", "model": "samba-served", "choices": [{"message": {"content": "বিসমিল্লাহ\n{}"}}]},
            "cloudflare_workers_ai": {"success": True, "result": {"model": "@cf/meta/served", "response": "বিসমিল্লাহ\n{}"}},
            "cohere": {"id": "c-1", "model": "cohere-served", "message": {"content": [{"type": "text", "text": "বিসমিল্লাহ\n{}"}]}},
        }
        model = {
            "google_gemini": "gemini-requested",
            "groq": "groq-requested",
            "sambanova": "samba-requested",
            "cloudflare_workers_ai": "@cf/meta/requested",
            "cohere": "cohere-requested",
        }
        for vendor, payload in payloads.items():
            with self.subTest(vendor=vendor):
                with patch("mx.direct_vendor_adapters.urllib.request.urlopen",
                           return_value=FakeResponse(payload)):
                    result = call_direct_provider(
                        vendor, model[vendor], "prompt", "secret",
                        "a" * 32 if vendor == "cloudflare_workers_ai" else None,
                    )
                self.assertEqual(result.vendor_id, vendor)
                self.assertEqual(result.requested_model, model[vendor])
                self.assertEqual(result.text, "বিসমিল্লাহ\n{}")
                self.assertTrue(result.provider_request_id)
                self.assertTrue(result.served_model)

    def test_response_without_provider_model_attestation_stays_unattested(self):
        payload = {"choices": [{"message": {"content": "বিসমিল্লাহ\n{}"}}]}
        with patch("mx.direct_vendor_adapters.urllib.request.urlopen",
                   return_value=FakeResponse(payload)):
            result = call_direct_provider("groq", "requested", "prompt", "secret")
        self.assertIsNone(result.served_model)

    def test_rate_limit_stops_without_cross_vendor_fallback(self):
        from urllib.error import HTTPError
        error = HTTPError("https://api.groq.com", 429, "limited", {}, io.BytesIO(b"secret response"))
        with patch("mx.direct_vendor_adapters.urllib.request.urlopen", side_effect=error):
            with self.assertRaisesRegex(DirectProviderError, "quota or rate limit"):
                call_direct_provider("groq", "model", "prompt", "do-not-leak-secret")
        self.assertNotIn("do-not-leak-secret", str(error))

    def test_missing_secret_and_oversized_prompt_fail_before_network(self):
        with self.assertRaisesRegex(DirectProviderError, "credential"):
            _build_request("groq", "model", "prompt", "")
        with self.assertRaisesRegex(DirectProviderError, "exceeds"):
            _build_request("groq", "model", "x" * 24001, "secret")

if __name__ == "__main__":
    unittest.main()
