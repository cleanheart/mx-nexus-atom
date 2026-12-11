# Source-to-MXBC Provenance — Remaining Gaps and Next-Mission Readiness

- **Audit ID:** MX-ATOM-20261211-SOURCE-TO-MXBC-GAPS
- **Repository:** `cleanheart/mx-nexus-atom`
- **PR #36 current head:** `f36cade8e078010df7430e39f9adb374a6dc00f0`
- **PR #36 base:** `0f8480e309cf039101b019483f678a9455980a23`
- **Next-mission branch:** `mission/atom-v08-source-to-mxbc-provenance-20261212`
- **Next-mission branch head:** `b13b0bec224f7400009fdb116e5cb98194dcafec`
- **Next-mission branch base:** `5a4753f2e8309f6721f7c69f3cbd476d8ea747a5`
- **Spec file:** `reports/missions/MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001/MISSION-SPEC.md`
- **Spec blob:** `e521131f291cc284978f2a73c1b70df4aad8d474`
- **Date:** 2026-12-11 (Bangladesh Standard Time)
- **Mode:** read-only; no implementation, no PR merge/close, no Main/Production/Contract write.

## 1. Chain to audit

`Original UTF-8 Source → Source Span → AST Node → Semantic Entity/Binding → Typed IR Instruction → Verified CFG Block/Instruction → MXBC v2 Instruction/DEBUG Record`

The audit question is not whether the components exist, but whether each executable node/instruction is actually bound through every stage, and whether a self-consistent forgery that changes a later stage and recomputes dependent hashes is rejected.

## 2. Stage-by-stage status

