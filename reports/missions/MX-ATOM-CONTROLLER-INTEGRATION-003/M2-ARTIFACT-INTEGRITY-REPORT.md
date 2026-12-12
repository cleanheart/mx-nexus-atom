# M2 Artifact Integrity Report

## Intended verification chain
1. Identify artifact by exact artifact ID under the exact workflow run.
2. Require a single matching artifact; reject missing or ambiguous results.
3. Require unexpired artifact and exact run association.
4. Compare GitHub-provided `sha256:<digest>` with expected SHA-256.
5. Download ZIP bytes and calculate SHA-256 locally.
6. Require byte digest equality.
7. If an evidence manifest is present, require exactly one manifest and bind `tested_implementation_sha` to the expected implementation SHA.

## Verified workflow-only CI artifact (not the controller implementation artifact)
- Run: `48925268872`; Job: `150474120699`; PR #38 prior head: `71f9c6820cdcb811bf7821f4168a225441b29a1a`.
- Artifact ID: `16595707017`.
- GitHub digest: `sha256:135f03b981a62cfc368e1127859225d48a5c589bd24a9c21ca61425b836c94cf`.
- Downloaded ZIP SHA-256: `135f03b981a62cfc368e1127859225d48a5c589bd24a9c21ca61425b836c94cf`.
- Digest comparison: **MATCH**.
- Archive contains event evidence text and the fake-test log; no JSON evidence manifest in this earlier run. The event evidence recorded PR head `71f9c6820cdcb811bf7821f4168a225441b29a1a`, base `7f2d7894e438123684e755031c279aa95191b69a`, synthetic merge `a53d6e55aafb705ee0b6d901c5cebd14906259c3`, and checkout SHA equal to PR head.
- This artifact proves integrity of the workflow-only PR artifact, not an M2 controller source test artifact.

## Current evidence
- Artifact ID: NOT AVAILABLE
- GitHub digest: NOT AVAILABLE
- Downloaded ZIP digest: NOT AVAILABLE
- Digest comparison: NOT RUN
- Embedded manifest SHA binding: NOT RUN

No artifact integrity PASS is claimed. The adapter contains the intended verification path, but the implementation has not yet been executed against a real artifact.

**Verdict: workflow-only artifact integrity PASS for the exact ZIP above; M2 controller artifact integrity NOT VERIFIED / BLOCKED.**


## Repair-001 exact-head workflow artifact

- PR #38 exact head: `14852c805059af487552e21724447520a5897551`.
- Run `48926469262`; Job `150478072588`; Event `pull_request`; conclusion success.
- Artifact ID `16595553559`; name `mx-atom-controller-48926469262-14852c805059af487552e21724447520a5897551`.
- GitHub digest: `sha256:2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`.
- Downloaded ZIP SHA-256: `2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`.
- Digest comparison: MATCH.
- Contents: `controller-test-status.txt`, `evidence-manifest.json`, `workflow-static-validation.txt`.
- Manifest binds event, PR number, head SHA, base SHA, synthetic merge SHA, checked-out SHA and run ID. It records controller test status `NOT_PRESENT`.
- Artifact integrity PASS applies only to the workflow-only artifact. No controller test artifact exists.
