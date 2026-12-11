# M2 Implementation Report

**Repository:** `cleanheart/mx-nexus-atom`  
**Repair branch:** `mission/m2-m5-repair-20261211`  
**Implementation base:** PR #34 HEAD `83a01674781d8df09560dec6094857f7541df646`  
**Current source revision:** `474b7d76e0931b1b4e492548a403b48b341c4c4b`

## Changes

- Replaced the old value/delta/reference-offset minimizer API with immutable `FailureEvidence`.
- Original source, expected result, actual result, failure signature, seed and generator version are retained.
- Candidate acceptance requires exact equality with the original normalized failure signature.
- Candidates that are empty, not smaller, compile-rejected or do not reproduce the same mismatch are not accepted.
- Candidates are evaluated in deterministic size/source order.
- The selected final candidate is executed again before it is returned.
- Campaign JSONL records preserve original and minimized evidence side by side.
- Unexpected evaluator/runtime errors are not silently swallowed; only declared `SemanticIdentityError` candidate rejection is treated as non-reproduction.

## Added regression coverage

- Same +1 Int mismatch preserved.
- Different -1 mismatch rejected.
- No-failure candidate rejected.
- Deterministic candidate selection.
- Empty candidate rejected.
- Frozen original evidence cannot be reassigned.
- Final candidate is replayed and counted twice by the controlled evaluator test.

## Verification

Remote CI evidence is pending. No PASS is claimed until the exact tested SHA, event, run, job and step results are inspected.
