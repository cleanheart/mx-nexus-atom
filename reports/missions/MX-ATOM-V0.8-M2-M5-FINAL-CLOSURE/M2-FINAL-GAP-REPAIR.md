# MX-ATOM V0.8 — M2 Final Gap Repair

**Status:** PASS on the tested implementation SHA  
**Repository:** \`cleanheart/mx-nexus-atom\`  
**PR:** #36  
**Branch:** \`mission/m2-m5-corrective-20261211\`  
**Tested implementation SHA:** \`803d8cf113b657b3a62b97898b90b888b00c86bc\`

## Previous defects

1. \`minimize_counterexample(..., verify_original=False)\` could skip original-source execution.
2. The original expected value was accepted from stored evidence rather than recomputed with the independent oracle.
3. The original actual value was not necessarily replayed through the evaluator.
4. A caller-supplied construct identity was accepted when non-null.
5. Evidence with mutually consistent forged expected/actual/signature values could evade a check that only compared stored fields.

## Repair

File: \`mx/v08_property_campaign.py\`, \`minimize_counterexample\`.

- The original source is compiled again to recompute arithmetic construct identity.
- If supplied, the caller's identity is compared with the recomputed identity; mismatch or malformed identity raises \`ValueError\`.
- The independent oracle recomputes the original expected value.
- The evaluator re-executes the original source to obtain the actual value.
- Both replay results must match the stored evidence, including exact Python value types.
- A source that no longer fails is rejected.
- The legacy \`verify_original\` parameter remains for API compatibility, but \`False\` no longer disables replay.
- Candidate expected values remain untrusted; candidate actual and expected values are recomputed. The final selected candidate is replayed again.

## Differential / adversarial cases

| Scenario | Expected after repair | Actual CI result |
|---|---|---|
| Valid original ADD failure | Replay confirms oracle/evaluator mismatch; reduction may proceed | PASS |
| Forged expected, matching forged signature | Reject against independent oracle | PASS |
| Forged actual, matching forged signature | Reject against fresh evaluator result | PASS |
| Forged original signature | Return \`NO_REDUCTION\`; record \`forged_signature\` | PASS |
| Forged construct identity | Reject against source-derived identity | PASS |
| Original source no longer fails | Reject original evidence | PASS |
| Original replay raises exception | Raise controlled \`ValueError\`; do not minimize | PASS |
| Same integer delta but SUB instead of ADD | Reject different construct identity | PASS |
| \`41+(7)\` ADD-selective regression | Preserve ADD construct and expected/actual mismatch | PASS |
| Candidate expected value forged | Ignore supplied value; recompute with oracle | PASS |

The original-source replay and identity tests are in \`tests/test_m2_m5_corrective_adversarial.py\`; the existing property-campaign regression remains in place.

## Executed commands and evidence

GitHub Actions ran these commands on the exact tested SHA:

- \`python -m unittest discover -s tests -v\` — 816 tests, OK.
- \`python -m unittest tests.test_semantic_identity_v08 tests.test_m2_m5_corrective_adversarial.M2MinimizerRejectionTests tests.test_m2_m5_corrective_adversarial.M2CampaignFailureBranchTests -v\` — 37 tests, OK.
- \`python -m unittest tests.test_m2_m5_corrective_adversarial -v\` — 26 tests, OK.

**Push CI:** run 580, ID \`48792368831\`, job \`150008521861\`, SUCCESS.  
**Pull-request CI:** run 581, ID \`48792378501\`, job \`150008555570\`, SUCCESS.  
Both tested \`803d8cf113b657b3a62b97898b90b888b00c86bc\`.

## Finding

**M2: PASS.** Original source replay, independent expected recomputation, actual evaluator replay, construct identity recomputation and adversarial rejection cases all passed on the exact SHA above. No test was skipped or disabled to obtain the result.
