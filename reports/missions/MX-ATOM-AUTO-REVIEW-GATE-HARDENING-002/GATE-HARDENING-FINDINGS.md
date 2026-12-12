# MX-ATOM — Gate Hardening Findings

Mission: `MX-ATOM-AUTO-REVIEW-GATE-HARDENING-002`  
Repository: `cleanheart/mx-nexus-atom`  
Starting HEAD: `3bb396b6b7b5ab8df007e69c56968754baf9a232`  
Tested implementation SHA: `a4a84121dd34773eb73a9b1206183751c0f73e84`

## Finding disposition

| Finding | Source reproduction | Correction | Current disposition |
|---|---|---|---|
| F-001 PR CI trigger/SHA | Confirmed: old workflow was push-only; PR and push SHA semantics were not separated | Added push + pull_request workflow, explicit PR head vs synthetic merge fields, exact-head checkout/assertion, no secrets, no pull_request_target | PARTIAL — real PR event run unavailable because workflow is not on unchanged default branch |
| F-002 Registry trust/schema | Confirmed: repository registry uses roles List; old gate expected dict and trusted bundle copy | Added canonical v2 roles-map schema, exact role-entry schema, source SHA, byte digest, owner-approved version input; gate requires external trusted bytes | PARTIAL — current registry has no approved exact model IDs/lineage; source resolver/owner approval remains external |
| F-003 Model identity | Confirmed: fingerprint was treated as uniqueness evidence; returned ID not tied to exact approved pair | Exact provider/requested/returned model check; lineage uniqueness; fingerprint explicitly non-cryptographic | PARTIAL — existing runtime-selected identities have unknown lineage and must remain IDENTITY_UNVERIFIED |
| F-004 Finding binding | Confirmed: verification bound primarily to finding ID | Canonical content hash; verification binds ID/hash/reviewer/reviewed SHA; duplicate ID/content and severity disagreement separated | Hardened and covered by tests |
| F-005 Strict JSON | Confirmed: permissive default JSON parsing | Duplicate-key rejection, non-finite rejection, UTF-8 validation, 256 KiB cap, depth 32, strict response/finding schemas | Hardened and covered by tests |
| F-006 CI/artifact evidence | Confirmed: bundle claims could stand in for external CI/artifact evidence | Added Controller interface; verifies run/job/event/head/steps, artifact metadata and downloaded-byte SHA-256; evaluator blocks without Controller | PARTIAL — interface and fake-backed tests exist; live Controller adapter not implemented |
| F-007 Stale verdict | Confirmed: report/test SHA could diverge | Added manifest validator and this mission evidence manifest; implementation SHA and report-only commits distinguished | PARTIAL — manifest records tested implementation evidence; report-only commit is recorded in the subsequent manifest revision |
| F-008 Supply chain | Confirmed: workflow used mutable action tags | Pinned checkout, setup-python and upload-artifact to full commit SHAs; read-only contents permission; no secrets; no pull_request_target | Hardened; actual fork PR execution still unverified |

## Reproduction evidence

GitHub Actions failures were observed and used to drive repairs:
- Run `48911081200` failed on missing event binding and strict parser integration.
- Run `48911338443` exposed three adversarial test failures.
- Run `48911930603` exposed the distinction between GitHub artifact digest mismatch and downloaded-byte mismatch.
- The final implementation run `48912561194` passed all steps on exact SHA `a4a84121dd34773eb73a9b1206183751c0f73e84`.

These are confirmed test/implementation failures, not claims of an exploitable live provider attack.

## Overall

No four-provider API orchestration was added. No independent reviewer was fabricated. No merge, release, deployment, Main edit, Contract edit or PR #36 edit occurred.
