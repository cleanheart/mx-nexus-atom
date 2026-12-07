# Mission 010 — Implementation Baseline Preservation Snapshot

**Mission:** MX-ATOM-MXBC-CANONICAL-CONTRACT-RECONCILIATION-P0-010  
**Approved branch:** `fix/mxbc-canonical-contract-reconciliation-p0-010`  
**Owner-approved starting HEAD:** `dc6ee807fd33fe04ffea0bdefef1899d9c1a0fe7`  
**Snapshot date:** 2026-12-07  
**Phase:** Implementation authorized; source edits not yet recorded in this snapshot.

## 1. Ref verification before implementation

| Ref | Observed SHA | Required preservation |
|---|---|---|
| Mission 010 branch | `dc6ee807fd33fe04ffea0bdefef1899d9c1a0fe7` | Authorized working branch |
| main | `7f2d7894e438123684e755031c279aa95191b69a` | Must remain unchanged |
| Mission 009 branch | `1e0e1fde580db30afb8994aef310057822c7e9be` | Must remain unchanged |
| Mission 008 branch | `086a2459e63973e54dcfcfd143118d2ba274418c` | Must remain unchanged |
| Frozen MXBC v2.0 contract blob on main | `c01268d49cda864254cd70cc012f9d88e3df7fac` | Normative; immutable |

## 2. Source/test blob identities at the approved starting HEAD

| Path | Blob SHA |
|---|---|
| `mx/bytecode_v2.py` | `db7bb9198dedaa12ca17140c3811612229a825ce` |
| `mx/runtime_mxbc_v2.py` | `61109f6887291dba215561247e316a7b40ac8779` |
| `mx/opcodes_v2.py` | `8075c5397419decf4316a6f29d550a364d7c3263` |
| `tests/test_mxbc_v2_contract.py` | `8e0abcde29f3387836fd9afc8d9f1ca13307fb5c` |
| `tests/test_mxbc_v2_roundtrip.py` | `aba0010cbd3802a7a134e9109e2e4675f81a1dd8` |
| `tests/test_mxbc_v2_adversarial.py` | `49f1514d3501d7884c2df6180dce28759a156cf3` |

## 3. Confirmed pre-implementation discrepancies

The current candidate implementation at the approved HEAD does not yet conform to the frozen contract:

- CONSTANTS encoder/decoder use 12-byte records; frozen contract requires 16-byte records.
- TYPES candidate payload is 4 bytes; frozen contract requires 6 bytes.
- FUNCTIONS candidate record serializes a candidate-specific fixed layout with u8 parameter count and explicit code-range fields; frozen contract requires the exact declaration order and u16 parameter count, with no serialized code-range fields.
- DEBUG candidate records are 16 bytes; frozen contract requires 24-byte records containing six u32 fields.
- INTEGRITY candidate payload uses u32 algorithm plus digest; frozen contract requires u16 algorithm, u16 digest length, and 32-byte SHA-256.
- Int constant canonicalization currently uses raw little-endian bytes; frozen contract requires signed numeric ascending order.
- Runtime KILL_LOCAL currently assigns `None` to the local; frozen contract requires a deterministic no-op. The verifier must independently clear the abstract initialized bit.

## 4. Existing regression baseline

Mission 009 recorded a full repository baseline of **422 passing tests**. Mission 010 must preserve and rerun the complete suite; no test may be removed or weakened. The exact source baseline for Mission 009 remains `0918cc71ff0f8410f4d71aeeb005e50dbf7d2954`.

## 5. PR and release safety

At the pre-implementation audit, PRs #5, #6, #7, and #11 were observed open and unmerged. They are not authorized for merge. No merge, release, deployment, or change to `main` is authorized by Mission 010.

## 6. Verification status

This file is a ref/source identity snapshot, not a test result. No Mission 010 source change, test execution, demo execution, or CI PASS is claimed by this snapshot. The completion verdict remains pending implementation and independent review.
