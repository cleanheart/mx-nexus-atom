# MX-ATOM Automated Independent AI Review — Architecture Audit

Mission: MX-ATOM-AUTO-INDEPENDENT-REVIEW-001  
Audit ref: `main` at `7f2d7894e438123684e755031c279aa95191b69a`  
Status: design/audit only; no review gate installed.

## Existing reusable components

- `mx/research_team.py`: OpenAI Chat Completions and Anthropic Messages adapters; 18-second request timeout; response shape validation; 6,000-character cap; provider errors are normalized. The task carries a SHA, but `run_round` sends a generic task rather than a PR diff, records only response hashes/excerpts, and has only builder/critic roles.
- `mx/free_researchers.py`: OpenRouter catalog discovery; requires explicit `:free` IDs and zero prompt/completion price; authenticated successful response required; checks returned model identity; ten role slots; records response digest/excerpt. Calls use a 20-second timeout. No retry loop is present.
- `tools/distinct_model_run.py`: actual local llama.cpp inference; records model ref, role, `GITHUB_SHA`, run ID, timestamp and response hash; 8-second HTTP request default, 100-second health wait, 95-second inference timeout. One model per job.
- `tools/audit_distinct_research.py`: rejects missing responses, digest mismatch, duplicate slots and duplicate model refs.
- `tools/local_ten_agents.py`: ten separate prompts, but explicitly one shared Qwen model; must count as one model identity, not ten independent models.

## Required target design

1. Trigger only for approved Section PRs (opened, synchronize, reopened, ready_for_review) and an explicitly authorized completion event. Use `pull_request`, never `pull_request_target`.
2. Resolve immutable PR head SHA from event payload; checkout that SHA detached; fetch base SHA and generate base-to-head diff. Re-check PR head before publishing; if it moved, mark the round STALE/BLOCKED.
3. Dispatch four role-specific tasks to distinct, configured provider/model identities. Prefer existing adapters. Enforce unique normalized `provider:model_id` values; shared model with multiple prompts counts once.
4. Each receipt includes full response, provider/model identity, role, timestamp, reviewed SHA, prompt/diff digest, response SHA-256, attempt count and status.
5. Validate strict JSON finding schema; reject malformed responses and all attempted tool/code execution instructions as untrusted content. No response is not a pass.
6. Retry transient errors with bounded exponential backoff; do not retry authentication, invalid model, or schema errors indefinitely.
7. Aggregate duplicates by normalized finding signature; preserve each reporter and show conflicting severity/claims as disagreement.
8. Gate is BLOCKED if reviewer minimum is unmet, any receipt is missing/invalid, SHA binding fails, required CI is not green, artifacts are missing, or unresolved Critical/High findings remain.
9. Upload full private evidence artifact; publish a short PR comment with run/artifact link and gate status. No merge or owner decision automation.

## Identity boundary

Provider response model fields and model catalog entries are claims supplied by the provider. Store both requested and returned model IDs. Distinct model IDs reduce accidental duplication but do not cryptographically prove model independence or training-data independence. For local inference, store model repository/revision and file digest plus runner logs; a role label is never an identity.

## Audit conclusion

Reusable inference adapters exist, but no current workflow consumes PR diffs and runs four independent review roles. The automation is not installed by this audit. See `AUTOMATION-READINESS-VERDICT.md`.
