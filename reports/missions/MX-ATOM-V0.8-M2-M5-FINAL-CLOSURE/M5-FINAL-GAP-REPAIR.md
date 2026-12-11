# MX-ATOM V0.8 — M5 Final Gap Repair

**Status:** PASS on the tested implementation SHA  
**Repository:** \`cleanheart/mx-nexus-atom\`  
**PR:** #36  
**Branch:** \`mission/m2-m5-corrective-20261211\`  
**Tested implementation SHA:** \`803d8cf113b657b3a62b97898b90b888b00c86bc\`

## Previous defects

1. \`_verify_identity_binding()\` checked artifact/source-map digests only when truthy, allowing absent bindings.
2. Identity metadata could be internally consistent without proving that the CFG's branch/jump edges still represented the original source program.
3. SHA-256 integrity could be mistaken for authorship/authenticity.

## Repair

Files: \`mx/semantic_identity_v08.py\`, \`tests/test_m2_m5_corrective_adversarial.py\`.

### Required digests

- \`artifact_digest\` must be exactly 64 lowercase hexadecimal characters and equal the digest of the emitted MXBC bytes.
- \`source_map_digest\` must have the required \`ATOM.CFG.SOURCE.MAP.V06:\` domain prefix followed by 64 lowercase hexadecimal characters.
- Missing, empty, null, malformed or mismatched values are rejected.
- The source-map digest is recomputed from the canonical source-map payload; it cannot be substituted by optional metadata.
- \`build.identity.artifact_digest\` and \`build.identity.source_map_digest\` must both be present and equal the core values.

### Source-to-CFG semantic binding

- \`SemanticBuildV08\` now retains the exact source text and source-level entry selector.
- The verifier checks that the retained source hashes to \`core.source_sha256\`.
- It recompiles that source through the v0.6 source-to-CFG path using the source-level entry selector. Normalized internal function IDs such as \`$fn0\` are not incorrectly reused as source entry names.
- It compares the rebuilt semantic model, typed IR, provenance, verified CFG, source map, source-map digest, MXBC bytes and dependent digests with the supplied core.
- This rejects structurally valid but semantically altered BRANCH/JUMP targets even when the attacker recomputes artifact, source-map and stored chain digests.

### Authenticity limitation

SHA-256 provides integrity and internal consistency, not authorship or authenticity. This architecture does not provide a trusted external build anchor or cryptographic signature. A party able to replace the entire source/build and all dependent digests can construct a new internally consistent build. Authenticity therefore remains an external trust-anchor/signature responsibility and is not claimed here.

## Differential / adversarial cases

| Scenario | Expected after repair | Actual CI result |
|---|---|---|
| Empty artifact digest | Reject | PASS |
| Empty/missing/null/malformed source-map digest | Reject | PASS |
| Missing identity digest field | Reject | PASS |
| Stale artifact digest | Reject against actual bytes | PASS |
| Recomputed artifact digest on altered MXBC | Reject source/CFG mismatch | PASS |
| Recomputed source-map digest on altered mapping | Reject source-map/source semantic mismatch | PASS |
| Structurally valid forged branch target | Reject source semantic rebuild mismatch | PASS |
| Structurally valid forged jump target | Reject source semantic rebuild mismatch | PASS |
| Self-consistent forged core | Reject source/identity binding mismatch | PASS |
| Source digest does not match retained source | Reject | PASS |
| Legacy compatibility and error contract | Preserve declared errors and regressions | PASS |

## Executed commands and evidence

GitHub Actions ran these commands on the exact tested SHA:

- \`python -m unittest tests.test_provenance_chain_v08 -v\` — 26 tests, OK.
- \`python -m unittest tests.test_m2_m5_corrective_adversarial -v\` — 26 tests, OK.
- \`python -m unittest discover -s tests -v\` — 816 tests, OK.
- \`python -m unittest tests.test_control_flow_compiler_v2 tests.test_control_flow_v2 -v\` — 31 tests, OK.
- \`python -m unittest tests.test_mxbc_v2_contract -v\` — 4 tests, OK.

**Push CI:** run 580, ID \`48792368831\`, job \`150008521861\`, SUCCESS.  
**Pull-request CI:** run 581, ID \`48792378501\`, job \`150008555570\`, SUCCESS.  
Both tested \`803d8cf113b657b3a62b97898b90b888b00c86bc\`.

## Finding

**M5: PASS.** Required digest enforcement, content binding, source-level CFG reconstruction, branch/jump semantic binding and authenticity limitation are implemented and covered by passing adversarial/regression tests on the exact SHA above.
