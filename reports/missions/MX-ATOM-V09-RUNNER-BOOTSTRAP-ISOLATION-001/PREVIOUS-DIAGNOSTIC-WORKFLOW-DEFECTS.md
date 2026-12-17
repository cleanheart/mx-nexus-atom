# Previous Diagnostic Workflow — Defect Review

Reviewed file: `.github/workflows/atom-v09-runner-diagnostic.yml`
Blob SHA: `2a44a82fc4ab7d7b5b46282e700c7d1ec26dbff7`

## Confirmed source-level reliability defects

1. **Virtual-environment creation is not fail-fast.** The dependency step uses `set -uo pipefail`, not `set -e`. A failed `python -m venv .venv` does not immediately establish a nonzero recorded dependency result.
2. **Host Python and pip probes do not preserve individual exit codes.** `python --version`, `$VPY --version`, and the initial pip version command are written to a text file without explicit per-command return-code capture.
3. **The no-manifest branch can mask an earlier bootstrap failure.** `RC` starts at zero and is changed only for a pip install failure. If venv creation failed and no dependency manifest exists, the step can still end with `exit 0`.
4. **The required manifest classification is absent.** The workflow writes a descriptive sentence, not the exact machine-readable status `NO_DEPENDENCY_MANIFEST`.
5. **Venv pip verification is indirect and fragile.** A later Python `subprocess.check_output` checks pip version, but its failure is not recorded as a dedicated named exit code before the step exits.
6. **Traceback extraction is incomplete by construction.** `failure-traceback.log` selects only lines beginning `FAIL:` / `ERROR:` and traceback header lines. It does not preserve the following traceback frames or the full failure context. The complete `full-test.log` is the only full source.
7. **No separate test-discovery report is created.** Focused test discovery is embedded in the focused execution log; a standalone discovery inventory is absent.

## Existing safeguards

- The dependency step's `continue-on-error: true` is paired with a final outcome gate, so a real nonzero dependency-step outcome should ultimately fail the job.
- A pip install command's exit code is captured with `|| RC=$?`.
- The upload action is configured with `if: always()`.

## Runtime diagnosis status

The two latest prior diagnostic jobs (Push run `49005347311`, job `150731503721`; PR run `49005352023`, job `150731519707`) have no returned steps, and log retrieval returns `BlobNotFound`. These facts do not show that any dependency command ran. The source-level defects above are confirmed by inspection; their occurrence in those failed runs is **NOT VERIFIED**.

No change was made to this previous workflow in this mission.
