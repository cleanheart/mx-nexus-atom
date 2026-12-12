# Registry Compatibility Report

## Observed source format

The real repository file is:

`reports/missions/MX-ATOM-AUTO-INDEPENDENT-REVIEW-001/AI-REVIEWER-REGISTRY.json`

Its `roles` field is a four-element List. The old evaluator expected a Dictionary. The integration test reads this exact repository JSON and exercises conversion.

## Canonical format

Schema: `MX-ATOM-TRUSTED-REVIEWER-REGISTRY-2`

Top-level fields:
- `schema`
- `version`
- `source_sha`
- `roles` (Dictionary with exactly the four required role names)
- `digest_sha256`

Each role entry has exactly:
- `provider`
- `approved_model_id`
- `lineage_id`
- `identity_status` (`VERIFIED` or `IDENTITY_UNVERIFIED`)
- `required`

Registry verification checks the exact trusted Base SHA, raw-byte SHA-256, canonical internal digest, exact schema, exact role set, role-entry fields and externally supplied owner-approved version.

## Compatibility result

The actual legacy registry converts to the canonical map, but its model selections are environment variables or runtime-discovered models. It contains no owner-approved exact model IDs and no lineage proof. All four converted entries therefore remain `IDENTITY_UNVERIFIED`. This is the correct fail-closed result.

The evaluator no longer trusts a registry copied into the reviewer bundle. It requires registry bytes and trust metadata supplied outside the bundle. The trusted source resolver and owner-approval authority are still Controller responsibilities; they are not simulated by this implementation.
