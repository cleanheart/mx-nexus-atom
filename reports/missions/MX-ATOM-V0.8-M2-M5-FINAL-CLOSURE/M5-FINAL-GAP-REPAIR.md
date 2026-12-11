# MX-ATOM V0.8 — M5 Final Security and Provenance Report

**Verdict: PASS**  
**Tested code/test SHA:** `d8f3942ccc905e68a7b9a194c8e637a17bc105ba`  
**PR:** #36 — Open / Draft / Unmerged

## Re-verification scope

Implementation file: `mx/semantic_identity_v08.py`. No new M5 implementation change was required in this follow-up; the existing source-bound verifier was re-tested at the exact current SHA.

Verified properties:

- `artifact_digest` is required, lowercase hexadecimal SHA-256, and must match the emitted MXBC bytes.
- `source_map_digest` is required, must use the declared `ATOM.CFG.SOURCE.MAP.V06:` prefix and valid digest encoding, and must match the recomputed source-map payload.
- Build identity digests must match the core digests.
- Original source is retained and recompiled through the v0.6 semantic backend using the source-level entry selector.
- Rebuilt semantic model, typed IR, provenance, verified CFG, source map, source-map digest, MXBC bytes and dependent digests are compared with the supplied build.
- Structurally valid but forged BRANCH/JUMP targets are rejected by source semantic rebuild comparison.
- Forged source-map bindings, stale artifact digests, swapped build identity/core pairs and forged internally consistent semantic cores are rejected.
- Malformed provenance input follows the declared `SemanticIdentityError` contract.

## Executed evidence

- `python -m unittest tests.test_provenance_chain_v08 -v` — **26 tests, OK**.
- Full repository suite — **831 tests, OK** on the same SHA.
- Combined M2/M5 adversarial suite — **41 tests, OK** on the same SHA.

Exact SHA CI:
- Push run 600 / ID `48795310296` / job `150018776486` — SUCCESS.
- Pull-request run 601 / ID `48795319341` / job `150018806374` — SUCCESS.

Both workflow jobs executed the full suite, M2 focused tests, M5 provenance-chain tests, combined adversarial tests, compatibility tests and MXBC v2 contract tests. All workflow steps completed successfully.

## Security boundary / known limitation

SHA-256 provides integrity and internal consistency, not trusted authorship or authenticity. No external trusted build anchor or cryptographic signature is implemented or claimed. A legitimate separately compiled build for another source can be internally valid; source binding proves consistency with the source retained in that build, not who authored or approved it.

The v0.8 provenance gate is post-emission defense-in-depth: the v0.6 backend emits its artifact before the v0.8 verifier accepts or rejects the build. Rejection prevents a verified build result from being returned, but does not retroactively prevent the backend from having emitted bytes.

## M5 conclusion

**M5: PASS** for the required digest, identity, source-binding, CFG/branch/jump correspondence and adversarial rejection properties on exact tested SHA `d8f3942...`. No unnecessary M5 implementation changes were made.
