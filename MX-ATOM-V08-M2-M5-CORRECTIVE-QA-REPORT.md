# MX-ATOM V0.8 — M2/M5 Corrective QA Report

**Mission:** M2+M5 corrective engineering and independent re-validation  
**Repository:** `cleanheart/mx-nexus-atom` (private)  
**Report date:** 2026-12-11 (Asia/Dhaka)  
**Implementation branch:** `mission/m2-m5-corrective-20261211`  
**Base commit:** `0f8480e309cf039101b019483f678a9455980a23`  
**Implementation commit:** `744a201d5cb45f5a9827bd88c5a705d9e1d97e74`  
**Remote push / corrective PR:** **BLOCKED** — available GitHub token returns HTTP 403 `Write access to repository not granted` for `git push` (verified with `--dry-run` and a real push). No remote branch or PR was created.

## বাংলা সারসংক্ষেপ

- **ভার্ডিক্ট: BLOCKED।** স্থানীয় কোড ও টেস্ট PASS, তবে নতুন SHA-তে Actions evidence ও corrective PR যাচাই করা যায়নি।
- **কারণ:** GitHub token `cleanheart` হিসেবে পরিচিত, তবে `git push` (যেমন `--dry-run`) HTTP 403 `Write access to repository not granted` ফেরায়। ফলে কোনো remote branch, corrective PR বা নতুন Actions run তৈরি হয়নি।
- **কমিট:** কোড/টেস্ট/ওয়ার্কফ্লো `744a201d5cb45f5a9827bd88c5a705d9e1d97e74`; ডকুমেন্ট/ফাইনাল রিপোর্ট branch HEAD (base `0f8480e309cf039101b019483f678a9455980a23`).
- **লোকাল ফল:** M2 25/25, M5 26/26, adversarial 16/16, V0.1+bytecode 14/14, frozen MXBC v2 4/4, full suite 806/806; reviewer suite 26/26।
- **নিরাপত্তা:** `main`, Production (একটি ref নেই) এবং frozen MXBC v2 contract অপরিবর্তিত; PR #34/#35 ইতিহাস হিসেবে merged; merge/revert/release/deploy/force-push/branch deletion করা হয়নি।
- **অবশ্য একবার:** write-capable GitHub token (Contents: write) বা SSH key দিতে হবে; তারপর branch push, draft corrective PR, Actions run, রিপোর্ট হালনাগাদ এবং Project Owner-এর অনুমতি। merge-এ আগে owner অনুমতি অপরিহার্য।

## Independent QA verdict

**BLOCKED** — implementation is locally green, but the mission-required new-SHA Actions evidence and a corrective PR are not verified. This is not a PASS.

- Local implementation/tests: **PASS** (M2 25/25, M5 26/26, adversarial 16/16, V0.1+bytecode 14/14, frozen MXBC v2 4/4, full suite 806/806).
- Reviewer adversarial suite: **26/26 OK**.
- Remote push/PR/CI on `744a201`: **NOT VERIFIED / BLOCKED** by 403 write access.
- Merge/release/deploy: **not performed**; Project Owner approval required before any merge.

## 1. Live state and protected refs

| Ref / item | Exact SHA / state | Note |
|---|---|---|
| `main` | `7f2d7894e438123684e755031c279aa95191b69a` | unchanged |
| `mission/atom-v0-7-core-001` | `0f8480e309cf039101b019483f678a9455980a23` | PR #34 merge commit; corrective base |
| `mission/atom-v0-8-prep-001` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | prior M2/M5 repair tip |
| `mission/m2-m5-repair-20261211` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | stale repair branch, same tip |
| `repair/m2-m5-v08-20261211` | `474b7d76e0931b1b4e492548a403b48b341c4c4b` | older stale branch, behind prep |
| `mission/atom-v0-8-semantic-hardening-001` | `d0e46a08354f6dd34253dcd169de7fa5182ef117` | PR #35 head |
| PR #34 | merged, merge commit `0f8480e309cf039101b019483f678a9455980a23`, `2026-12-11T08:29:43Z`, by `cleanheart` | historical merged fact; not reopened/modified |
| PR #35 | merged, merge commit `adfd12c0fc1ffa693622b7dd8344c94adfef2785`, `2026-12-10T14:31:06Z`, by `cleanheart` | historical merged fact |
| Frozen MXBC v2 contract | `c01268d49cda864254cd70cc012f9d88e3df7fac` | unchanged on `main` and audited refs |
| Production branch/tag | no `production` branch/tag; repository has zero tags | no production ref changed |

