# F-005 Trusted Build Attestation Design

Mission: MX-ATOM-V09-EXECUTABLE-SEMANTIC-INTEGRITY-REPAIR-001  
Status: **DESIGNED / NOT IMPLEMENTED**  
Reason: trusted signing identity, verifier trust roots and repository workflow permissions have not been approved or configured in this mission.

## 1. Security distinction

Semantic integrity answers: "Does this decoded MXBC implement the executable semantics of this exact Source and build context?"

Authenticity answers: "Was this Source/MXBC/semantic statement produced by an authorized builder under an approved workflow?"

SHA-256 alone answers neither signer identity nor authorization. A party able to replace the artifact and manifest can recompute unkeyed hashes. F-002 semantic comparison prevents an executable mismatch; F-005 requires an authenticated statement and trusted verification policy.

## 2. Proposed signed statement

Use a standard signed provenance envelope, preferably DSSE carrying an in-toto Statement. The statement should bind:

### Subjects
- Exact Source bytes SHA-256.
- Complete MXBC binary SHA-256.
- Canonical executable semantics SHA-256.
- Identity manifest bytes SHA-256.

### Predicate
- Attestation schema and version.
- Compiler repository and exact commit SHA.
- Compiler release/build identity.
- Workflow file path and workflow revision.
- GitHub workflow run ID, attempt, event type and exact tested commit SHA.
- PR number and head/base SHA when applicable.
- Target MXBC version and frozen contract revision.
- Build language, entry function and relevant compiler flags.
- Builder identity and issuer.
- Test suite and verification outcome references.

The signed statement must not claim that tests ran unless the attestation producer captured the exact job/step evidence.

## 3. Signing model

Preferred deployment candidate: keyless signing using the CI provider's OIDC workload identity, with a Sigstore-compatible transparency-backed signature. The workflow receives a short-lived signing identity; no long-lived private key is stored in the repository.

Alternative: an offline release signer using a hardware-backed or isolated private key. Its public key fingerprint and rotation/revocation policy must be distributed through an independently trusted channel.

Neither option is enabled here. No secret, token, private key, OIDC permission, GitHub setting or repository secret was created or changed.

## 4. Verification policy

A verifier must:
1. Verify DSSE signature and payload type.
2. Validate certificate chain / issuer against an explicit trust root.
3. Validate signer subject: exact repository, approved workflow path, ref and builder identity.
4. Validate transparency-log inclusion and certificate validity at signing time, where applicable.
5. Enforce an allow-list of compiler revisions and MXBC contract versions.
6. Compare attested Source, MXBC, canonical semantics and manifest digests with the files being verified.
7. Reject revoked identities, expired policy exceptions, unknown schema versions and missing required predicate fields.
8. Keep semantic verification mandatory; a valid signature must never bypass Source-to-decoded semantic comparison.

The trust root and policy must be supplied out-of-band or through an owner-approved trusted configuration. A public key embedded only in the same unsigned package is not a trust anchor.

## 5. Threat boundaries and risks

- A compromised authorized workflow can sign malicious output unless workflow provenance, branch policy and review requirements are independently enforced.
- A compromised source revision can be legitimately signed; signatures do not prove source correctness.
- OIDC claims must be constrained to exact repository/workflow/ref identities.
- Key rotation, revocation, transparency service outage and offline verification require explicit policy.
- Private-repository artifact-attestation availability and plan entitlement must be checked before selecting a provider-specific implementation.

## 6. Owner decisions required before implementation

- Approve signing provider and trust root.
- Approve exact workflow identities permitted to sign.
- Approve branch/ref policy and required independent review.
- Approve keyless OIDC or offline hardware-backed signer.
- Approve verifier trust-root distribution, revocation and rotation policy.

Until those decisions and real signature verification exist, authenticity remains **PARTIAL / NOT VERIFIED**. F-005 is not closed by the F-002 repair.
