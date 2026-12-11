# MX-ATOM Security Foundation
## Security by Construction — Owner-approved direction (recorded as a proposal baseline)

**Mission:** `MX-ATOM-SEC-FOUNDATION-001`  
**Status:** FOUNDATION PRINCIPLE RECORDED; implementation and full audit NOT COMPLETE  
**Repository:** `cleanheart/mx-nexus-atom`  
**Baseline main SHA at branch creation:** `7f2d7894e438123684e755031c279aa95191b69a`  
**Audit comparison target:** PR #36 head `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`  
**Branch:** `mission/atom-security-foundation-001`  
**Scope restriction:** This document does not authorize changes to main, production, Contract, PR #36, or existing compiler/runtime code.

## 1. Core principle

ATOM shall be designed around **Verifiable Integrity by Construction**:

1. No unauthorized operation may be executed.
2. No security-relevant change may be accepted without validation.
3. Every security-relevant decision must have reproducible, integrity-protected evidence.
4. A failed, missing, ambiguous, stale, or unverifiable security check must fail closed for the protected operation.
5. Detection claims must distinguish what was detected from what is merely suspected. Logs do not, by themselves, identify a real-world attacker.

The motivating sequence example (expected 1..10) is a model for integrity constraints, not a universal rule that every collection must be unique or ordered. Each data structure must declare its semantics: ordered sequence, unique set, multiset, or general collection. Validation must enforce the declared contract, not impose uniqueness/order where repetition or reordering is valid.

## 2. Required integrity properties

- **Completeness:** required fields, records, sections, and steps are present.
- **Uniqueness:** identifiers declared unique cannot be duplicated.
- **Ordering:** order-sensitive structures match their canonical order.
- **Identity:** an entity cannot be silently substituted for another.
- **Provenance:** source and transformation lineage are verifiable.
- **Canonical representation:** one accepted representation exists where canonical form is required.
- **Authenticity:** integrity checks are anchored to a trusted signer/key or external trust root when authenticity is required.
- **Authorization:** operations require explicit, scoped capabilities.
- **Resource safety:** memory, stack, execution, recursion, and I/O budgets are bounded.
- **Auditability:** security decisions produce structured, tamper-evident evidence.

## 3. Security lifecycle

**Prevent → Detect → Trace → Contain → Recover**

Security controls must span Source → Parser/AST → Type/Semantic Checker → CFG/IR → MXBC encoder/decoder/verifier → Runtime → Host capability boundary → Evidence/audit layer.

## 4. Threat-model requirements

The formal threat model must cover at least:
- malformed and adversarial source input;
- duplicate, missing, reordered, or substituted semantic records;
- compiler-stage and source-to-artifact substitution;
- malformed or tampered MXBC, including recomputed untrusted checksums;
- forged provenance and stale build evidence;
- invalid CFG targets, type confusion, uninitialized reads, and control-flow violations;
- runtime resource exhaustion and memory-lifetime leakage;
- unauthorized file, network, process, and host access when such features are introduced;
- compromised or malicious dependencies/build actions;
- prompt injection and untrusted output from AI reviewers;
- stale, duplicated, non-independent, or wrong-SHA review evidence;
- failure of an API, verifier, artifact upload, or audit-log destination.

## 5. Required response policy

For protected execution or publication:
- missing/invalid verification => reject;
- version or schema ambiguity => reject;
- digest mismatch => reject;
- signature/trust-anchor failure where required => reject;
- missing permission => deny and record;
- resource budget exceeded => terminate safely and record;
- reviewer disagreement or missing independent evidence => BLOCKED, not PASS.

Do not claim that a language alone can prevent every exploit. The design must state its trust boundary and residual risks.

## 6. Existing-work audit rule

Every legacy feature must be classified as:
- **ALIGNED:** demonstrably enforces the principle within its declared scope;
- **GAP:** useful control exists but does not cover the full security property;
- **CONFLICT:** implementation or normative contract contradicts the intended security property;
- **NOT APPLICABLE YET:** capability is not present in the language subset;
- **NOT VERIFIED:** insufficient source/test/evidence to decide.

A finding must include exact commit, file/line, applicable version/scope, reproducible evidence, severity, and corrective path. Do not call a design limitation a confirmed exploit without a reproducer.

## 7. Implementation phases

0. Threat model, trust boundaries, security invariants, version matrix, and failure policy.
1. Integrity primitives: completeness, uniqueness, ordering, canonicalization, identity and provenance.
2. Compiler-stage integrity and source-to-MXBC provenance.
3. MXBC structural verification, cryptographic integrity, authenticity and trust anchors.
4. Runtime memory, stack, control-flow, and resource containment.
5. Capability-based host access before adding I/O or host calls.
6. Security monitoring, tamper-evident audit records, and incident containment.
7. Independent red-team, fuzz, mutation, differential, property-based and (where tractable) formal verification.
8. Release qualification with reproducible evidence and explicit residual-risk statement.

## 8. Governance

- Project Owner retains final decision authority.
- Implementation ChatGPT is the sole code author for a given mission.
- Independent reviewers inspect and report; they do not silently modify implementation.
- A self-audit is not an independent review.
- Reviewer PASS is not merge authorization.
- Main, Production and Contract remain unchanged without explicit Owner approval.
- Work starts on an isolated mission branch; no merge, release, force-push, or destructive action is implied by this document.

## 9. Initial acceptance criteria for the foundation

The foundation is not complete until:
1. threat actors, assets, trust boundaries, assumptions and non-goals are explicit;
2. security invariants are testable and version-scoped;
3. legacy conflicts and gaps are mapped to exact source revisions;
4. every high/critical finding has a reproducer or is explicitly marked unverified;
5. remediation is prioritized and backward-compatibility impact is documented;
6. an independent reviewer challenges the specification;
7. Owner approves implementation scope.

