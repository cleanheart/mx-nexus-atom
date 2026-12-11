# MX-ATOM V0.8 — Review Findings

**Tested implementation SHA:** \`803d8cf113b657b3a62b97898b90b888b00c86bc\`  
**PR:** #36 — Open / Draft / Unmerged

## Independence statement

Four genuinely independent concurrent reviewer agents were not available in this execution environment. The four role findings below are separated review checklists completed by the coordinating model against the source, tests and GitHub Actions evidence. They are **not** represented as four independent agents, human reviewers, or independent implementation proofs. Owner review remains the final independent decision.

## Agent 1 — M2 Security & Correctness

**Finding: PASS**

- Original source is compiled again to derive construct identity.
- Caller-supplied identity is not authoritative; a supplied value must match the source-derived value.
- Independent oracle recomputes original expected result.
- Production evaluator reruns original source for actual result.
- Stored expected/actual claims must match replayed results, including exact types.
- The legacy \`verify_original=False\` flag cannot disable replay.
- Forged expected, forged actual with matching forged signature, forged signature, identity mismatch, replay exception and no-longer-failing original are covered.
- Same-delta different-opcode rejection and the \`41+(7)\` ADD-selective regression remain covered.

Evidence: M2 focused 37/37; combined adversarial module includes M2 cases and passed 26/26; full suite 816/816.

## Agent 2 — M5 Provenance & Security

**Finding: PASS, with authenticity limitation recorded**

- Required artifact digest is enforced as a 64-character lowercase SHA-256 hex value.
- Required source-map digest is enforced with the \`ATOM.CFG.SOURCE.MAP.V06:\` domain prefix and a 64-character lowercase hex digest.
- Identity values must equal the core's values; absent values no longer bypass checks.
- Source map is recomputed from canonical payload.
- Retained source must hash to the core source digest.
- The original source is recompiled with its source-level entry selector. Internal normalized function IDs are not passed back as source names.
- Semantic model, typed IR, provenance, CFG, source map, MXBC bytes and digests must match the rebuilt source result.
- Structurally valid forged BRANCH and JUMP targets are rejected after their dependent unkeyed digests are recomputed.
- SHA-256 is documented as integrity, not authenticity. No external trust anchor/signature is claimed.

Evidence: provenance-chain 26/26; combined adversarial module 26/26; CFG/IR 31/31; full suite 816/816.

## Agent 3 — Adversarial Test Quality

**Finding: PASS for the tested cases**

- Adversarial tests exercise both rejection and valid regression paths.
- M2 original replay tests use the actual minimizer entry point; the test-only defect fixture remains limited to exercising real compiler/VM failure paths.
- M5 forged artifact/CFG tests retain structural validity, recompute dependent digests, then assert source binding rejection.
- Existing V0.1, bytecode and frozen MXBC v2 compatibility tests remain enabled.
- Full Actions job ran every required step; all step conclusions were SUCCESS.
- No test skip/disable was introduced to make CI green.

Evidence: 816 full suite; M2 focused 37; provenance 26; combined adversarial 26; V0.1/bytecode 14; frozen MXBC v2 4.

## Coordinator — Engineering, State & Evidence

**Finding: PASS for implementation and CI; no merge authorization**

- Current PR head at tested revision: \`803d8cf113b657b3a62b97898b90b888b00c86bc\`.
- Push event run 580 / ID \`48792368831\`, job \`150008521861\`: SUCCESS.
- Pull-request event run 581 / ID \`48792378501\`, job \`150008555570\`: SUCCESS.
- Both events tested the exact same SHA.
- PR #36 remains Open / Draft / Unmerged.
- Main SHA \`7f2d7894e438123684e755031c279aa95191b69a\` was read for state verification; no Main write was performed.
- PR changed-file list contains no frozen Contract file; no Contract write was performed.
- No Production, release, deployment, merge, force push or history rewrite action was performed.

## Review conclusion

Role-separated review findings are recorded. The required four-role perspectives are covered, but independent concurrent reviewer execution is unavailable and is not claimed. Technical evidence supports M2/M5 PASS and PR #36 readiness for Owner Review, subject to the Owner's independent decision and the explicit authenticity limitation.
