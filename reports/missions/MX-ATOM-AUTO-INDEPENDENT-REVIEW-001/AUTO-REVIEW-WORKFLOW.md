# Automated Review Workflow — Current State and Target Contract

## Current workflow inventory (main)

| Workflow | Trigger | Actual role |
|---|---|---|
| `mx-research-team.yml` | workflow_dispatch; explicit paid-call opt-in | Up to one OpenAI + one Anthropic research response |
| `mx-free-researchers.yml` | push, schedule, workflow_dispatch | OpenRouter free-model discovery; API calls can be enabled |
| `atom-ten-distinct-models.yml` | main workflow-file push, workflow_dispatch | Ten separate local model jobs, each with distinct model refs |
| `atom-deepseek-coder-retry.yml`, `atom-qwen3-retry.yml` | main workflow-file push, workflow_dispatch | One local model inference each |
| `mx-local-ten-agents.yml` | main workflow-file push, workflow_dispatch | Ten role prompts on one Qwen model |
| `mx-cloud.yml` | main push, hourly schedule, workflow_dispatch | tests and research reporting; no PR review |

The audited AI/research workflows do not declare a `pull_request` trigger. They do not collect a PR base-to-head diff, execute the four required review roles, or publish a PR review-gate verdict.

## Target workflow requirements (not yet installed)

- Event: `pull_request` types `opened,synchronize,reopened,ready_for_review`; restrict by labels/Section path policy in a validation step.
- Permissions: `contents: read`, `pull-requests: read`, `issues: write` only if PR comment is enabled. No contents write, checks write, actions write, deployments or packages.
- Checkout: exact `pull_request.head.sha`, detached; fetch exact base SHA; compute diff from those SHAs.
- Never use `pull_request_target` to execute untrusted PR content.
- Use a job matrix with four explicit roles and distinct provider/model keys; validate actual provider-returned identity.
- Store every attempt including errors; retry only transient network/rate-limit/server failures with bounded attempts.
- Always upload JSON evidence even when reviewers fail; artifact upload failure blocks the gate.
- Publish gate status and artifact URL to PR. No automatic merge.
- On head movement, mark stale and require a fresh review round.

## Activation blocker

The GitHub connector used for this audit can read workflow files and run evidence, but cannot inspect Actions secret/variable settings or dispatch a workflow. The repository has workflow references for OpenAI, Anthropic and OpenRouter credentials/model variables; actual presence and scope cannot be confirmed from this audit. No workflow implementation or test run is claimed here.
