# Mission 009 — Exact-SHA CI and Artifact Metadata

## Source/test verification

- Commit SHA: `0918cc71ff0f8410f4d71aeeb005e50dbf7d2954`
- Run ID: `47814362868`
- Result: SUCCESS
- Workflow: `MX-ATOM Independent Verifier Review P0-009`
- Branch: `fix/independent-verifier-review-p0-009`
- Artifact ID: `16057243273`
- Artifact URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47814362868/artifacts/16057243273
- Artifact SHA-256: `30b110453e413be37f9db67350db0c64aef9deed2ad810adf50f05203478d0a0`

The workflow checked out `github.sha`; the job log records the exact checkout SHA above. The artifact contains full test logs, focused suite logs, five demo console output, environment, source-file hashes and an evidence SHA-256 manifest.

The artifact ID, run ID, head SHA and digest were read from GitHub Actions artifact metadata and cross-checked against the workflow job log. SHA-256 is GitHub's digest for the uploaded ZIP artifact.
