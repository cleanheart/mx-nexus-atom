# MX Agent Execution Infrastructure — P0-001

**Status:** Architecture proposal; not deployed  
**Repository baseline:** `main` at `7f2d7894e438123684e755031c279aa95191b69a` (observed 2026-12-08)  
**Branch:** `architecture/mx-agent-execution-infrastructure-p0-001`  
**Owner:** Project Owner  
**Coordinator:** ChatGPT

## 1. Problem statement

Mission 010 is repeatedly blocked because the current execution environment cannot prove four distinct concurrent agents, cannot inspect the owner's Windows working tree, and cannot consistently preserve machine-verifiable evidence.

The repository already contains research automation, but research sessions are not equivalent to software-engineering agents.

Observed existing components on `main`:

| Component | Observed behavior | Limitation |
|---|---|---|
| `.github/workflows/mx-local-ten-agents.yml` | Ten role-prompt sessions against one Qwen2.5-Coder 1.5B model | One underlying model; sequential sessions; no repository editing or test authority |
| `.github/workflows/atom-ten-distinct-models.yml` | Ten distinct model jobs; matrix `max-parallel: 2` | Research inference only; not a full tool-using engineering team |
| `.github/workflows/mx-research-team.yml` | OpenAI and Anthropic adapters with explicit paid-call opt-in | Research round, not isolated code agents |
| `.github/workflows/mx-free-researchers.yml` | Discovers free model candidates and optionally requests responses | Discovery/response roster, not code execution |

Relevant source files observed:
- `tools/local_ten_agents.py` — explicitly states one shared model and no source-code execution or web access.
- `tools/distinct_model_run.py` — one real model inference per CI job; output is an untrusted research response.
- `tools/research_round.py` — paid provider calls are opt-in.

Therefore, previous reports were correct not to count these workflows as four independent software-engineering agents.

## 2. Target operating model

Build a controlled engineering orchestration layer with four independently evidenced seats:

1. **Coordinator Agent** — decomposes the mission, pins the starting commit, assigns tasks, collects results, and enforces gates.
2. **Contract/Architecture Agent** — independently reads the frozen specification and produces a traceability review.
3. **Implementation Agent** — prepares a patch in its own isolated worktree; it cannot merge or deploy.
4. **Adversarial Verification Agent** — independently reviews the patch, writes/runs relevant tests, and attempts to falsify the implementation.

The four seats must be real executions, not four labels or four prompts run serially in one session. Specialist agents must use separately identified model/provider executions. The coordinator must also have a platform execution identity. The external ChatGPT reviewer is an additional reviewer, not fabricated as a runner.

## 3. Execution architecture

### 3.1 Control plane

A mission manifest is the single source of truth. It must pin:
- mission ID and command ID;
- repository and exact starting commit SHA;
- allowed branch and allowed file paths;
- frozen contract/specification blob SHAs;
- permitted operations;
- prohibited operations;
- required tests and acceptance criteria;
- agent identities, roles, model/provider identifiers, and execution IDs;
- evidence directory and retention policy.

The coordinator validates the manifest before dispatch and rejects missing or mutable references.

### 3.2 Four isolated agent workers

Use GitHub Actions matrix jobs with at least four concurrent workers (`max-parallel: 4`) for cloud-side tasks. Each worker:
- checks out the exact pinned commit;
- receives only its assigned task and read-only source context unless patch authority is explicitly granted;
- writes to a unique workspace and unique output directory;
- records provider/model identity from runtime metadata, not a self-reported string;
- records start/end timestamps, prompt/task hash, input commit SHA, output patch SHA256, logs, and exit status;
- uploads an evidence artifact even on failure.

A separate model identity is necessary but not sufficient: each worker must perform a distinct assigned engineering operation and produce independently reviewable evidence. Four concurrent sessions of one model do not satisfy the distinct-agent policy unless the Owner explicitly changes that policy.

### 3.3 Patch and integration boundary

No agent writes directly to `main`.

- Architecture and verifier agents produce reports or test patches.
- Implementation agent produces a patch artifact or commits only to the authorized mission branch.
- Integration step checks allowed-path scope and rejects unexpected files.
- Coordinator applies/commits only after all mandatory gates pass.
- No merge, release, deployment, or protected-reference update without separate Owner approval.

### 3.4 Local Windows execution bridge

Cloud GitHub runners cannot prove the cleanliness of the owner's PC workspace. Add an opt-in local evidence collector on the Windows 11 PC.

The local collector must:
- be launched explicitly by the Owner;
- identify the repository root and current branch;
- collect `git status --porcelain=v1`, HEAD, branch, remotes (redacted), staged/unstaged diff names, and latest commit;
- compare local HEAD with the pinned GitHub SHA;
- create a timestamped, hashed evidence bundle;
- perform no checkout, fetch, pull, reset, clean, rebase, or write operation.

