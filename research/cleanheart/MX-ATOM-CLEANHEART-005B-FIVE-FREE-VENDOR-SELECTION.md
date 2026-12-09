# MX-ATOM-CLEANHEART-005B — Five Direct Vendor Free-Tier Selection

**Status:** RECOMMENDATION / NOT YET ENABLED  
**Owner:** Project Owner  
**Coordinator:** ChatGPT  
**Budget policy:** FREE ONLY — no paid endpoint, no card-linked upgrade, no automatic billing  
**Implementation branch:** `research/cleanheart-five-free-vendors-001`

## 1. Decision summary

Use five direct provider APIs, subject to an account-level free-tier eligibility check before any request:

| Seat | Candidate direct provider | API / model direction | Free-tier evidence | Important qualification |
|---|---|---|---|---|
| Arabic / Linguistic | Google Gemini API | Gemini Flash family; choose a currently free model from the live account catalog | Google publishes free input/output token access for selected models | Free-tier content may be used to improve Google products. Send only reviewed, non-sensitive excerpts. |
| Compiler / Programming | Groq | Groq API; select a currently free Qwen or GPT-OSS model | Groq publishes per-model RPM/RPD/TPM/TPD limits | Organization-wide quotas; verify the account's live Limits page. |
| Mathematics / Formal Logic | SambaNova Cloud | Direct SambaNova Chat Completions; select only a model shown as free in the account | Official dashboard documents direct bearer-key API access and OpenAI-compatible endpoint | Free-tier model list and no-payment-method eligibility must be verified in the account. Treat as evaluation only; do not link a payment method. |
| Cybersecurity / Protection | Cloudflare Workers AI | Direct Workers AI REST API; choose a model available on Workers Free | Cloudflare publishes 10,000 free Neurons/day | Some models require a paid billing method. The adapter must reject those models and stop at the daily free allocation. |
| Independent Skeptic | Cohere | Direct Cohere v2 Chat API; trial-eligible Command model | Cohere publishes free trial keys and endpoint limits; Chat trial models list 20 requests/min and a 1,000-call monthly cap | Trial access is rate-limited and for testing/evaluation; confirm selected model remains trial-eligible. |

This is a recommended roster, not proof that any account has an active key, free quota, or model entitlement. Provider availability, model IDs, and terms can change. If any provider requires a payment method, paid plan, or billing activation for the selected model, that seat remains **NOT_READY** and no API request is sent.

## 2. Official references checked

- Google Gemini pricing: https://ai.google.dev/gemini-api/docs/pricing
- Groq rate limits: https://console.groq.com/docs/rate-limits
- SambaNova Cloud dashboard / direct API quickstart: https://cloud.sambanova.ai/dashboard
- SambaNova API quickstart repository: https://github.com/sambanova/ai-starter-kit
- Cloudflare Workers AI pricing: https://developers.cloudflare.com/workers-ai/platform/pricing/
- Cloudflare Workers AI free-allocation error behavior: https://developers.cloudflare.com/workers-ai/platform/errors/
- Cohere v2 API key types and rate limits: https://docs.cohere.com/v2/docs/rate-limits
- Cohere trial-key FAQ: https://docs.cohere.com/docs/cohere-faqs

## 3. Free-only safety policy

1. No credit card or payment method may be added for this mission.
2. No paid credits, trial credits requiring payment, paid fallback, or pay-as-you-go upgrade may be used.
3. A free quota exhausted response is a hard stop for that provider; do not route to another vendor silently.
4. Do not configure billing-enabled fallback models.
5. Provider readiness is verified by dashboard status and documented free entitlement, not by the presence of a GitHub secret.
6. API keys are added by the Owner directly in GitHub Actions Secrets. Never ask for, print, log, hash, or upload key values.
7. Use one unique direct-provider secret per vendor. Never reuse an OpenRouter credential as evidence of vendor independence.
8. Run a minimal health/identity probe only after all five free entitlements and adapter tests pass and the Owner explicitly authorizes the live probe.
9. If a vendor's API response does not reliably identify the served provider/model or return a request identifier, record the limitation and keep that seat unaccepted.
10. Five independent vendor reports require five separate provider domains, direct endpoints, separately configured credentials, provider-specific receipts, and independent verification. Different model names or sessions through one gateway do not qualify.

## 4. Proposed GitHub Actions secret names

- `GOOGLE_GEMINI_API_KEY`
- `GROQ_API_KEY`
- `SAMBANOVA_API_KEY`
- `CLOUDFLARE_API_TOKEN`
- `COHERE_API_KEY`

Cloudflare also needs non-secret account configuration, such as the Account ID, stored as an Actions Variable (not a secret) if the chosen REST endpoint requires it. Exact variable names and minimum token permissions must be fixed in the adapter implementation. Do not add any secrets until the adapters and their tests are ready.

## 5. Required adapter contracts

Each provider adapter must implement the same internal interface while retaining provider-specific transport and response parsing:

- Provider identity is a hard-coded adapter identity, not inferred from a model label.
- Direct HTTPS endpoint allowlist; TLS verification enabled; no arbitrary endpoint override from model output.
- Bearer/API-key authentication sourced only from the matching environment secret.
- Provider-specific request serializer and response parser.
- Capture provider request ID, requested model, served model (when returned), HTTP status, safe rate-limit headers, retry-after, latency, and response hash.
- Redact authorization headers and key-like values from every exception and receipt.
- Enforce maximum prompt/response byte limits, timeouts, and at most three attempts per seat.
- Retry only transient failures and honor bounded Retry-After. Never retry by switching provider or silently switching to a paid model.
- A 402, billing-required, payment-required, quota-exhausted, or paid-model response stops that provider immediately.
- Validate the exact Bismillah prefix and strict JSON review schema before admitting a report.
- Model output is untrusted evidence only. It cannot write to GitHub, alter source, or approve a merge.

## 6. Credential readiness without exposing values

The readiness check may report only:
- `PRESENT` / `MISSING` for each expected secret (boolean presence only);
- non-secret account/plan eligibility confirmed by the Owner;
- model entitlement confirmed / not confirmed;
- free quota available / unknown / exhausted.

It must never echo environment values, lengths, prefixes, hashes, or masked fragments of secrets. A secret being present does not prove that it is valid or free-tier eligible.

## 7. Work sequence

1. Add and test the five provider adapters on this isolated branch.
2. Add a new v0.5 receipt schema while preserving v0.4 for historical OpenRouter evidence.
3. Add unit tests using mocked HTTP responses only; no real network calls in CI.
4. Add tests proving five different direct adapter identities are mandatory and OpenRouter-only receipts remain BLOCKED.
5. Add free-tier guard tests for payment-required, quota exhaustion, billing-required model, missing secrets, and provider mismatch.
6. Add workflow wiring with external calls disabled by default and separate provider secrets.
7. Owner creates the five free-tier accounts/keys and configures the repository secrets privately.
8. Owner confirms all five accounts remain on free plans with no payment method.
9. Only after an explicit Owner live-probe authorization, run one bounded request per provider and inspect receipts.
10. Run the full five-seat review; independently verify source snapshot, request IDs, response hashes, vendor identities, and schema.
11. Keep PR #19 Draft/Open/Unmerged and keep main, Production, Compiler/VM, and MXBC unchanged.

## 8. Current state

- This file is a selection/architecture record only.
- No API keys have been read or added.
- No provider API calls have been made.
- No paid service or billing method has been enabled.
- No direct adapter is claimed implemented or tested.
- The five-vendor acceptance gate remains **BLOCKED** until the sequence above is evidenced.
