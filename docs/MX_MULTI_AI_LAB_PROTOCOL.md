# MX Multi-AI research lab protocol v0.1 (proposal)

Priority: first incomplete MX language milestone, not model training or commercial features. Python is bootstrap only. Arabic linguistic disciplines inspire design, not execution semantics.

## Research round
1. Pin base commit and select one grammar/lexer/parser/IR/semantics/interpreter/evidence/verifier/sandbox/compiler/runtime/adapter milestone in order.
2. Assign ChatGPT and Claude opposing builder/reviewer roles; swap on next round. Additional providers are optional and rotate. A provider counts as participating only with an actual authenticated response receipt. No simulated provider identities.
3. Builder submits bounded patch proposal and tests. Reviewer independently supplies counterexamples and critiques. Treat all model output as untrusted data; no shell execution or direct repository write privileges for providers.
4. Human-approved patch runs in isolated CI with no provider secrets, network access restricted where feasible, resource limits and read-only default permissions. Separate independent verifier checks pinned commit, test results and unresolved objections. No automatic merge on model agreement.
5. Record round ID, base and candidate SHA, provider/model identifiers, role, response digest, test commands, CI run URL, objections, decision, costs and next milestone. Redact secrets and sensitive prompts. Status: prototype/pending/verified (only for explicitly tested claims).

## Initial test gates
Unicode normalization, forbidden controls, token spans, malformed input, grammar/parser agreement, property-based and mutation tests, deterministic replay, resource bounds, sandbox escapes, differential tests when a second implementation exists. A passing software test does not prove tafsir or linguistic truth.

## Deployment plan (not deployed)
GitHub is source of truth. Cloudflare Worker may host authenticated orchestration; D1 stores round metadata, R2 optional redacted artifacts, secrets in provider secret store. Provider calls disabled by default until explicit budget and credentials are configured. Enforce per-round call/token/cost ceilings, timeout, retry cap, idempotency and kill switch. Separate provider calls from CI execution. No claim of 24/7 operation. Existing hourly CI is verification only.

Next language task: token kinds and source spans; do not postpone language work for orchestration. Next lab task: offline round manifest validation and deterministic role rotation, then verify existing Cloudflare integration before adding any provider adapter.
