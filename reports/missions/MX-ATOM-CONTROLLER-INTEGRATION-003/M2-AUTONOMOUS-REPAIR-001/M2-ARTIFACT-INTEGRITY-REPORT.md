# M2 Artifact Integrity Report

## Controller runner artifact

- Run: `48927906044`
- Artifact ID: `16596487316`
- Artifact name: `m2-controller-runner-48927906044-aae76c94da369229435b5b3a4bff670cbfbd46bc`
- GitHub digest: `sha256:77a0acd2220691bd51455417a7702c7b290ce85af7a261901b4673363d94df5a`
- Downloaded ZIP SHA-256: `77a0acd2220691bd51455417a7702c7b290ce85af7a261901b4673363d94df5a`
- Result: MATCH

The downloaded archive was opened and inspected. It contains Fake Test raw log, Live API raw log, default Live discovery log, full-suite raw log, source hashes, identity file and `m2-runner-manifest.json`. Manifest `tested_commit_sha` and `checked_out_sha` both equal `aae76c94da369229435b5b3a4bff670cbfbd46bc`; run ID equals `48927906044`.

## PR #38 workflow-only artifact

- Run: `48926469262`
- Artifact ID: `16595553559`
- GitHub digest and downloaded ZIP SHA-256: `2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`
- Manifest PR: 38; event: pull_request; head/base/merge/run values match GitHub API.
- Manifest controller status: `NOT_PRESENT`.

Artifact integrity verdict: PASS. Integrity is not proof of trusted workflow authorship; see Evidence Trust.
