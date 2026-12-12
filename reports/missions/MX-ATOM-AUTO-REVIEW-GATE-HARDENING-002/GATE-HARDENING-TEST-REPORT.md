# Gate Hardening Test Report

Final tested implementation SHA: `a4a84121dd34773eb73a9b1206183751c0f73e84`

GitHub Actions run `48912561194`, job `150431377981`:
- Focused hardening suite: 31 tests, PASS.
- Existing auto-review gate suite: 31 tests, PASS.
- Full repository suite: 322 tests, PASS.
- All steps completed successfully.

The hardening tests cover the required 22 scenarios: registry List/Dictionary compatibility; bundle registry tampering; Base SHA mismatch; returned Model ID mismatch; aliases sharing lineage; duplicate Finding ID; duplicate content; forged verification; duplicate JSON key; NaN/Infinity; size limit; nesting limit; wrong PR Head SHA; synthetic merge SHA misuse; push-as-PR mismatch; artifact hash forgery; expiry; stale verdict; missing reviewer; malicious output; fork secret exposure; and workflow permission escalation.

Additional coverage includes real repository registry JSON conversion, invalid UTF-8, exact workflow security checks, owner-approved registry version mismatch and downloaded-byte hash mismatch.

The final test report is based on GitHub Actions logs, not a locally inferred test count. Earlier failed runs are retained as failure evidence and were not relabelled as passes.