`main`, `mission/atom-v0-7-core-001`, `mission/atom-v0-8-prep-001`, `mission/m2-m5-repair-20261211`, `repair/m2-m5-v08-20261211` and the frozen contract were not modified. The corrective commit is local-only; no remote ref was created.

## 2. Before/after SHA and test counts

| Item | Before (base `0f8480e3`) | After (local commit `744a201`) |
|---|---|---|
| Full suite | `Ran 767 tests`, OK | `Ran 806 tests`, OK |
| M2 focused | 4/4 | 25/25 |
| M5 focused | 12/12 | 26/26 |
| M2/M5 adversarial C1/C2/C3 | not present | 16/16 |
| V0.1 compatibility + bytecode | 14/14 | 14/14 |
| Frozen MXBC v2 contract | 4/4 | 4/4 |
| Reviewer adversarial suite | n/a | 26/26 OK |

The focused counts overlap with the full suite and are not summed. The full-suite 806 is the authoritative total. The 40-second M2 focused run and 2-second M5 focused run are local timings, not CI timings.

## 3. M2 correctness repair — defects and fixes

Files: `mx/v08_property_campaign.py`, `tests/test_semantic_identity_v08.py`, `tests/test_m2_m5_corrective_adversarial.py`.

1. **Independent expected oracle.** The candidate's supplied `expected` is never trusted. `minimize_counterexample` computes expected with the independent oracle and compares it with the candidate; a forged/wrong expected is rejected. Tests: `test_minimizer_recomputes_expected_and_rejects_wrong_expected`, C1 forged candidate expected.
2. **Original signature recomputed from original expected/actual.** The original evidence's signature is recomputed from its own expected/actual and the construct identity; a caller-supplied forged signature cannot satisfy the reducer. Test: `test_minimizer_rejects_forged_signature`; reviewer `test_03_AC_forged_original_signature_rejected`.
3. **Construct/defect identity beyond integer delta.** The minimizer uses the ADD opcode/construct descriptor from the compiled IR, not only the integer delta. A same-delta SUB/no-ADD candidate is rejected with `different_construct_identity`. Tests: `test_minimizer_rejects_same_delta_different_opcode`, reviewer `test_04` and post-fix `test_06` (global +1 defect still rejects SUB).
4. **Minimized candidate retains the original failing ADD construct.** The minimized source must contain the ADD construct and the construct identity must be `ADD`; a no-ADD candidate cannot stand in. Tests: `test_minimizer_accepts_add_retaining_minimization_and_rejects_no_add`, reviewer `test_05_minimized_add_construct_retention`, C2 `41+7` test.
5. **Final replay uses the independent expected.** The final replay checks the freshly computed oracle expected and the freshly executed actual, plus the signature/construct identity; it no longer accepts a candidate merely because its supplied expected equals the original. Tests: minimized source/expected/actual assertions and reviewer `test_08_minimized_source_expected_actual_consistency`.
6. **Real `41+(7)` ADD-specific regression.** A real compiler/VM artifact is compiled and a test-only ADD-right defect is injected after compilation; `41+(7)` returns 49 instead of 48. The minimized candidate is ADD-retaining and its source/expected/actual are asserted. Test: `test_property_campaign_is_reproducible_and_can_minimize_a_failure`, `test_real_campaign_failure_branch_reduces_add_construct`, reviewer `test_07_real_add_specific_41_plus_7_regression`, C2 `41+7` test.
7. **Minimized source, expected and actual all asserted.** The minimized record is asserted for `input_program`, `expected_result`, `actual_result`, `failure_signature` and `construct_identity`; the final replay re-executes it. Tests: C2 `41+7` and `test_c2_real_campaign_failure_branch_reduces_every_failing_case`.
8. **Forged/wrong expected, forged signature, same-delta different defect and no-failure candidates rejected.** C1 tests cover forged original signature, forged candidate expected, same-delta SUB, and no-failure candidates. The forged-original case returns `NO_REDUCTION` with a `forged_signature` rejection; the no-failure candidates return `NO_REDUCTION`.
9. **Real campaign failure branch.** `run_campaign` is exercised with an ADD-specific defect; failing records have `FAIL` status, actual = expected + 1, and minimized counterexamples are ADD-retaining. The clean campaign has zero failures. Tests: `test_real_campaign_failure_branch_reduces_add_construct`, reviewer `test_09_real_campaign_failure_branch_with_add_defect`, C2 every-failing-case test.
10. **Controlled runtime/parse/semantic errors are handled; unexpected exceptions are not swallowed.** Candidates with controlled parse/runtime/semantic errors are skipped with a rejection reason; unexpected exceptions propagate. Tests: `test_minimizer_handles_controlled_runtime_and_parse_errors`, `test_minimizer_does_not_swallow_unexpected_exceptions`, reviewer `test_11`–`test_13`.

