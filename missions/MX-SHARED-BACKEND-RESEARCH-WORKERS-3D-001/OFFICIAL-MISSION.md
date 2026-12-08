# MX NEXUS — Shared Backend, Two Research Workers & 3D Agent Command Model

**Mission:** MX-SHARED-BACKEND-RESEARCH-WORKERS-3D-001  
**Repository:** cleanheart/mx-nexus-atom  
**Branch:** mirror/mx-shared-backend-research-workers-3d-001  
**Base:** main at 7f2d7894e438123684e755031c279aa95191b69a  
**Owner:** User  
**Coordinator:** ChatGPT / Friend

## Objective

Preserve the existing MX NEXUS / ATOM research assets and build a common control plane used by Android and Windows, two actual autonomous research workers, GitHub automation, and an interactive 3D operations view.

## Existing assets that must be reused

1. `.github/workflows/atom-ten-distinct-models.yml`: ten local GGUF model slots:
   - Qwen 2.5 0.5B — Syntax
   - Qwen 2.5 Coder 0.5B — Types
   - Qwen 3 0.6B — Logic
   - SmolLM2 360M — Evidence
   - TinyLlama 1.1B — Runtime
   - LFM2 350M — Security
   - LFM2.5 1.2B — Interoperability
   - Gemma 3 270M — Counterexamples
   - DeepSeek R1 Distill Qwen 1.5B — Semantics
   - Granite 3.3 2B — Verification
2. `.github/workflows/mx-local-ten-agents.yml`: ten role-prompt sessions against one shared Qwen Coder model. These are ten sessions, not ten distinct models.
3. `.github/workflows/mx-free-researchers.yml` and `tools/free_research_round.py`: up to ten free model candidates; discovery is not inference. A seat is active only after a real authenticated response with exact model identity.
4. `.github/workflows/mx-research-team.yml` and `tools/research_round.py`: two optional independent providers (OpenAI and Anthropic), disabled unless explicit opt-in and configured secrets/models exist.
5. `web/react-lab/src/App.jsx`: existing React lab and ten visible provider seats. It currently uses local browser storage and manual answer capture; it is not a connected multi-user cloud system.
6. `web/react-lab/server.mjs`: localhost-only static preview server, not a production API.

## Important roster integrity finding

The inspected main branch proves ten local GGUF model slots. It also contains ten role-prompt sessions and two optional cloud provider adapters. It does not prove a distinct, named additional five-agent roster. Do not invent those five identities or silently substitute role labels. Search existing branches and prior agent registration evidence; only add a seat to the active roster after its identity, provider, role, and real response are evidenced. The 3D model may reserve five clearly marked unverified seats, but must not render them as active agents.

## Shared Backend contract

- One versioned API for Android and Windows.
- Server-side GitHub integration only; no broad GitHub PAT/token embedded in mobile/desktop binaries.
- Durable mission records, worker leases, status events, logs, evidence references, and owner approval records.
- Separate owner and worker identities/scopes.
- Idempotency keys, bounded payloads, request validation, lease timeout/recovery, retries, cancellation, and audit trail.
- Persistent database with backup/restore tests.
- Research and Business use separate authorization and storage domains.
- Production network exposure requires HTTPS reverse proxy, secure secret storage, rate limits, and deployment review.

## Two actual Research Workers

**Worker 1 — Research Executor**
- Claims a queued research task.
- Uses a configured real local or explicitly authorized model endpoint.
- Captures exact model identity, task ID, pinned source commit, timestamp, response, and SHA-256.
- Never fabricates a response when endpoint is absent or fails.
- Produces an untrusted research result and hands it to Worker 2.

**Worker 2 — Independent Evidence Verifier**
- Claims the verification task independently.
- Recomputes response digest and validates task/commit/model provenance.
- Rejects missing, mismatched, duplicate, empty, or malformed receipts.
- Runs deterministic task-specific checks where available.
- Marks the result verified only when all machine-checkable gates pass; human review remains required for semantic correctness and merge approval.
- Never merges code or deploys.

Both workers must have separate process identities, task logs, timestamps, and test evidence. Running two role functions in one UI process is not proof of two workers.

## 10+5 agent visualization

- Preserve all ten verified model seats and their existing role assignments.
- Show five additional seats as `UNVERIFIED / IDENTITY DISCOVERY REQUIRED` until exact prior registration evidence is found.
- Each 3D node displays identity, provider/model, role, worker/agent status, current task, last heartbeat, and evidence link.
- Status comes from the API; animation is presentation only.
- Clicking a node opens its real execution/evidence record.
- Provide reduced-motion and accessible 2D list fallback.
- Do not show an agent as active without a live heartbeat or a verified completed run.

## Delivery gates

1. Inventory exact 10+5 identities and all related branches/workflows.
2. Implement API, persistent storage, auth scopes, and tests.
3. Implement Worker 1 and Worker 2 as independently runnable processes.
4. Add GitHub Actions automation and artifact/evidence upload.
5. Build interactive 3D model connected to live API data.
6. Connect Android and Windows clients to the same API contract.
7. Test two-client consistency, worker restart/recovery, security boundaries, and Research/Business isolation.
8. Deploy only after Owner approval and infrastructure/secrets review.

## No false completion

A branch, UI animation, workflow file, candidate roster, mock response, or green unit test alone does not prove the full system is operational. Report exact CI run IDs, artifacts, hashes, live worker receipts, and client acceptance. Do not merge or deploy without explicit Owner approval.
