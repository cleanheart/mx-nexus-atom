# MX-CLEANHEART-REPAIR-001 — Execution Report

**Mission status:** PARTIAL  
**Repository:** https://github.com/cleanheart/mx-nexus-atom  
**Working branch:** `research/atom-semantic-prototype-001`  
**PR:** https://github.com/cleanheart/mx-nexus-atom/pull/19 (OPEN / DRAFT / UNMERGED)  
**Baseline PR head:** `ea0919e9b50c9562f10ece8fca842c74d9629956`  
**Execution policy:** no inference API calls before free-quota reset and fresh owner confirmation; no paid routes.

## Changes implemented

1. Specialist workflow trigger changed to `workflow_dispatch` only; automatic `push` trigger removed.
2. Manual dispatch now requires a boolean `confirm_free_quota_available` input, default `false`.
3. Job-level execution condition requires the exact feature branch, the quota confirmation, `MX_CLEANHEART_AGENT_RUN_ENABLED=true`, and `MX_CLEANHEART_RUN_SPECIALISTS=true`.
4. Runner independently checks both owner gates plus `MX_CLEANHEART_FREE_QUOTA_AVAILABLE=true` before CLI execution.
5. Runner attempt limit remains `MAX_ATTEMPTS_PER_SEAT = 2`; schema v0.4 is reconciled to two attempts per seat and ten maximum total provider attempts.
6. HTTP 402, 403, and 429 stop fallback attempts and set a shared quota/billing stop. Provider requests are serialized around the stop check so seats not yet started make no further API call.
7. Regression tests added for workflow triggers/gates, gate enforcement, the two-attempt limit, and quota/billing stop behavior.

## Files changed

- `.github/workflows/mx-atom-cleanheart-independent-review.yml`
- `research/cleanheart/independent-agent-run.schema.v0.4.json`
- `mx/independent_agents.py`
- `tests/test_independent_agents.py`

## Before / after evidence

- Before: Specialist workflow had both `workflow_dispatch` and a branch-filtered `push` trigger.
- After: only `workflow_dispatch` remains; manual input defaults to false and the job condition checks all required gates.
- Before: runner constant was 2, but schema allowed 3 attempts per receipt and up to 15 total provider calls.
- After: runner and schema both cap at 2 attempts per seat and 10 total attempts.
- Before: HTTP 429 was retryable and could advance to a fallback model.
- After: HTTP 402/403/429 set a global stop; no fallback or subsequent seat call is issued after the stop is observed.

## Verification

- GitHub Actions Evidence Engine run #137: SUCCESS — https://github.com/cleanheart/mx-nexus-atom/actions/runs/48358714730
- Run #137 tested commit `07ab0e406bb23b7dc9c8edecb2c73e6c55071956`; it completed the repository CleanHeart, compiler/source-integrity, and security/regression workflow steps successfully.
- The branch advanced after that run to the quota-stop test refinement. A new exact-HEAD Actions run is still required to verify the latest test revision.
- Current specialist test file contains 23 test methods after the final schema-contract test is added. Exact-HEAD test count and outcome remain pending the next Actions run.
- No specialist inference API calls were made. No live AI review is claimed.

## Specialist review status

| Specialist | Status |
|---|---|
| Arabic | NOT_RUN |
| Compiler | NOT_RUN |
| Mathematics | NOT_RUN |
| Security | NOT_RUN |
| Independent Skeptic | NOT_RUN |

## Agent participation

Only the ChatGPT coordinator session performed the repository inspection and edits in this execution. No separate Compiler, Security, or QA agent session was available/used; no additional agent identities are claimed.

## Safety boundary

- `main` unchanged.
- Production Compiler/VM and MXBC contract unchanged.
- PR #19 remains Draft, open, and unmerged.
- No release or deployment.
- No secret values read or printed.
- No inference request or paid service used.
- ECC repository was not accessed or modified.

## Remaining blockers

1. Wait until the provider's free quota reset is confirmed in its official dashboard.
2. A new GitHub Actions run must pass on the final branch HEAD.
3. The owner must verify that the two existing repository variables remain exactly `true`; secret values must not be exposed.
4. Only then may a manual dispatch be considered, with `confirm_free_quota_available=true`. This confirmation must not be used before the free quota is actually available.
5. Five real responses must independently satisfy Bismillah admission, valid JSON, non-empty technical findings/evidence, model ID, provider request ID, response artifact, SHA-256, and independent validation.

**Next priority:** obtain exact-HEAD offline regression evidence. Specialist execution remains blocked pending quota reset and explicit quota confirmation.