The implementation uses the real `compile_source_v08` and `run_mxbc_v2` execution loop; the defect is a test-only injected mutation of the decoded CONST_INT operand after compilation. It is not a claim that production ATOM has this defect.

## 4. M5 provenance/identity repair — defects and fixes

Files: `mx/semantic_identity_v08.py`, `tools/atomc_v08.py`, `tests/test_provenance_chain_v08.py`, `tests/test_m2_m5_corrective_adversarial.py`.

1. **Fully consistent alternate MXBC with stale `artifact_digest`.** An alternate build whose MXBC, CFG, source map, typed IR and semantic digests are all internally consistent but whose `artifact_digest` is stale is rejected before downstream acceptance. Tests: `test_rejects_valid_alternate_build_with_stale_artifact_digest`, reviewer `test_14_fully_consistent_alternate_mxbc_with_stale_digest_rejected`, C3 stale-digest test.
2. **`build.identity` provenance chain preserved and verified.** `build.identity` carries the emitted artifact/source-map digests and the verifier binds identity, semantic model, typed IR, provenance, source map, MXBC bytes and the chain record. Tests: `test_build_identity_binds_semantic_model_artifact_and_source_map`, `test_build_identity_preserved_and_bound_to_core_independently`, reviewer `test_17_AC_build_identity_swap_rejected`, `test_19_build_identity_preserved_and_bound_to_core_independently`.
3. **CFG/source-map reconstruction or equivalent binding verification.** The verifier reconstructs the expected instruction/function/block mapping from the decoded MXBC and the semantic model and checks opcode/terminator/span/AST-node provenance; source-map node/span/opcode tampering is rejected. Tests: `test_rejects_source_map_node_not_in_ast`, `test_rejects_source_span_tampering`, reviewer `test_20_source_map_opcode_and_binding_tampering_rejected`.
4. **Forged but internally self-consistent core.** A core whose semantic model/entity records/digests are mutually consistent but not tied to the build identity/source or whose MXBC is rebound is rejected; the test forges the model and digests while keeping the artifact computing the original value, and the verifier rejects it. Test: `test_rejects_forged_self_consistent_core_with_rebound_mxbc`, reviewer `test_16_AC_forged_self_consistent_core_model_tamper_rejected`.
5. **Error contract, docstring and CLI consistency.** `SemanticBackendError` subclasses both `SemanticIdentityError` and `SemanticCoreV06Error`; malformed inputs/missing digests raise the declared `SemanticIdentityError` family; CLI catches both and exits 1 without a traceback; the docstring documents the error contract and the post-emission gate order. Tests: `test_analyze_identity_wraps_backend_errors_in_declared_type`, `test_compile_source_wraps_backend_errors_in_declared_type`, `test_malformed_provenance_shapes_use_declared_error`, reviewer `test_21`–`test_24`.
6. **v0.6 emission/decoding before the digest gate is explicitly documented as post-emission defense-in-depth.** The module docstring and CLI docstring state that the v0.6 backend emits MXBC/CFG/source map before the v0.8 gate; the gate is post-emission, returns no build on rejection, and cannot prevent the v0.6 backend from having emitted bytes. Test: reviewer `test_23_AC_docstring_post_emission_defense_in_depth_documented`, `test_25_post_emission_gate_order_and_tampered_emission_rejected`.

