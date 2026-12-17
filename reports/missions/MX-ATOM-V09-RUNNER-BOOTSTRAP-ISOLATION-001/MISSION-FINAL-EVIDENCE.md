# MX-ATOM V0.9 — Runner Bootstrap Isolation & Evidence Recovery

**Mission:** `MX-ATOM-V09-RUNNER-BOOTSTRAP-ISOLATION-001`  
**Repository:** `cleanheart/mx-nexus-atom`  
**Working Branch:** `mission/atom-v0-9-adversarial-graph-invariants-001`  
**Final verdict:** **BLOCKED**

## Executive result

The isolated workflow was committed to the authorized working branch. GitHub created three independent job records in Run `49006102240`, but each job had a blank `runner_name`, zero recorded steps, and no downloadable job log. The jobs completed as failures within approximately two seconds. The three expected artifacts were absent.

This proves the workflow jobs were scheduled/created, but does **not** prove that a GitHub-hosted runner process executed. Checkout, Python 3.11, venv creation, import smoke test, and artifact upload were not executed or independently evidenced.

## Live state

- Reported HEAD: `9a940ff34d0f5ee3754730776a6dc1fe4b07a5b7`
- Audited HEAD before this mission's commits: same SHA.
- Probe workflow initial commit: `51ff0bb5d0ad4c06ae5bb51ee904e5e95ea872c7`.
- Checkout evidence correction commit: `1bb969d7821d174cca2b0c970d23dc66418d0ad4`.
- Final audited branch HEAD: `1bb969d7821d174cca2b0c970d23dc66418d0ad4`.
- Probe workflow blob: `0154dbba1a90e4131856a596553b9833d75711e7`.
- PR #40: Open / Draft / Unmerged; Head `1bb969d7821d174cca2b0c970d23dc66418d0ad4`; Base `3814d5ad8ba09a09c1d7814316f5dce37f2cb52e`.

The HEAD changed because this mission added the probe workflow and corrected its own checkout-capture shell scope. No unrelated source was changed.

## Job-by-job evidence

| Job | GitHub Job ID | Runner identity | Steps | Result |
|---|---:|---|---:|---|
| A — Runner Bootstrap | `150733947911` | blank | 0 | `RUNNER_NOT_STARTED` |
| B — Exact Checkout | `150733947676` | blank | 0 | `RUNNER_NOT_STARTED`; checkout not executed |
| C — Python Setup | `150733947959` | blank | 0 | `RUNNER_NOT_STARTED`; Python setup not executed |

All three jobs have scheduler timestamps from `17:49:20Z` to `17:49:22Z`. A job record's `started_at` is not sufficient proof of runner process execution when `runner_name` is blank and the step list is empty.

## Runner failure versus BlobNotFound

The same commit also caused two unrelated workflows to fail at the same boundary:

- Compiler run `49006102196`, job `150733946979`: blank runner name, zero steps.
- Identity run `49006102200`, job `150733947280`: blank runner name, zero steps.

The prior diagnostic runs also had no available step summaries. For all three new probe jobs, log download returned `BlobNotFound`; their artifact list was empty.

**Evidence-based classification:**
- Runner process execution: **NOT PROVEN; operationally classified `RUNNER_NOT_STARTED`**.
- Runner assignment/startup failure: **strongly indicated by cross-workflow blank runner identities and zero steps**, but the exact GitHub platform/account cause is **UNKNOWN**.
- `BlobNotFound`: a separate log-retrieval failure. It is not evidence of the original runner cause.
- Artifact upload: **NOT EXECUTED**, not an upload-action failure. No upload step ran and no artifact ID was issued.

## Acceptance criteria

| Requirement | Verdict | Evidence |
|---|---|---|
| Runner Started | BLOCKED | No runner name; zero steps |
| Exact Checkout | BLOCKED | Checkout step absent; actual SHA unavailable |
| Python 3.11 | BLOCKED | setup-python step absent |
| venv + import | BLOCKED | No Python probe step |
| Artifact Upload | BLOCKED | No artifact IDs; upload not reached |
| Artifact SHA-256 reconciliation | BLOCKED | No artifact to download |
| Failure diagnosis | PARTIAL | Job metadata + cross-workflow corroboration; logs unavailable |
| Governance | PASS | Only authorized working branch changed; see readback |

## Previous Diagnostic workflow reliability review

Confirmed source defects and proposed fixes are in `PREVIOUS-DIAGNOSTIC-WORKFLOW-DEFECTS.md`. The old diagnostic workflow was **not modified**. In particular, its venv and pip checks can mask failures because the dependency step lacks fail-fast handling and initializes the dependency exit code to zero; the no-manifest branch does not emit the required exact status `NO_DEPENDENCY_MANIFEST`. Its traceback file is only a filtered set of lines, not a full traceback.

These are source-review findings. Their execution in the old failed runs is not verified because the logs are unavailable.

## Governance

- Main HEAD observed: `d31031d86a7f758e461c7ea66dc6fe155650c85e`; no mission write to Main.
- `docs/MX_INT_CONTRACT_V01.md` blob SHA is identical on Main and the working branch: `2a44eaeb42b0308ea2529c236ae59a374bee9195`.
- `contract` and `production` branch refs were not found.
- PR #40 remains Open/Draft/Unmerged.
- No PR #36/#38, parser, compiler, runtime, or MXBC source changes.
- No merge, force push, release, deployment, secrets/OIDC changes, or permission changes.
- Probe workflow declares only `contents: read`.

## Final conclusion

**Overall: BLOCKED.** The isolation workflow is committed, but its jobs could not obtain an observable runner execution. Do not proceed to Full Test Execution or Parser Independence Repair. The next required evidence is a successful runner allocation with non-empty `runner_name`, recorded step summaries, and per-job artifacts. The exact underlying cause of the current runner-start boundary remains unconfirmed.