For later local build/test execution, prefer a dedicated, restricted self-hosted runner only after threat-model review. It must be limited to trusted branches/workflows, have no production secrets, and never run untrusted PR code. With an 8 GB Windows PC, do not run four large local model servers concurrently; use cloud-hosted isolated workers for model inference and keep local execution to repository checks/builds.

### 3.5 Evidence and provenance

Every mission must produce:
- manifest JSON and SHA256;
- agent roster with provider/model and execution IDs;
- per-agent input SHA, output SHA, timestamps, logs, exit status;
- patch/diff and changed-file allowlist report;
- test commands, raw outputs, and test-result summary;
- independent verifier report;
- final gate matrix and coordinator decision.

Evidence must distinguish `RESPONDED`, `EXECUTED`, `TESTED`, `VERIFIED`, and `ACCEPTED`. A model response is not proof of execution. A successful workflow is not proof that a source-level requirement passed unless the relevant job logs and artifacts demonstrate it.

## 4. Security model

- Use least-privilege GitHub App permissions.
- Use read-only tokens for auditors; narrowly scoped write access for the integration job only.
- Do not expose repository secrets to model prompts or untrusted agents.
- Paid model calls remain disabled unless the Owner explicitly opts in.
- Pin third-party Actions to reviewed immutable commit SHAs before production use.
- Do not use self-hosted runners for untrusted pull requests.
- Keep `main`, frozen contract references, and previous mission branches outside agent write scopes.
- Treat all model output as untrusted proposals until tests and independent review pass.

## 5. Delivery phases

### Phase 0 — Capability and repository inventory
- Confirm current workflows, helper modules, repository permissions, available model/provider credentials, and local PC access.
- Identify which existing components can be reused and which are only research prototypes.
- No code or ADR modification.

### Phase 1 — Local evidence collector
- Build a read-only PowerShell collector for Windows Git preflight.
- Test it against a clean tree, staged change, unstaged change, wrong branch, and SHA mismatch.
- Emit a deterministic JSON/ZIP evidence bundle with SHA256.
- No automatic Git mutation.

### Phase 2 — Four-worker orchestration prototype
- Implement a workflow-dispatch-only prototype on a dedicated infrastructure branch.
- Require four distinct worker identities and at least four concurrent jobs.
- Start with read-only review tasks; do not grant source-write permissions.
- Fail closed if any worker is absent, duplicated, or lacks provenance.

### Phase 3 — Patch sandbox and independent verification
- Give only the implementation worker a patch output location in an isolated workspace.
- Run independent verifier against the exact patch and base SHA.
- Enforce changed-file allowlist and test gates.
- Keep merge disabled.

### Phase 4 — Mission 010 re-entry
Only after Phases 1–3 are independently verified:
1. collect actual local preflight evidence;
2. run four-agent review;
3. complete ADR-010 documentation correction under its existing Owner authorization;
4. re-run ADR validation;
5. request separate Owner authorization for the already-approved Option A contract-copy alignment execution;
6. do not change source/runtime/tests in that alignment step.

## 6. Acceptance gates

The infrastructure is not production-ready until all are true:

- Four actual independent agent executions are proven by platform execution IDs and separate logs.
- At least four workers execute concurrently (overlapping start/end intervals).
- The four seats have distinct task assignments and separately hashed outputs.
- Local collector proves correct repo, branch, HEAD, and clean/dirty state without modifying Git.
- The verifier can reject a deliberately invalid patch in a controlled test.
- The integration gate rejects any file outside the allowlist.
- Evidence artifacts are retrievable and SHA256-verifiable.
- No agent can merge, release, deploy, or modify `main`.
- Owner can stop/cancel the mission and inspect all outputs.

## 7. Current execution status

This document is an architecture proposal only. It does not claim that the workers, local collector, or orchestration workflow have been implemented or run.

Observed live repository facts on 2026-12-08:
- `main` HEAD: `7f2d7894e438123684e755031c279aa95191b69a`.
- Mission 010 HEAD: `013037125e672901772b7f9f30b01ed13f7a340f`.
- ADR-010 blob: `34ea4d01b532f1751b3be362bfe5ca7b2908fe5f`.
- Frozen contract blob on `main`: `c01268d49cda864254cd70cc012f9d88e3df7fac`.
- Divergent Mission 010 contract blob: `b4b17deb4b117779618c1a7a75c89f56b7e2d05e`.
- All branch entries returned by the GitHub branches endpoint, including `main` and Mission 010, reported `protected: false`. Ruleset visibility remains unverified because the available connection has restricted access.
- Local Windows working-tree state remains unverified.

**Current status: ARCHITECTURE DOCUMENT CREATED — IMPLEMENTATION NOT STARTED.**
