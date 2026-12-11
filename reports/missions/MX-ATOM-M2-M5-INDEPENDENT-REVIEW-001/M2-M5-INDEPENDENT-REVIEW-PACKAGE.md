# MX-ATOM M2/M5 Independent Review Package

Mission: `MX-ATOM-M2-M5-INDEPENDENT-REVIEW-001`
Repository: `cleanheart/mx-nexus-atom`
PR: [#36](https://github.com/cleanheart/mx-nexus-atom/pull/36) — OPEN / DRAFT / UNMERGED
Frozen review HEAD: `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`
Prior audited HEAD: `f36cade8e078010df7430e39f9adb374a6dc00f0`
PR base SHA: `0f8480e309cf039101b019483f678a9455980a23`
Review-package branch: `review/m2-m5-package-20261212` (documentation only; based on frozen HEAD)

## Freeze and scope

The review candidate is the exact immutable source revision `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`. No source, test, workflow, Main, Contract or Production path on the candidate branch was changed during package preparation. This package is written on a separate documentation-only branch based on the frozen SHA. No merge, rebase, force-push, release or deployment was performed.

PR #36's description identifies base branch `mission/atom-v0-7-core-001` at `0f8480e309cf039101b019483f678a9455980a23`. GitHub compare confirms 39 commits ahead from that base to the frozen HEAD. A separate compare confirms exactly five commits ahead from the prior audited HEAD `f36cade8e078010df7430e39f9adb374a6dc00f0` to the frozen HEAD. The compare endpoint exposed the count and changed-file summary but not all five individual commit objects. Do not invent the two intermediate SHAs not returned by that endpoint. Use the [exact five-commit compare view](https://github.com/cleanheart/mx-nexus-atom/compare/f36cade8e078010df7430e39f9adb374a6dc00f0...34a1c82804b51f501aa38c30cb566a2f52a2fd5d) for the authoritative list.

Known commits in that five-commit range:
- `11381b82d7ece89eb0bcd0633cd39620c7b1abb7` — bind semantic/provenance identity digests.
- `3a8d1d483549c1ad1a1cb2fb3c5949fe09767035` — add forged-identity/recomputed-chain tests.
- `34a1c82804b51f501aa38c30cb566a2f52a2fd5d` — execute reviewer adversarial suite in CI.
- Two intermediate commit SHAs were not surfaced by the available commit-list endpoint; see compare link. This is a package metadata limitation, not a claim that only three commits exist.

## Review materials

1. **Full PR base-to-head unified diff:** [M2-M5-BASE-TO-HEAD.diff](./M2-M5-BASE-TO-HEAD.diff), 297,784 characters, retrieved from PR #36's diff endpoint.
2. **Five-commit range since prior audit:** [GitHub compare](https://github.com/cleanheart/mx-nexus-atom/compare/f36cade8e078010df7430e39f9adb374a6dc00f0...34a1c82804b51f501aa38c30cb566a2f52a2fd5d).
3. **M5 implementation:** [`mx/semantic_identity_v08.py` at frozen SHA](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/mx/semantic_identity_v08.py), especially `_verify_identity_binding` (lines 255–320), `compile_source_v08` (393–436), and `verify_provenance_chain_v08` (456 onward).
4. **M5 new adversarial tests:** [`tests/test_m5_identity_digest_binding.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/tests/test_m5_identity_digest_binding.py).
5. **M2 minimizer implementation:** [`mx/v08_property_campaign.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/mx/v08_property_campaign.py), especially failure signature, construct identity, and `minimize_counterexample` (lines 100, 420–455, 516 onward).
6. **M2/M5 adversarial regression:** [`tests/test_m2_m5_corrective_adversarial.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/tests/test_m2_m5_corrective_adversarial.py).
7. **Existing provenance tests:** [`tests/test_provenance_chain_v08.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/tests/test_provenance_chain_v08.py).
8. **Semantic identity tests:** [`tests/test_semantic_identity_v08.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/tests/test_semantic_identity_v08.py).
9. **Reviewer adversarial suite:** [`test_adversarial_review.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/evidence/test_adversarial_review.py).
10. **Compiler/provenance source:** [`mx/semantic_core_v06.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/mx/semantic_core_v06.py) and [`mx/graph_hardening_v08.py`](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/mx/graph_hardening_v08.py).

## Specification material and specification gap

The repository paths checked did not reveal a separately named, normative standalone “ATOM Language Specification v0.8” or “Provenance Specification v0.8” document. Reviewers must not assume those documents exist. Available controlling material:
- [README.md at frozen SHA](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/README.md): executable language subset, v0.8 entry point, property campaign, CI, scope and limitations.
- [V0.8 preparation roadmap](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/docs/roadmap/atom-self-hosting-v0.8-preparation.md): semantic identity, provenance status and explicitly outstanding complete Source Span → MXBC chain.
- [Frozen MXBC v2 contract](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/docs/architecture/mxbc-v2-binary-contract-v1.0.md): normative binary wire format; blob SHA remains `c01268d49cda864254cd70cc012f9d88e3df7fac`.
- [M5 source module](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/mx/semantic_identity_v08.py): canonical serialization, digest domains, verifier and documented security boundary.
- [M2 source module](https://github.com/cleanheart/mx-nexus-atom/blob/34a1c82804b51f501aa38c30cb566a2f52a2fd5d/mx/v08_property_campaign.py): minimizer contract and construct identity.

**Specification deliverable gap:** no dedicated, versioned standalone language/provenance normative spec was found at the candidate paths. Each reviewer must distinguish requirements stated in code/tests/README/roadmap from normative contract. This gap itself requires review comment and owner disposition; do not silently elevate implementation comments into an approved specification.

## CI evidence on exact candidate

Both runs are tied to exact PR head `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`:
- Push run #636, ID `48857994552`, job `150241267880` — SUCCESS: [Actions](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48857994552).
- Pull-request run #637, ID `48858008182`, job `150241241762` — SUCCESS; PR event metadata recorded actual `pull_request_head_sha` = `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`; synthetic merge SHA `0519b623950394e50ef28313d17d6a5798dc7542` is not the candidate SHA: [Actions](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48858008182).

Job steps include full suite 836 tests, M2 focused 52, M5 provenance 26, M5 identity binding 5, reviewer adversarial suite 26, combined M2/M5 41, and compatibility/contract suites. All listed test steps and job completed successfully. Focused counts overlap the full suite and are not additive. The PR event's synthetic merge SHA must not be substituted for the frozen branch HEAD.

## Prior independent audit and reproduction inputs

The prior audit report reviewed `f36cade8e078010df7430e39f9adb374a6dc00f0`, not this new candidate:
- [PR-36 M2/M5 adversarial results](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/PR-36-M2-M5-ADVERSARIAL-RESULTS.md).
- [M5 identity-digest gap reproduction](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro_m5_identity_gap.py).
- [M2 same-delta/different-opcode reproduction](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro34_m2_same_delta_opcode.py).
- [M5 cross-source substitution reproduction](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro34_m5_cross_source.py).
- [Historical compiler provenance guard wiring reproduction](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro35_guard_not_wired.py).
- [Historical graph malformed-input reproduction](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro35_graph.py).

Those scripts are historical evidence. They must be rerun at `34a1c82804b51f501aa38c30cb566a2f52a2fd5d` before treating a historical defect as still present or resolved.

## Known limitations / review questions

- SHA-256 is content-integrity/internal-consistency evidence only; it is not trusted authorship or authenticity. No external trusted build anchor/signature is claimed.
- The v0.8 provenance gate is post-emission defense-in-depth; rejection does not mean the backend never emitted bytes.
- README/roadmap state that the full Source Span → AST → Semantic Entity → Typed IR → CFG → MXBC adversarial chain remains incomplete/planned for the broader language subset.
- `validate_instruction_provenance` is defined in `mx/graph_hardening_v08.py` and imported/tested in `tests/test_semantic_identity_v08.py`; a static search at the frozen SHA found no call site in `mx/semantic_identity_v08.py` or `mx/semantic_core_v06.py`. However `compile_source_v08` calls `verify_provenance_chain_v08`, and the v0.6 backend builds/rechecks instruction source maps. Reviewer C must determine whether the standalone helper is intentionally supplemental or whether a required compiler guard remains unwired. Do not treat the historical #35 repro as conclusive for current HEAD without replay.
- M2 construct-identity correctness and semantic preservation must be independently reviewed beyond test count.
- No four independent reviewer reports have been received as of package creation. See identity/SHA matrix and raw status records.

## Freeze rule

Do not modify any source, test, workflow or report on the frozen candidate during review. If a finding is accepted, create a new repair branch from this SHA only after the review collection phase; preserve this SHA and all raw reports.