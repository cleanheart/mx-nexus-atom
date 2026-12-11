# Automation Security Audit

## Observed safeguards

- Existing research workflows declare `permissions: contents: read`.
- OpenAI and Anthropic calls are explicitly opt-in in `mx-research-team.yml`.
- OpenRouter free calls require a workflow input or scheduled/push policy and a configured key; model IDs must end in `:free`, have zero prompt/completion prices, and match the response's `model` field.
- Local research responses are described as untrusted; they cannot modify source code.
- API response sizes and timeouts are bounded in existing adapters.
- Workflow logs mask secret values; the audit did not retrieve or print any secret value.

## Gaps / risks for the target gate

1. No PR diff review trigger or four-role gate exists.
2. Existing OpenAI/Anthropic research adapter stores only an excerpt, not the full response. It has no retry loop.
3. OpenRouter free researcher report stores response digest and short excerpt, not the full review response or reviewed SHA.
4. `tools/local_ten_agents.py` runs one model under ten role prompts. Counting those as ten distinct reviewers would be false.
5. Provider model identity is not cryptographically authenticated by a response hash. Hashes prove response integrity after capture, not provider authorship.
6. PR content is untrusted. The new workflow must use `pull_request`, read-only checkout, never execute PR code, and never expose secrets to PR-controlled scripts.
7. A comment publisher requires narrowly scoped issue write permission. Keep all source/content permissions read-only.
8. Artifact retention and access policy must be set intentionally; private repository artifacts may contain proprietary source excerpts and full model responses.
9. Secrets/variables API is unsupported by the audit connector. Only names referenced by workflow YAML were inventoried; configured existence, environment scope and protection rules remain NOT VERIFIED.
10. Existing workflow YAML uses mutable major action tags (for example `@v4`, `@v5`). Pin third-party actions to reviewed full commit SHAs before treating the new gate as hardened.

## Required secret names (values never requested)

- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `OPENROUTER_API_KEY`

Required variables referenced:
- `MX_OPENAI_MODEL`
- `MX_ANTHROPIC_MODEL`

Release-signing secrets also appear in a separate Android release workflow and are unrelated to AI review. They must not be passed to the review job.