| Stage | What exists | What is verified | Remaining gap | Evidence |
|---|---|---|---|---|
| Source → Source Span | v0.6/v0.8 parser/source-map facilities; original UTF-8 retained in `SemanticBuildV08`; provenance records | Source hash, provenance/span coverage for AST nodes in `verify_provenance_chain_v08`; constant AST literal values checked; exact UTF-8 source retained | Full Source Span→AST identity for every executable node/instruction is not proven; source transformations/half-open/Unicode column semantics are not a complete verified matrix; AST node substitution/cross-function cases are targeted, not exhaustive | `mx/source_map_v04.py`, `mx/semantic_core_v06.py`, `mx/semantic_identity_v08.py`, `tests/test_provenance_chain_v08.py` |
| Source Span → AST Node | AST v2 parser/nodes; semantic model nodes/bindings/scopes/types; provenance records | AST node IDs unique; every node has provenance; program node present; AST/provenance consistency checks | Each executable AST node is not deterministically bound to source span through every later stage; missing/duplicate/overlapping spans are not exhaustively tested; frontend transformation mapping is not a complete verified matrix | `mx/ast_v2.py`, `mx/parser_v2.py`, `mx/typecheck_v2.py`, `mx/semantic_identity_v08.py` |
| AST Node → Semantic Entity/Binding | Semantic model with functions/nodes/bindings/scopes/types; call edges; domain-separated entity identities | `_verify_identity_binding` compares canonical model, entity list, call edges, function count; call edges sorted; artifact/source-map digests checked | Semantic entity/binding replacement/cross-function substitution and call-edge forgery with recomputation are not all covered; the identity digest fields themselves are not compared (PR #36 gap D-01); no trusted external anchor | `mx/semantic_core_v06.py`, `mx/semantic_identity_v08.py`, `tests/test_semantic_identity_v08.py` |
| Semantic Entity/Binding → Typed IR Instruction | Typed IR v0.6; typed-IR digests; verifier checks schema/functions/types/semantic digest | Typed IR matches semantic model; typed-IR digest matches; semantic model digest matches | Each typed-IR instruction is not bound to one or more explicit originating AST node identities in the public verifier; missing/duplicate/omitted/reordered/rebound IR cases are targeted, not a complete coverage proof; IR reordering/duplication with recomputation is not exhaustively demonstrated | `mx/ir_v2.py`, `mx/semantic_identity_v08.py`, `tests/test_provenance_chain_v08.py` |
| Typed IR → CFG Block/Instruction | CFG v2 verifier; verified CFG; branch/jump/loop/call edges; source map | `verify_cfg`; decoded CFG equals `verified_cfg`; CFG/source-map/artifact digests; source map covers decoded instructions with function/block/instruction/terminator/opcode/AST/provenance | CFG bound to typed IR/source identities is not proven for every instruction; branch true/false swap, jump-target change, loop back-edge change, call-site swap with all dependent digests recomputed are not an exhaustive matrix; graph-wide/join-heavy CFG is not validated in ATOM; single-block/generated CFG only | `mx/control_flow_v2.py`, `mx/source_map_v04.py`, `mx/bytecode_v2.py`, `tests/test_control_flow_v2.py`, `tests/test_provenance_chain_v08.py` |
| CFG → MXBC Instruction/DEBUG Record | MXBC v2 bytes; artifact digest; decoded MXBC; DEBUG/source-map records; instruction indices | MXBC sha256 equals `artifact_digest`; decoded MXBC covers every instruction; source map coverage; constants checked; source/CFG/core rebuilt and compared | Each MXBC instruction/DEBUG record is not proven bound to the same source/AST/semantic/CFG identities; instruction substitution/reorder/omission/DEBUG remapping with artifact digest recomputed is not an exhaustive adversarial matrix; native backend/self-hosting not proven; no trusted external anchor | `mx/bytecode_v2.py`, `mx/semantic_identity_v08.py`, `mx/semantic_core_v06.py`, `tests/test_mxbc_v2_contract.py`, `tests/test_provenance_chain_v08.py` |

**Overall:** the verifier is a strong post-emission consistency gate for the tested cases, but it is not yet a complete, independently rebuilt Source→…→MXBC binding for every executable instruction. The roadmap and PR #35 body mark the full adversarial chain as outstanding.

## 3. PR #35 documented gaps (merged historical baseline)

PR #35 (`d0e46a08...`) body/roadmap explicitly leave open:

- Complete Source→Span→AST→Semantic Entity→Typed IR→CFG→MXBC adversarial identity chain: **Planned/outstanding**.
- Multi-block and join-heavy CFG: **outstanding**.
- Graph-wide CFG validation in ATOM: **outstanding**; Python-only graph-wide validation exists.
- Native String runtime/ABI: **outstanding**.
- Runtime recursion: **outstanding**.
- Full self-hosting: **outstanding**.
- `merge_group` CI event: **not covered** by the PR/push workflow.
- Native backend: not implemented; Python bootstrap authoritative.

These are documented limitations, not hidden defects. PR #35 full suite 740/740 passes for its tested components.

## 4. PR #36 additional gaps (current corrective PR)

- M5 identity-digest field gap: `_verify_identity_binding` computes expected semantic/provenance digests but does not compare them to `identity.semantic_digest`/`identity.provenance_digest`; a forged build with same canonical core/model/entities and recomputed chain is accepted. Severity Medium; specific claim FAILED.
- Included reviewer suite `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/evidence/test_adversarial_review.py` is **FAILED 22/26** at `f36cade8`: 3 errors (`test_11/12/13` stale original actual 49 vs real 48) + 1 failure (`test_25` expects `["emit","verify"]`, gets `["emit","verify","emit"]`). QA 26/26 is historical at `744a201`. The evidence bundle must be updated/labeled before Owner review.
- Historical #34 gaps: M2 minimizer is cause-blind (same type/delta only; accepts `41-7` for `41+(7)` under a uniform off-by-one evaluator); M5 accepts a cross-source constant swap with recomputed artifact/source-map digests (`...32af12ef...`). #36 repairs with construct identity/source rebuild/constant mismatch; #34 is historical, not current HEAD.
- Historical #35 gaps: `validate_instruction_provenance` is not wired into `compile_source_v08` (0 guard invocations); the 1000-case campaign calls `compile_source_v06` and hardcodes `"MXBC_V2_VERIFIED"`; graph hardening leaks built-in `TypeError` on malformed inputs despite the docstring. These are merged-baseline dependencies, not current #36 defects.
- Post-emission defense-in-depth only; no trusted external anchor/signature; SHA-256 integrity only.
- `merge_group` event not covered; PR/push only.
- Property campaign bounded/generated; not exhaustive.
- CFG reconstruction single-block/generated; no graph-wide/join-heavy native ATOM CFG validator; #35 gaps remain.
- Native String/ABI/self-hosting/runtime recursion incomplete; Python bootstrap authoritative.
- Test-only decoded-program mutation for adversarial CFG/MXBC fixtures; fixture review still required.
- Check-runs/ruleset/branch protection/external controls 403/NOT VERIFIED.

## 5. Next-mission spec contradictions and base mismatch

Prepared spec branch head `b13b0bec...`; `MISSION-SPEC.md` blob `e521131f...`; branch base `5a4753f...`.

Findings:

1. **Unauthorized authorization line:** the spec header says `Status: PREPARED — NOT AUTHORIZED FOR IMPLEMENTATION` and section 9 says “Do not start implementation ... until the Project Owner has approved and PR #36 has been merged.” The final line says `Implementation authorization: *** GRANTED`. This is a direct contradiction. The `GRANTED` line must be removed or replaced by an explicit, externally recorded Owner approval; it cannot be treated as authorization.
2. **Base mismatch:** the spec says “based on PR #36’s current head” and “based on PR #36’s current head to preserve the tested dependency,” but the branch head `b13b0bec` has parent `5a4753f...`, not `f36cade8...`. `f36cade8` is not an ancestor of `b13b0bec`; `git rev-list --count 5a4753f..f36cade8` is 1 (the report-correction commit `f36cade`). The next-mission preparation is one commit behind the current PR #36 head and does not include the final report-correction commit.
3. **PR #36 unmerged:** the spec correctly says PR #36 must receive Owner approval and be merged before rebase/integration; it is not.
4. **M5 gap/CI/controls:** the M5 identity-digest gap is unresolved; current CI #618/#619 is green, but check-runs/ruleset/branch protection/external controls are 403/NOT VERIFIED.
5. **No write capability:** the audit cannot push a corrected spec or implementation without a write-capable credential; no bypass attempted.

**Conclusion:** the next mission is **prepared but not authorized and not safe to start as prepared**. The `GRANTED` line is spurious; the branch base is one commit behind; PR #36 is unmerged; the M5 gap/controls remain. Preparation/baseline-map work can continue only as read-only/documentation, not implementation.

## 6. Safe sequence / dependencies

1. **M5 corrective commit + reviewer-suite repair:** compare `identity.semantic_digest`/`provenance_digest` to expected values; add regression test “forged identity digests with recomputed chain rejected”; fix/label `test_11/12/13` stale fixtures and `test_25` order expectation (or explicitly label them pre-fix); commit/push a new SHA; rerun Push/PR CI; record exact SHA/job/run. Do not merge without Owner approval.
2. **Owner review/merge decision:** review the corrective commit and the M5 gap; record explicit approval; only then consider PR #36 merge. No merge/auto-merge/merge-queue without Owner authorization.
3. **Rebase next-mission spec:** rebase `b13b0bec` onto `f36cade8` or the Owner-selected baseline; remove/replace `GRANTED`; correct “based on current head”; update spec blob/branch head; add a separate explicit authorization section signed by the Owner (not a code assertion).
4. **Baseline map/call-path:** inspect `mx/semantic_identity_v08.py`, `mx/semantic_core_v06.py`, `mx/ast_v2.py`, `mx/parser_v2.py`, `mx/typecheck_v2.py`, `mx/ir_v2.py`, `mx/control_flow_v2.py`, `mx/bytecode_v2.py`, `mx/source_map_v04.py`, `mx/diagnostics_v04.py`, and the tests; produce a stage-by-stage trace for one function call and one branch program, naming actual producer/consumer/retained representation/verifier at each edge; identify parallel/reconstructed/inferred/absent stages.
5. **Bounded implementation:** only the smallest supported vertical slice; no grammar/runtime/opcode/format changes; reject unmappable constructs from the claimed subset; never fabricate spans/nodes.
6. **Adversarial acceptance:** Unicode Bengali/Arabic combining marks, whitespace/comments/transforms, duplicate/overlap/out-of-range/negative/reversed/zero-width spans, AST substitution/collision/omission/cross-function, semantic binding/call-edge forgery, IR reorder/duplicate/omit/rebound, CFG branch/jump/loop/call substitution with recomputation, MXBC/DEBUG substitution/recompute, missing/malformed/stale/self-consistent forged records, source mutation/alternate source, deterministic rebuild across hash seeds, stable CLI errors, existing M2/M5/V0.1/frozen MXBC suites green.
7. **CI/external controls:** exact final HEAD Push and PR CI; `pull_request.head.sha` separate from synthetic merge SHA; required checks/ruleset/branch protection/production/external controls verified or explicitly recorded NOT VERIFIED; no release/deploy.
8. **Authorization gate:** explicit Project Owner approval of mission sequence/scope; no Main/Production/Contract changes; no PR #36 merge/auto-merge/merge-queue without approval; no implementation before steps 1–6.

## 7. Explicit exclusions

- No self-hosted compiler implementation.
- No native String runtime/ABI.
- No new opcodes, MXBC format change, or runtime recursion.
- No graph-wide CFG verifier written in ATOM.
- No cryptographic authenticity/trusted build provenance claim.
- No changes to Main, Production, or frozen Contract.
- No PR #36 merge/auto-merge/merge-queue without Owner authorization.
- No release/deployment.

## 8. Conclusion

- The current Source→…→MXBC chain is partially verified: the verifier enforces strong post-emission consistency for tested cases and rejects several self-consistent forgeries, but it does not yet prove complete source/AST/semantic/IR/CFG/MXBC binding for every executable instruction.
- PR #35 documents the main roadmap gaps; PR #36 adds the M5 identity-digest field gap and an included reviewer suite that is **FAILED 22/26** at the tip (QA 26/26 historical 744a201); #36 remains not merge-ready (check-runs/controls 403/NOT VERIFIED).
- Historical #34/#35 defects are documented: #34 cause-blind M2 minimization and cross-source M5 forgery, #35 guard-not-wired/1000-case v0.6 campaign/TypeError leaks. #36 repairs/supersedes the code-level gaps, but the evidence bundle still needs the reviewer-suite fix and an updated QA record.
- The next-mission spec is prepared but not authorized: it contains a spurious `GRANTED` line and is based on `5a4753f`, not current `f36cade8`.
- The next mission **cannot start implementation safely as prepared**. It can proceed to an evidence-backed baseline map/read-only preparation only after the M5 corrective fix, reviewer-suite repair, CI, Owner review/merge decision, rebase/removal of `GRANTED`, and explicit Owner approval. No implementation now.
