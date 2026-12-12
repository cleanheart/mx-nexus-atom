# MX NEXUS Shared Backend, Autonomous Research & 3D Control Center — A–Z Roadmap

**Mission:** MX-SHARED-BACKEND-RESEARCH-WORKERS-3D-001  
**Owner:** Project Owner  
**Coordinator:** ChatGPT / Friend  
**Working branch:** `mirror/mx-shared-backend-research-workers-3d-001`  
**Change policy:** Mirror only; no merge, deployment, release or protected-reference change without explicit Owner approval.

## Product outcome

One shared MX NEXUS control platform used by Android and Windows clients. The Research Center and Business World share a controlled identity shell but remain isolated in authorization, data stores, secrets, and audit trails. The 3D interface is an operational view of actual backend state, not a substitute for workers or evidence.

## A–Z execution roadmap

| Phase | Deliverable | Acceptance gate |
|---|---|---|
| 0. Scope & baseline | Preserve current repositories, identify existing 10 model seats and five engineering/review roles, pin baseline commit | Inventory and SHA recorded; no canonical edits |
| 1. Identity & agent registry | Stable IDs, provider/model identity, role, permissions, worker identity and status | No generic placeholders; unknown execution stays visibly unverified |
| 2. Shared control plane | Authenticated API, mission queue, persistent database, heartbeat and evidence records | API tests, authorization tests, restart/persistence tests |
| 3. Research Worker 1 | Separate process invokes the configured model against a pinned task/source | Real model response, model digest/reference, task ID and result hash |
| 4. Verification Worker 2 | Separate process independently checks provenance, task/source binding and content digest | Tampering rejected; valid receipt verified; semantic correctness remains a separate review |
| 5. Research history | Per-agent mission history, result payload, files/links, tests, reviewer verdict and commit references | Owner-authenticated API; zoomed agent panel shows actual stored history |
| 6. 3D operational interface | 10+5 registry orbit, zoom slider/wheel, pan/drag, agent selection and detail drill-down | Mobile and desktop interaction checks; no fake activity; zoom opens real research evidence |
| 7. GitHub automation | Server-side token, Mirror branch, pinned commit, draft PR, CI/run monitoring, artifact retrieval | Mocked API tests first; then least-privilege real-token acceptance; merge/release excluded |
| 8. Four engineering agents | Coordinator, Architecture/Contract, Implementation, Adversarial Verification | Four independently attributable executions with overlapping timestamps, distinct outputs and review receipts; ChatGPT external reviewer is not counted as a worker |
| 9. Research/Business separation | Separate database/schema or equivalent hard boundary, scoped identities, service credentials and audit events | Cross-domain negative tests prove Research cannot read Business records and vice versa without explicit policy |
| 10. Android client | Secure login, mission control, 3D view, research history, approval inbox and artifact download | Android build, install, API auth and physical-device acceptance |
| 11. Windows client | Same API and mission model, desktop notifications, workspace and evidence viewer | Windows build, install, API auth and desktop acceptance |
| 12. Reliability & security | TLS, secrets rotation, rate limits, audit retention, worker leases/recovery, monitoring, backup/restore | Threat review, failure injection, restore drill, no secrets in clients/repository |
| 13. Production launch | Persistent hosted backend and managed workers with controlled scaling | Multi-day soak, restart recovery, queue recovery, load and security gates; Owner approves release |
| 14. Continuous improvement | Model comparison, research quality scoring, regression benchmarks and controlled integration into ATOM/MX products | Independent reproduction, tests, review, versioned decision and explicit product admission |

## Current evidence baseline

- Two distinct worker processes have completed one real local-model research and evidence-verification lifecycle in GitHub Actions run 9: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48171225738
- The run used one Qwen model for research and a deterministic verifier for integrity/provenance. It does not demonstrate two independent LLMs or prove semantic truth.
- The successful run used an ephemeral GitHub runner and SQLite database. It is not a persistent always-on backend.
- A 3D CSS-orbit UI and 10+5 identity registry exist in the Mirror implementation. The 5 additional roles are registered roles, not five proven live processes.
- Per-agent research history endpoint and UI drill-down are being added. Owner authentication is required to read mission results.
- Zoom, pan and history UI updates are under CI validation. Do not claim acceptance until the latest commit's workflow succeeds and mobile/desktop interaction is checked.
- GitHub branch and draft-PR operations are guarded in code and tested with mocked transport. A real least-privilege server-side GitHub token has not yet been exercised.
- Android and Windows clients are not yet connected to the shared backend.
- Business/Research hard isolation and production hosting have not yet passed acceptance.

## Operating rules

1. Every mission pins a source commit SHA and records an immutable mission ID.
2. Every worker reports its actual identity, model/runtime, task, start/end time, output and evidence hash.
3. A verifier checks provenance and integrity independently; a semantic reviewer checks whether conclusions are actually correct.
4. The 3D view reads backend records. Animation never sets an agent to active.
5. A worker without a heartbeat or execution receipt is not active. A role without an execution receipt is unverified.
6. AI-generated code or research never enters a protected branch/product without tests, review and Owner approval.
7. Business data is never exposed to Research by default. Shared sign-in does not imply shared permissions or shared data.
8. Tokens remain server-side; never embed GitHub or owner secrets in Android/Windows clients or public frontend bundles.
9. A GitHub backup copy alone is not an independent disaster-recovery backup. Keep versioned, encrypted, tested restore copies with separately controlled keys.
10. Do not label a phase PASS until the specified evidence and acceptance tests are attached.

## Immediate next sequence

1. Complete CI for zoom/pan and per-agent research history.
2. Test 3D zoom and research drill-down on Android Chrome and desktop browser.
3. Add research artifact/file references and source links to the history panel.
4. Deploy the control plane to a persistent test host with TLS and a real least-privilege GitHub token.
5. Run repeatable mission queue, worker restart, lease expiry and recovery tests.
6. Prove four concurrent engineering agents using independent execution receipts.
7. Design and test strict Research/Business isolation before connecting business services.
8. Integrate Android and Windows clients against the same authenticated API.
9. Complete security, backup/restore, soak and Owner release gates.

## Release definition

The Research Center is considered production-ready only when the shared backend is persistent and recoverable, workers are genuinely executing and independently evidenced, research outputs can be inspected from the 3D view, GitHub actions are permission-gated, Research/Business isolation is tested, both clients are accepted, and the Owner has approved release.