## 5. Adversarial evidence and C1/C2/C3

- The repo adversarial file `tests/test_m2_m5_corrective_adversarial.py` contains 16 tests covering C1 forged signature/expected, same-delta different opcode, no-failure candidates, the real `41+(7)` ADD-specific minimization, the real campaign failure branch, the fully consistent stale-digest alternate MXBC, stale build-identity/core pair, forged self-consistent core, error/CLI contracts. **16/16 OK**.
- The reviewer file `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/evidence/test_adversarial_review.py` contains 26 tests: 11 M2 independent-oracle/acceptance/rejection tests, 15 M5 provenance/identity/error/CLI tests, including the stale-digest and forged-core cases. **26/26 OK**.
- Reviewer `test_06` was originally a GAP test for the old global-defect behavior; after the opcode-only construct fix it was updated to the post-fix AC (SUB rejected under a global +1 defect). Reviewer `test_18` remains a GAP characterization that a legitimate build of a different source is accepted (no external anchor); this is expected and not a security failure.
- No standalone simulation is presented as real compiler/VM execution. The M2/C2 tests use the real compiler/VM with a documented test-only injected defect; the M5 tests use real `compile_source_v08`/verification builds. Local timings are not CI timings.

## 6. CI evidence and the push/PR blocker

- Old Actions runs #552–#557 at `93e924d`, `fc25c9db`, `0f8480e3` are the **pre-corrective baseline**. They are not evidence for `744a201`; no new run was created for the corrective commit.
- The corrective workflow was updated (`.github/workflows/atom-compiler-ci.yml`) to run the new M2 25-test module, the M2/M5 adversarial classes, the full M5 26-test module, and a dedicated M2/M5 adversarial job (16 tests). The workflow was committed locally but **not executed** because the branch could not be pushed.
- Push attempts returned `remote: Write access to repository not granted` / HTTP 403, including `git push --dry-run`. The available token authenticates as `cleanheart` and reports `push: true` in the repository API, but git ref updates are still denied; this is a credential/permission mismatch, not a test failure.
- No corrective PR exists. PR #34/#35 remain historical merged facts; neither was modified.
- The property-campaign artifact was not downloaded/re-hashed; only GitHub-reported digests from the old baseline were available. The corrective local run does not produce a downloadable artifact.

## 7. Documentation and status updates

