# MX-ATOM-CLEANHEART-004A — OpenRouter Secure Operations

## Scope and safety
- All implementation commits stay on `research/atom-semantic-prototype-001`.
- No main, Production, Compiler/VM, MXBC, merge, release, or deployment changes are authorized.
- The ordinary evidence CI has read-only repository permissions and receives no provider secret.
- The specialist job uses a protected GitHub Environment. Model output is evidence only; it cannot write to GitHub or approve a merge.
- Five distinct model sessions use one OpenRouter gateway/API key. They are not five independent AI vendors or provider APIs.

## Required GitHub configuration (Owner action)
1. Repository Settings → Secrets and variables → Actions → Repository secrets: add `OPENROUTER_API_KEY`. Never commit it or paste it into chat.
2. Repository Settings → Secrets and variables → Actions → Variables: set `MX_CLEANHEART_AGENT_RUN_ENABLED` to exactly `true`. This explicit switch prevents accidental external model calls on ordinary pushes.
3. Settings → Environments: create or inspect `cleanheart-independent-review`.
4. Add the repository Owner as a required reviewer; enable prevent-self-review if available.
5. Restrict the Environment deployment branch to `research/atom-semantic-prototype-001`.
6. The workflow reads the repository-level secret. If an Environment secret with the same name exists, the Environment value takes precedence; ensure the intended key is configured at the effective scope.

## Pinned free model seats
The workflow pins these model IDs; free availability and limits can change:
- Arabic Specialist: `google/gemma-4-26b-a4b-it:free`
- Compiler Engineer: `recursive/flint-v1.1:free`
- Mathematics Auditor: `google/gemma-4-31b-it:free`
- Security Engineer: `particle-ai/particle-1:free`
- Independent Skeptic: `meta/muse-ember-1.1:free`

All five use `OPENROUTER_API_KEY` and the OpenRouter chat-completions endpoint. Each seat has a distinct model ID, role prompt, session UUID, request receipt, and response hash. The runner submits five calls concurrently. It records both the requested model and the model ID returned by OpenRouter.

## Execution
1. Confirm the secret, enable variable, and protected Environment are configured.
2. Push a commit affecting a watched file on the exact feature branch. The specialist workflow runs only when the enable variable is true.
3. Approve the `cleanheart-independent-review` Environment gate as Owner.
4. Download `mx-cleanheart-five-model-sessions-<run-id>`.
5. Verify all five receipts, served model IDs, request IDs, input/output SHA-256 values, and the strict v0.3 schema.
6. A missing key, provider error, quota/rate-limit error, invalid response, or failed Bismillah admission is NOT_RUN / FAILED / DISQUALIFIED, never PASS.

## Data handling and privacy
- OpenRouter forwards each prompt to the selected model provider. Free does not mean private; provider retention and data policies vary.
- The runner sends bounded selected repository excerpts, not the entire repository. It masks common API-key, token, and private-key patterns before sending. This is defense-in-depth, not a guarantee that every confidential value is detected.
- Do not include credentials, personal data, private customer data, secret research, or unredacted confidential source in the review brief or watched excerpts. Review the source selection before enabling external calls.
- Model responses are opinions, not proof, religious authority, security certification, or Owner approval.

## Limits and isolation
- Five distinct sessions are routed through one gateway, not five independent vendors.
- Free-tier capacity is rate-limited and may be unavailable. No paid fallback is configured.
- The workflow has read-only GitHub permissions; model output cannot modify repository files.
- PR #19 must remain OPEN and DRAFT. Do not merge, release, deploy, or change main without explicit Owner approval.


## MX-ATOM-CLEANHEART-005 — five-vendor gate
- Run #28 proves that the previous five sessions were routed through one OpenRouter gateway; it does not prove five independent vendors.
- The current v0.4 receipt schema explicitly records `five_independent_vendors: false` and only supports `provider: openrouter`. It is a historical/single-gateway receipt schema, not a five-vendor acceptance contract.
- Specialist acceptance requires five distinct role sessions with valid evidence and Bismillah admission; it does not require five separate AI vendors. The existing OpenRouter model pool is the current execution path.
- The workflow is gated by `MX_CLEANHEART_AGENT_RUN_ENABLED=true` and `MX_CLEANHEART_EXECUTION_MODE=openrouter-free-model-pool-v1`. Only model IDs ending in `:free` are accepted; paid or unverified routes fail closed.
- The current workflow assigns ten catalogue-confirmed free text-model IDs across five specialist seats, with at most two distinct model attempts per seat. The OpenRouter free daily quota may still block calls; no credits or paid endpoints may be used without Owner approval.
- A separate provider-inventory workflow reports only whether known API secret names and model variables exist; it never prints secret values and makes no inference requests.
- Provider inventory Run #1/#2 (2026-12-09) found only `OPENROUTER_API_KEY` configured among the checked 19 provider secret names. Direct OpenAI, Anthropic, Gemini, and other provider keys were not found in the repository/environment scope inspected. No secret values were printed.
- OpenRouter GET catalogue Run #2 listed 15 zero-price entries; 10 text-capable model IDs were selected for the five seats (primary + one fallback):
  - Arabic: `google/gemma-4-31b-it:free` → `liquid/lfm-3-1.7b:free`
  - Compiler: `recursive/flint-v1.1:free` → `nvidia/nemotron-3.5-lightning:free`
  - Mathematics: `nvidia/nemotron-3-ultra-550b-a55b:free` → `google/gemma-4-26b-a4b-it:free`
  - Security: `particle-ai/particle-1:free` → `nvidia/nemotron-3.5-super-vl:free`
  - Skeptic: `meta/muse-ember-1.1:free` → `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`
- These are ten model routes through one OpenRouter gateway, not ten independent provider integrations. Inventory did not find the model-pool variables in GitHub; the workflow now supplies the catalogue-verified IDs as defaults while still allowing Owner-configured free model overrides.
- Run #45 confirmed the OpenRouter free daily quota had zero remaining requests and a reset at 2026-12-10 00:00 UTC. No further inference calls should be attempted before that reset; no credits or paid routes are authorized.
- To prevent repeat quota-consuming calls, the specialist workflow now also requires `MX_CLEANHEART_RUN_SPECIALISTS=true`. This variable was not present during Run #52, so the inference workflow correctly skipped. After the reset, set this Actions Repository Variable to `true`, then manually run **MX ATOM CleanHeart — Five OpenRouter Model Sessions** from the Actions tab. The pre-existing `MX_CLEANHEART_AGENT_RUN_ENABLED=true` gate remains required.
- Latest source regression: Run #125 passed all 163 tests at commit `8fdfb01c529e442fe9cc5adffec0b36d0f518263`. This validates the runner and its policy; it does not mean the five external AI reviews have passed.
