# M2 Adversarial Test Report

Tested HEAD: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

Final Fake Test suite: 36/36 PASS.

Covered adversarial cases include:

- Missing, malformed, wrong and stale SHA values.
- Wrong PR head/base and synthetic merge SHA.
- Missing, wrong and ambiguous PR association.
- Wrong event and failed workflow run.
- Missing jobs, malformed job entries, missing required steps and failed steps.
- Optional skipped step accepted; required skipped step rejected.
- Missing/expired artifact, wrong run binding and digest mismatch.
- Missing/ambiguous/tampered manifest and duplicate JSON keys.
- Missing token, HTTP 403/404, timeout and malformed API payload.
- Disallowed redirect host.
- Allowed artifact redirect with Authorization absent from the second request.

No Fake Test failures remain at the final tested SHA.
