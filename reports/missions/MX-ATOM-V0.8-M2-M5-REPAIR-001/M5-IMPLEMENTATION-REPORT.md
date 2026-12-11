# M5 Implementation Report

**Repository:** `cleanheart/mx-nexus-atom`  
**Repair branch:** `mission/m2-m5-repair-20261211`  
**Implementation base:** PR #34 HEAD `83a01674781d8df09560dec6094857f7541df646`  
**Current source revision:** `474b7d76e0931b1b4e492548a403b48b341c4c4b`

## Changes

- `verify_provenance_chain_v08` now validates exact MXBC bytes and digest before semantic metadata access, decoding, source-map validation or downstream acceptance.
- MXBC must be exact `bytes`.
- Artifact digest must be a 64-character lowercase hexadecimal SHA-256 string.
- The verifier computes `hashlib.sha256(core.mxbc).hexdigest()` and compares it directly with `core.artifact_digest`.
- A mismatch raises the existing public `SemanticIdentityError`; no new public exception class was introduced.
- The calculated digest is reused in the provenance chain record.

## Added adversarial coverage

- Correct digest accepted.
- Modified MXBC bytes rejected specifically by the digest guard.
- Modified digest rejected.
- Missing digest rejected.
- Empty, short, non-hex, uppercase and non-string digests rejected.
- Valid alternate MXBC artifact with the original digest rejected.
- Malformed provenance/source-map container shapes are normalized to `SemanticIdentityError`.

## Verification

Remote CI evidence is pending. No PASS is claimed until the exact tested SHA, event, run, job and step results are inspected.
