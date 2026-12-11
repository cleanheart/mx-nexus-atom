# Self-Correction Changelog

Starting SHA: `fe72c6166a2cd364ac109122b83f561909ee2626`

- Added `mx/auto_review_gate.py`: deterministic, fail-closed evidence gate.
- Added `tests/test_auto_review_gate.py`: adversarial tests for missing reviewer, duplicate identities, SHA mismatch, malformed/fake reports, malicious fields, critical/high findings, API failure, CI/artifact failure, response tampering, finding duplicates/disagreements and verification evidence.
- Added `.github/workflows/mx-atom-self-audit-tests.yml`: read-only mission-branch test workflow.
- Corrected workflow event-specific SHA handling after actual CI failure in run `48863867221`.
- Strengthened gate with base-SHA registry binding, model fingerprint uniqueness, unique reviewer IDs, full prompt hash recomputation, current PR head binding, pull_request-only CI, artifact digest re-verification and per-finding verification records.
- Added strict response schema validation; untrusted extra fields are rejected and never executed.
- Created and closed test PR #37; it was not merged and did not modify PR #36.
- No change to main, Production or Contract.
