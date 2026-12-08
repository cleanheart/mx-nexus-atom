# MX-ATOM Language Advancement P0-001 — Contract Reconciliation Evidence

Date: 2026-12-08
Repository: `cleanheart/mx-nexus-atom`
Development branch: `mission/atom-language-advancement-p0-001`
Stacked review: PR #13, based on PR #11 candidate branch

## Immutable reference

- Frozen MXBC v2.0 contract path: `docs/architecture/mxbc-v2-binary-contract-v1.0.md`
- Frozen contract blob SHA: `c01268d49cda864254cd70cc012f9d88e3df7fac`
- Main HEAD observed during audit: `7f2d7894e438123684e755031c279aa95191b69a`
- PR #11 candidate base/head: `mission/mxbc-v2-full-compatibility-001` / `78fb811c0437664657c4175ff5d4f3663bfdc6de`
- Initial development branch was created from the exact PR #11 candidate head. PR #11 itself was not modified.

## Audit findings

The PR #11 candidate codec did not match several normative field layouts in the frozen contract:

1. CONSTANTS: candidate encoded 12-byte records; contract requires 16 bytes (type u8, seven reserved zero bytes, value 8 bytes).
2. FUNCTIONS: candidate used an 8-bit parameter count and extra function-level code-range fields; contract specifies a 16-bit parameter count and only the ordered fields plus per-block descriptors.
3. DEBUG: candidate encoded five-field 16-byte records; contract requires six u32 fields in 24-byte records.
4. INTEGRITY: candidate encoded a 32-bit algorithm value without a separate digest-length field; contract requires u16 algorithm ID, u16 digest length, and 32-byte digest.
5. Signed Int canonical ordering: candidate sorted little-endian byte strings, which is not equivalent to signed numeric order.
6. KILL_LOCAL runtime behavior: candidate cleared the concrete local slot, conflicting with the Owner Decision that runtime execution is a deterministic no-op while only verifier abstract initialization state is cleared.

## Implemented changes in this branch

- Updated `mx/bytecode_v2.py` to use the frozen CONSTANTS, FUNCTIONS, DEBUG, and INTEGRITY layouts.
- Updated constant canonicalization and decoder validation to use signed numeric Int ordering.
- Updated `tests/test_mxbc_v2_roundtrip.py` with layout/field-order assertions and signed-order regression coverage; updated DEBUG fixtures to six fields.
- Updated `mx/runtime_mxbc_v2.py` so KILL_LOCAL leaves concrete locals and operand stack unchanged; added a stack-preservation regression test.
- No change to the frozen contract document, MXBC v1, Main, PR #11, or other mission branches.

## Verification state

- Source and test files were committed to this development branch through GitHub.
- GitHub Actions for the current PR head: NOT YET OBSERVED at the time this evidence was written.
- Local execution: NOT RUN.
- Independent agent review: NOT AVAILABLE in this execution environment.
- Four-seat parallel review: NOT CLAIMED.
- Merge/release/deployment: NOT AUTHORIZED and NOT PERFORMED.

A test authored in this branch is not a passing test until a workflow run on the exact final head reports success. Historical CI from PR #11 applies only to its own commit SHA.
