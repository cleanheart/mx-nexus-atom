# MX NEXUS Shared Control Plane ও Research Workers

## Local run

Set secrets only in the server environment; never commit them or embed them in Android/Windows apps.

```bash
export MX_OWNER_TOKEN='a-long-random-owner-token'
export MX_WORKER_TOKEN='a-different-long-random-worker-token'
export MX_CONTROL_DB='./var/mx-control.sqlite3'
python -m control_plane.mx_control_plane
```

Research model endpoint in another process:
- `MX_MODEL_ENDPOINT` defaults to `http://127.0.0.1:8080/v1/chat/completions`
- `MX_MODEL_REF` must identify the actual configured local GGUF model.
- Start Research Worker 1: `python -m control_plane.workers research`
- Start Verification Worker 2: `python -m control_plane.workers verify`

The two workers must run as separate processes. Worker 1 records a real model response and its SHA-256; if the model endpoint is missing, it fails rather than fabricating a response. Worker 2 independently checks the pinned commit, task identity, model identity, response digest and timestamp.

## API

- `GET /health` — service health.
- `GET /api/v1/agents` — minimal agent/worker status for the 3D view. The five additional seats are the recovered Coordinator, Contract/Architecture, Implementation, Adversarial Verification and ChatGPT External Reviewer roles; they remain unverified for live execution until platform receipts exist.
- `POST /api/v1/missions` — owner-authenticated mission creation; requires a 40-character pinned Git commit SHA.
- `GET /api/v1/missions/{uuid}` — owner-authenticated mission/evidence retrieval.
- `POST /api/v1/workers/research/claim` — Worker 1 claims queued work.
- `POST /api/v1/missions/{uuid}/research-result` — Worker 1 submits its actual response receipt.
- `POST /api/v1/workers/verify/claim` — Worker 2 claims evidence awaiting verification.
- `POST /api/v1/missions/{uuid}/verification` — Worker 2 records verified/rejected verdict.
- `POST /api/v1/workers/heartbeat` — worker heartbeat.
- `GET /api/v1/github/runs?repo=owner/name` — owner-authenticated GitHub workflow status; requires server-side `MX_GITHUB_TOKEN`.
- `POST /api/v1/github/branches` — create only a `mirror/*` branch from a pinned SHA.
- `POST /api/v1/github/draft-pr` — open a draft PR from a `mirror/*` branch.

GitHub integration never merges, deletes, releases, or deploys. Use a narrowly scoped server-side token with only the permissions required for branch creation, draft PR creation and workflow read. Keep merge/release/deployment under explicit Owner approval.

## 3D command view

Build the existing React lab with `npm run build` from `web/react-lab`. Open `/research-3d/` or use the “3D Agent Orbit” navigation item. The view polls `/api/v1/agents` every 10 seconds. Serve it and the API behind the same HTTPS origin/reverse proxy in deployment.

CSS 3D perspective/orbit animation is the visualization layer. Only backend heartbeat/verified evidence may set an agent to active or busy. A local preview without API will explicitly show API disconnected.

## Deployment limits

This is a tested prototype boundary, not a production deployment. Production requires:
- HTTPS reverse proxy and host-level access controls.
- Persistent database volume, backup and restore test.
- Token rotation, rate limiting, audit retention and monitoring.
- API CORS/origin policy if split-origin hosting is chosen.
- Android and Windows client authentication and API integration.
- Explicit Research/Business database and authorization isolation tests.
- Live-model worker acceptance on the intended host.

## Local 3D preview with the live API

Terminal 1 — start the API with local-only tokens:
```bash
export MX_OWNER_TOKEN='local-owner-token-change-this'
export MX_WORKER_TOKEN='local-worker-token-change-this'
export MX_CONTROL_DB='./var/mx-control.sqlite3'
python -m control_plane.mx_control_plane
```

Terminal 2 — start the React lab:
```bash
cd web/react-lab
npm install
npm run dev
```

Open the local Vite URL and choose “3D Agent Orbit”. Vite proxies /api requests to 127.0.0.1:8787 during development. The model registry will show actual worker heartbeats; no heartbeat means the worker is not active. For static production builds, configure the HTTPS reverse proxy to route /api to the control-plane service on the same origin.