- `reports/missions/MX-ATOM-V0.8-M2-M5-REPAIR-001/BLOCKERS.md`: updated to separate the local PASS from the PR/CI 403 blocker; records PR #34/#35 as merged historical facts and old CI as non-corrective baseline.
- `CHANGELOG.md`: adds the corrective entry with `744a201`, test counts, and the push/PR/CI blocker; retains the no-merge/no-release authorization statement.
- `reports/missions/MX-ATOM-V0.8-M2-M5-REPAIR-001/SHA-MANIFEST.txt`: records the corrective commit, modified/new file blobs, base SHA, frozen contract blob, and the absence of a corrective Actions run; old PR #34 `OPEN/UNMERGED` language is replaced with the merged historical fact.
- `docs/roadmap/atom-self-hosting-v0.8-preparation.md`: M2/M5 corrective status is noted; the self-hosted compiler, native String runtime, runtime recursion and graph-wide ATOM CFG verification remain not implemented; the campaign/provGuards are corrected but the campaign remains a bounded property test, not a formal proof.
- `docs/roadmap/atom-v0.8-cfg-block-validator-prep.md`: remains **PREPARED DESIGN; not yet an executable ATOM component**. Corrective work added CFG/source-map reconstruction and binding checks in Python, but no ATOM `validate_cfg_block` executable component and no CFG/MXBC format changes.
- Stale repair branch `repair/m2-m5-v08-20261211` (`474b7d76…`) remains behind `fc25c9db…`; it is not used and was not deleted (branch deletion is prohibited).
- PR #34 (`0f8480e3…`) and PR #35 (`adfd12c0…`) are recorded as merged historical facts; no reopen/rebase/modify.

## 8. Remaining limitations

- **No remote push, corrective PR, or new Actions run** because the available GitHub credential has 403 write access for git ref updates. The workflow and tests are committed locally at `744a201`; CI on that SHA is therefore not verified.
- Production reference does not exist (no branch/tag); no production change was made.
- The four subagents were same-model agents, not four independent human experts. Their role separation is procedural; the reviewer is an agentic review, not a human sign-off. The user's requirement for four genuinely independent human reviewers is not met by this setup.
- The reviewer's `test_18` GAP (legitimate different-source build accepted without an external anchor) remains a known limitation; the mission's forged-core/stale-digest ACs pass, but an external trust anchor is not implemented.
- Local full-suite/focused timings are local, not Actions timings.
- The property campaign is a bounded property/regressions suite, not a formal proof of the compiler.
- The 403 blocker is environmental/credential, not a code test failure; it must not be read as a correctness failure.

## 9. What would unblock the final verdict

1. Provide a write-capable GitHub credential (PAT with Contents: write, or an SSH key) or grant the existing token git write access for this repository.
2. Push `mission/m2-m5-corrective-20261211` at `744a201d5cb45f5a9827bd88c5a705d9e1d97e74` and create a **draft** corrective PR targeting `mission/atom-v0-7-core-001`.
3. Run the updated workflow on that SHA; collect run/job/step conclusions, exact SHA, and test counts (full suite 806, M2 25, M5 26, adversarial 16, V0.1+bytecode 14, MXBC v2 4).
4. Re-run the reviewer suite and, if required, an independent human regression review; update this report with the new run IDs/SHAs.
5. Obtain Project Owner approval before any merge. No merge/release/deploy has been performed.

## 10. Evidence files

Committed evidence:

- Implementation commit: `744a201d5cb45f5a9827bd88c5a705d9e1d97e74`
- Base: `0f8480e309cf039101b019483f678a9455980a23`
- Reviewer evidence: `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/REVIEW-EVIDENCE.md` and `evidence/test_adversarial_review.py`
- Repo adversarial evidence: `tests/test_m2_m5_corrective_adversarial.py`
- Phase 0 state map: `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/STATE-MAP.md`
- Corrective docs: `BLOCKERS.md`, `CHANGELOG.md`, `SHA-MANIFEST.txt`,
  `docs/roadmap/atom-self-hosting-v0.8-preparation.md`, and
  `docs/roadmap/atom-v0.8-cfg-block-validator-prep.md`

Local scratch logs (not committed; regenerable from the test commands):

- M2 focused: `.m2-focused-after-fix3.log` (25/25 OK)
- M5 focused: `.m5-focused-after-m5.log` (26/26 OK)
- Adversarial focused: `.adv-focused.log` (16/16 OK)
- V0.1+bytecode: `.v01-focused.log` (14/14 OK)
- MXBC v2: `.mxbc-focused.log` (4/4 OK)
- Full suite: `.full-after-forged-fix.log` (806/806 OK)
- Reviewer suite: `.review-final.log` (26/26 OK)
