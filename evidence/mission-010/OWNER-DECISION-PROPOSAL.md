# Mission 010 — Owner Decision Proposal

**Status:** DECISION REQUIRED — no canonical contract has been changed by this proposal.

## 1. Proposed normative baseline

Use the existing frozen main document `docs/architecture/mxbc-v2-binary-contract-v1.0.md` as the v2.0 target. This is consistent with the current Mission 010 Owner Directive, which explicitly describes its field widths and says Mission 009's implementation must not be assumed canonical.

The Mission 009 candidate document added by PR #11 is not to replace the frozen main document silently.

## 2. Seven original decisions

| Item | Proposal | Reason |
|---|---|---|
| CONSTANTS | Adopt frozen 16-byte record | Fixed 7-byte reserved area is explicit and future parsing remains unambiguous |
| TYPES | Adopt frozen 6-byte payload with two (type_id,reserved) records | Strict zero-reserved validation |
| FUNCTIONS | Adopt frozen field order and u16 parameter_count; do not serialize explicit code_start/code_count | Function ranges can be derived from ordered contiguous block descriptors; no demonstrated need for redundant range fields |
| DEBUG | Adopt frozen 24-byte record including source_end and u32 line/column | Preserve full source span and width contract |
| INTEGRITY | Adopt frozen u16 algorithm_id + u16 digest_length + 32-byte SHA-256 | Explicit algorithm and digest framing; require (1,32) |
| Constant ordering | Type ID, then signed numeric Int order, then Bool false/true | Matches normative canonical value ordering and cross-platform deterministic representation |
| KILL_LOCAL | Await explicit A/B selection below | Frozen VM no-op conflicts with current candidate clear/uninitialize runtime |

## 3. KILL_LOCAL owner decision

- **Option A — preserve frozen semantics:** verifier clears the initialized bit; VM opcode is a deterministic no-op. A verified artifact cannot subsequently load the killed local because the verifier rejects it. The runtime's opcode handler must not clear the actual local value.
- **Option B — revise semantics:** VM clears the local value and marks it uninitialized; killing an uninitialized local traps; a later load traps; a subsequent store can initialize it again. This requires an explicit normative contract revision/approval because it changes the frozen runtime semantics.

**Technical recommendation:** Option B is more internally intuitive for a lifetime-ending operation and aligns the runtime value state with verifier state. However, Option A is the only choice that preserves the currently frozen document without a semantic revision. No option is selected by the implementation team.

## 4. Version and compatibility policy

Observed facts:
- PR #11 is open and unmerged; its candidate source is not on main.
- GitHub Releases returned an empty list at audit time.
- No standalone `.mxbc` binary fixture was found in the Mission 009 branch tree.
- External consumers, private distributions, or locally retained artifacts cannot be established from repository evidence alone.

| Policy | Technical cost | Compatibility risk | Migration cost | Extensibility | Security impact | Assessment |
|---|---|---|---|---|---|---|
| A — frozen v2.0 | High: revise candidate encoder/decoder/tests to frozen layout | Low for known consumers because no release is evidenced; unknown external use remains | Low for repo; external users need confirmation | Good; frozen reserved fields and explicit widths remain | Strong if strict decoder rejects every noncanonical field | **Recommended** |
| B — new contract revision | Medium: preserve current candidate and author a new normative revision/version identity | Risk of confusing v2.0 candidates and split consumers | Medium/high; versioning, dispatch, fixtures and migration docs required | Highest if new revision is deliberately designed | Safe only with explicit version selection and no sniffing/fallback | Not recommended absent a demonstrated need |
| C — explicit compatibility transition | Highest: dual format profiles, migration tool/policy, dual fixtures and compatibility matrix | Medium; two candidate formats must be kept distinct | High | Good but creates long-lived dual-format burden | Safest migration only if external artifacts/consumers are discovered | Use only if external use is confirmed |

**Recommended decision: Option A.** Keep the frozen main v2.0 contract and correct the unmerged candidate implementation. Do not label the Mission 009/PR #11 layout canonical. If external consumers are later identified, pause and return to the owner before altering the version policy.

## 5. Authentication and integrity

Retain SHA-256 integrity in v2.0. The digest detects accidental or malicious byte changes only when the expected digest is trusted; it does not authenticate the producer and does not prove safe execution. A digital signature/provenance mechanism should be a separately versioned security extension with key identity, trust policy, signature algorithm agility, and verification policy. Do not overload the 36-byte v2.0 integrity payload.

## 6. Approval record

No decision is approved by this file. Required owner response:
1. KILL_LOCAL: Option A or Option B.
2. Version policy: Option A, Option B, or Option C.
3. Confirm that the main frozen v2.0 document remains the normative target (the current directive strongly indicates yes).
4. If Option B is selected for KILL_LOCAL or version policy, authorize a named contract revision before implementation of that change.

Until those decisions are recorded, implementation is limited to read-only audit, test inventory, and non-normative preparation.
