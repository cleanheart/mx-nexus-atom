# M2 Artifact Integrity Report

## Intended verification chain
1. Identify artifact by exact artifact ID under the exact workflow run.
2. Require a single matching artifact; reject missing or ambiguous results.
3. Require unexpired artifact and exact run association.
4. Compare GitHub-provided `sha256:<digest>` with expected SHA-256.
5. Download ZIP bytes and calculate SHA-256 locally.
6. Require byte digest equality.
7. If an evidence manifest is present, require exactly one manifest and bind `tested_implementation_sha` to the expected implementation SHA.

## Current evidence
- Artifact ID: NOT AVAILABLE
- GitHub digest: NOT AVAILABLE
- Downloaded ZIP digest: NOT AVAILABLE
- Digest comparison: NOT RUN
- Embedded manifest SHA binding: NOT RUN

No artifact integrity PASS is claimed. The adapter contains the intended verification path, but the implementation has not yet been executed against a real artifact.

**Verdict: NOT VERIFIED / BLOCKED.**
