# M2/M5 Repair and Regression Report

**Candidate SHA:** `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`  
**Code Author:** ChatGPT (sole code author)  
**Review phase:** frozen; no source repair permitted during this phase.

## Repair already present before review freeze

### M5
- `_verify_identity_binding` compares `identity.semantic_digest` with the digest reconstructed from the expected canonical semantic record.
- It compares `identity.provenance_digest` with the digest reconstructed from core source SHA, language and provenance.
- It requires the canonical record to equal the complete expected semantic record, preventing extra/unbound fields.
- New adversarial cases forge each digest while recomputing the outer provenance-chain digest, reject non-string digest values and reject canonical record extension.
- A valid compiled build remains accepted.

### M2
- Minimizer recomputes original failure signature from expected/actual values.
- Candidate reduction requires reproducible failure and source-derived construct identity, not numeric delta alone.
- Candidate ordering is deterministic and the final candidate is replayed.
- Existing tests include forged signature/expected value, no-failure candidates, same-delta/different-opcode and ADD-specific 41+7 regression.
- Independent oracle and direct Function Call/While/For tests are included.

## Exact-head regression evidence

Push run #636 / ID `48857994552` / job `150241267880` — SUCCESS.
PR run #637 / ID `48858008182` / job `150241241762` — SUCCESS; actual PR head matches candidate SHA.

| Suite | Exact-head result |
|---|---:|
| Full repository | 836/836 |
| M2 focused | 52/52 |
| M5 provenance chain | 26/26 |
| New M5 identity binding | 5/5 |
| Reviewer adversarial suite | 26/26 |
| Combined M2/M5 adversarial | 41/41 |
| P0-010 | 29/29 |
| Language v0.2 | 17/17 |
| Integrated compiler/runtime | 11/11 |
| Compiler vertical slice | 13/13 |
| Structured CFG/IR | 31/31 |
| V0.1 compatibility + bytecode | 14/14 |
| Frozen MXBC v2 contract | 4/4 |

Focused counts overlap the full repository suite and must not be summed.

## Important limits
- These are implementation-author and CI results, not independent reviewer approvals.
- The five historical reproductions listed in the reproduction report still require explicit execution at frozen SHA; only the new M5 identity unit suite is explicitly covered by a dedicated current CI step.
- Required checks/ruleset enforcement and external deployment controls remain NOT VERIFIED.
- A standalone normative v0.8 language/provenance specification was not found; reviewers must identify requirements from the documented source material and flag ambiguity.
- SHA-256 is integrity/internal consistency, not trusted authorship.
- The provenance gate is post-emission defense-in-depth.

## Review-to-repair protocol after collection
Do not alter the frozen candidate. Once raw reports are collected:
1. Classify each finding as confirmed, not reproduced, duplicate, out of scope or specification ambiguity.
2. Reproduce confirmed findings from a clean checkout of the exact candidate SHA.
3. Create a new repair branch from `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`; never amend or rewrite the candidate.
4. Implement the smallest safe repair and add a regression test.
5. Run focused, M2/M5, full suite, compatibility and frozen-contract tests.
6. Obtain exact-head Push and PR CI evidence on the new SHA.
7. Request fresh independent review on that new exact SHA.
8. Preserve all original reviewer reports and candidate evidence.

No repair has been performed during this freeze.