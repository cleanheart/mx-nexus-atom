# MX-ATOM-CLEANHEART-004 — Secure Operations Setup

## Scope and safety
- All implementation commits stay on `research/atom-semantic-prototype-001`.
- No main, Production, Compiler/VM, MXBC, merge, release, or deployment changes are authorized.
- The ordinary CI job has only `contents: read`, no provider secrets, and no persistent checkout credentials.
- The specialist job is a separate manual workflow and uses a protected GitHub Environment. Model output is stored as evidence only; it cannot write to GitHub or approve a merge.

## Configure the protected GitHub Environment (Owner action required)
In GitHub repository Settings → Environments:
1. Create an environment named exactly `cleanheart-independent-review`.
2. Add the repository Owner as a required reviewer. Enable prevent-self-review if GitHub offers it for this repository.
3. Restrict deployment branches to the exact branch `research/atom-semantic-prototype-001`.
4. Add these Environment Secrets (never commit them):
   - `OPENAI_API_KEY`
   - `ANTHROPIC_API_KEY`
   - `GEMINI_API_KEY`
5. Add these Environment Variables:
   - `OPENAI_MODEL` (a model enabled for the supplied OpenAI API key)
   - `ANTHROPIC_MODEL` (a model enabled for the supplied Anthropic API key)
   - `GEMINI_MODEL` (a model enabled for the supplied Gemini API key)
6. Use provider API keys with only model-inference permissions where the provider supports scoped keys. Set spending/rate limits at each provider.
7. Do not use personal account passwords, browser cookies, or ChatGPT login credentials as API keys.

## Run the five specialists
1. Complete the protected Environment configuration above.
2. Push a new commit to `research/atom-semantic-prototype-001` that changes one of the watched review files. This push trigger works from the feature branch without changing `main`.
3. Approve the `cleanheart-independent-review` Environment gate as Owner.
4. Wait for all five seats to finish. The workflow fails closed unless all five real provider calls return a response beginning exactly with `বিসমিল্লাহ`.
5. Download the artifact `mx-cleanheart-five-specialists-<run-id>`. The JSON receipt contains the pinned source manifest, provider, model, orchestration run ID, provider request ID where returned, session ID, input/output SHA-256, timestamps, full response, and admission result.

## Five specialist seats
- Arabic Specialist — Anthropic session
- Compiler Engineer — OpenAI session
- Mathematics Auditor — Gemini session
- Security Engineer — separate Anthropic session
- Independent Skeptic — separate OpenAI session

There are five distinct provider sessions and three independent provider ecosystems. Two seats share a provider but use separate API requests, prompts, session IDs, and receipts. Do not describe this as five different vendors.

## Branch protection (Owner action required)
The current GitHub integration cannot read or change branch-protection settings. In Settings → Branches or Rules → Rulesets, create a rule for `research/atom-semantic-prototype-001`:
- Require a pull request before merging.
- Require the `evidence-and-regression` status check.
- Require at least one Owner approval.
- Dismiss stale approvals when new commits are pushed.
- Require conversation resolution.
- Block force pushes and branch deletion.
- Do not enable auto-merge.
The PR must remain OPEN and DRAFT for this mission.

## Important limits
- The API credentials, Environment protection, and enable switch are not provisioned by repository code. The Owner must configure them in GitHub. The specialist workflow is intentionally skipped until the repository variable `MX_CLEANHEART_AGENT_RUN_ENABLED=true` is available.
- A successful provider response is an expert opinion, not test evidence, source correctness, religious authority, or Owner approval.
- A missing key, provider failure, invalid response, or failed Bismillah admission is NOT_RUN / FAILED / DISQUALIFIED, never PASS.
- This workflow does not apply AI suggestions to source files.
