# PR #36 — M2/M5 Adversarial Verification Results

- **Audit ID:** MX-ATOM-20261211-PR36-M2-M5-ADVERSARIAL
- **Repository:** `cleanheart/mx-nexus-atom`
- **PR #36 head:** `f36cade8e078010df7430e39f9adb374a6dc00f0`
- **Base:** `0f8480e309cf039101b019483f678a9455980a23`
- **State:** `open`/`draft`/unmerged; 34 commits/22 files/+4646/−156; `mergeable: clean`
- **Date:** 2026-12-11 (Bangladesh Standard Time)
- **Mode:** read-only; no PR merge/close, no branch alteration, no Main/Production/Contract write.

## 1. Current CI attribution

| Run | Event / PR | Head SHA | Job | Conclusion | Steps | Time |
|---|---|---|---|---|---|---|
| #618 / ID `48805008071` | push | `f36cade8...` | `150052870151` (`compiler`) | success | 16/16 success | 14:41:06–14:42:08Z |
| #619 / ID `48805021015` | pull_request / PR #36 | `f36cade8...` (`pull_request.head.sha`, `pull_request_head_sha`) | `150052914195` (`compiler`) | success | 16/16 success | 14:41:10–14:42:14Z |

Run #619 log metadata:

```text
commit=211e58733596298a0437f0431eb7adfad2c305ab
head_sha=f36cade8e078010df7430e39f9adb374a6dc00f0
pull_request_head_sha=f36cade8e078010df7430e39f9adb374a6dc00f0
event=pull_request
run_id=48805021015
run_number=619
```

`211e5873...` is the synthetic PR merge commit / `GITHUB_SHA`, not the branch head. The actual branch head is `f36cade8...`. Historical runs #610/#611 @ `18bb9602...`, #614/#615 @ `5a4753f...`, and #616 @ `5a4753f...` on the next-mission branch are **not** current HEAD evidence.

Check-runs/combined status API returns `403 Resource not accessible by personal access token []`; required checks/ruleset/branch protection/external deployment/production controls are **NOT VERIFIED**. `mergeable: clean` is not merge-readiness proof.

## 2. Local verification at exact HEAD `f36cade8...`

Commands run in a detached worktree at `f36cade8...`; all results below are from that exact SHA.

| Suite | Command / scope | Result |
|---|---|---|
| Full repository | `python -m unittest discover -s tests` | **831/831 OK** |
| M2 focused (workflow job command) | `tests.test_semantic_identity_v08`, `M2MinimizerRejectionTests`, `M2CampaignFailureBranchTests`, `IndependentOracleFunctionAndLoopTests` | **52/52 OK** |
| M5 provenance | `tests.test_provenance_chain_v08` | **26/26 OK** |
| Combined M2/M5 adversarial | `tests.test_m2_m5_corrective_adversarial` | **41/41 OK** |
| P0-010 counted For loop | `tests.test_p0_010_counted_for_loop` | **29/29 OK** |
| Language v0.2 | `tests.test_language_v2` | **17/17 OK** |
| Integrated compiler/runtime | integration command | **11/11 OK** |
| Compiler vertical slice | vertical-slice command | **13/13 OK** |
| CFG/IR | CFG/IR focused | **31/31 OK** |
| V0.1 compatibility + bytecode | V0.1/bytecode focused | **14/14 OK** |
| Frozen MXBC v2 | frozen MXBC focused | **4/4 OK** |
| Rest | other focused modules | **105/105 OK** |

The CI job/step conclusions are VERIFIED from GitHub metadata; the exact CI log tail line `Ran 831 tests...` was not directly readable, so the counts are **VERIFIED by local reproduction at the exact SHA**, not by reading the CI log tail.

## 3. M2 adversarial verification

### 3.1 Test inventory (current file, 41 tests)

- `M2MinimizerRejectionTests` — forged signature, forged expected result, no-failure input, same-delta SUB rejection, 41+7 regression/construct identity, deterministic reduction/replay, JSONL determinism.
- `M2CampaignFailureBranchTests` — original-failure preservation/replay, alternate failure signature, no-reduction/rejection paths.
- `IndependentOracleFunctionAndLoopTests` — 15 direct independent Oracle function/loop tests.

### 3.2 Key verified behaviors

| Behavior | Test / evidence | Observed |
|---|---|---|
| M2 original failure preservation | `M2CampaignFailureBranchTests`; commit `11712c1` fixes replay-based oracle | **PASS**; focused 52/52 |
| Deterministic reduction | `M2MinimizerRejectionTests`; commits `f9232c5`/`dfe3dff6`/`b3823b5` | **PASS**; `NO_REDUCTION != REDUCED` historical bug fixed; current head passes |
| Forged signature rejection | `M2MinimizerRejectionTests` | **PASS** |
| Forged expected result rejection | `M2MinimizerRejectionTests` | **PASS** |
| No-failure / no-reduction rejection | `M2MinimizerRejectionTests`, `M2CampaignFailureBranchTests` | **PASS** |
| Same-delta SUB / construct identity | `M2MinimizerRejectionTests`; commit `d8f3942` | **PASS** |
| 41+7 regression / real defect | `M2MinimizerRejectionTests`; commit `482ca34` | **PASS** |
| Direct independent Oracle function/loop | `IndependentOracleFunctionAndLoopTests` (15) | **PASS**; 15/15 within 52/52 |
| JSONL determinism | M2 campaign tests | **PASS** |

The suite uses a **documented test-only decoded-program mutation** to construct adversarial CFG/MXBC/construct fixtures; it is not a mocked production path. The reviewer suite (`reports/missions/.../evidence/test_adversarial_review.py`, 902 lines) also includes `test_16_AC_forged_self_consistent_core_model_tamper_rejected` and `test_17_AC_build_identity_swap_rejected`.

**M2 status:** strong; **VERIFIED** for the tested adversarial behaviors and deterministic reduction.

### 3.3 Historical predecessor gaps (#34, merged `fc25c9db`)

- **M2 cause-blind minimization:** `#34`'s `_failure_signature` is only `(type, numeric delta)`. Under a uniform off-by-one evaluator, original `41+(7)` (expected 48, actual 47) and candidate `41-7` (expected 34, actual 33) both have `["INT_RESULT_MISMATCH", -1]`; `#34` returns `REDUCED` and picks the SUB expression. Reproduction: `reports/audits/repro34_m2_same_delta_opcode.py` → `STATUS: REDUCED`, minimized `fn main() -> Int { return 41-7 }`, actual 33. `#36` rejects with `different_construct_identity`.
- **M5 cross-source constant swap:** `#34`'s `verify_provenance_chain_v08` accepts an honest `42+(7)` build swapped with a `41+(7)` MXBC/verified_cfg when artifact/source-map digests are recomputed: `FORGED_ACCEPT ...32af12ef5ff1ab05883d3aea2d2a82901ef210d3dde5a5334d990d872280320d` (original `...34ff9a38...`). Reproduction: `reports/audits/repro34_m5_cross_source.py`. `#36` rejects with `MXBC constant does not match AST literal value`.
- **#34 call/loop defects:** `fc25c9db`'s `mx/v08_property_campaign.py` lacked AST `Call` import and `nonlocal loops`; `#36` commit `469ca35` fixed them. These are historical, not current HEAD defects.

**Historical status:** FAILED as closure for the minimizer/verifier; `#36` repairs are VERIFIED.

## 4. M5 adversarial verification

### 4.1 Test inventory / current cases

- Alternate MXBC with stale `artifact_digest` rejected.
- Empty/malformed identity digests rejected.
- Changed source map with recomputed digest rejected.
- Structurally valid forged CFG targets rejected.
- Identity digest tampering cases.
- Stale provenance chain rejected.
- CLI malformed input produces stable error type.
- Reviewer suite includes forged self-consistent core model tamper and build identity swap rejection.

### 4.2 Critical gap: M5 identity-digest fields are not compared

**File:** `mx/semantic_identity_v08.py`, function `_verify_identity_binding` (around lines 270–300 at `f36cade8...`).

The function computes:

```python
expected_semantic_digest = "ATOM.SEMANTIC.V1:" + hashlib.sha256(
    canonical_serialize(semantic_record, domain="Program")).hexdigest()
expected_provenance_digest = "ATOM.PROVENANCE.V1:" + hashlib.sha256(
    canonical_serialize(provenance_record, domain="Program")).hexdigest()
```

but never compares them to `identity.semantic_digest` / `identity.provenance_digest`. It checks the canonical model, entity list, call edges, `artifact_digest`, and `source_map_digest`; the provenance chain later includes the identity digest fields, but an attacker can update those fields and recompute the stored chain consistently.

**Reproduction script:** `reports/audits/repro_m5_identity_gap.py` (committed in this audit branch; scratch copy at `C:/Users/Heart/AppData/Local/hermes/cache/scratch/pr36-audit/repro_m5_identity_gap.py`).

Run from the repo root:

```text
PYTHONPATH=. python reports/audits/repro_m5_identity_gap.py
```

Exact observed output at `f36cade8...`:

```text
ORIGINAL_ACCEPT: ATOM.PROVENANCE.CHAIN.V08:ee70ff9b9342df477c95ce0d106b53430c06da514259e61f72577921106989f0
FORGED_CHAIN: ATOM.PROVENANCE.CHAIN.V08:fc1fcec1ec7ff24eee010b0bc54bb87915138c4bae55f1e658c7d513bb4c476b
FORGED_ACCEPT: ATOM.PROVENANCE.CHAIN.V08:fc1fcec1ec7ff24eee010b0bc54bb87915138c4bae55f1e658c7d513bb4c476b
```

The script replaces the identity digests with `ATOM.SEMANTIC.V1:` + 64 zeros and `ATOM.PROVENANCE.V1:` + 64 ones, keeps the canonical core/model/entities/artifact/source map, and recomputes `provenance_chain_digest`. The verifier accepts the forged build. The original build also accepts with its original chain.

**Why the 41/41 adversarial suite still passes:** the existing tests swap the whole build identity or change the model/entities; they do not preserve canonical model/entities and swap only the `semantic_digest`/`provenance_digest` fields while recomputing the chain. A new regression test is required.

**Severity:** Medium. The actual MXBC/CFG/source map/artifact are still bound; this is a metadata/consistency gap, not a direct bytecode forgery. But the verifier’s stated “identity digest binding” is incomplete and a self-consistent metadata-only forgery is accepted. It also weakens audit-trail integrity.

**Status:** **FAILED** for the specific claim “M5 fail-closed against forged/tampered identity digests”; **PARTIALLY VERIFIED** for the overall M5 gate (other bindings/rejections work).

**Recommended fix:** in `_verify_identity_binding`, compare:

```python
if identity.semantic_digest != expected_semantic_digest:
    raise SemanticIdentityError("build identity semantic digest does not match core")
if identity.provenance_digest != expected_provenance_digest:
    raise SemanticIdentityError("build identity provenance digest does not match core")
```

and add an adversarial test: “forged identity digests with recomputed chain rejected.” This is a small, focused corrective commit; it does not require changing the frozen MXBC v2 contract.

### 4.3 Other M5 limitations (documented)

- Post-emission gate: defense-in-depth; no trusted external anchor/signature; SHA-256 is integrity only, not authenticity.
- `merge_group` event not covered; PR/push only.
- Property campaign bounded/generated; not exhaustive.
- CFG reconstruction single-block/generated; no graph-wide/join-heavy native ATOM CFG validator; #35 gaps remain.
- Native String/ABI/self-hosting/runtime recursion incomplete; Python bootstrap authoritative.
- Test-only decoded-program mutation is fixture construction, not production mocking; still requires human fixture review.

### 4.4 Historical predecessor gaps (#35, merged `d0e46a08`)

- **Guard not wired:** `validate_instruction_provenance` is not called by `compile_source_v08`; patching it to raise still yields `MXBC_V2_VERIFIED` with 0 guard invocations. Reproduction: `reports/audits/repro35_guard_not_wired.py` → `BUILD_VERIFICATION: MXBC_V2_VERIFIED`, `GUARD_INVOCATIONS: 0`.
- **1000-case campaign is v0.6:** `tests/test_semantic_identity_v08.py:78-100` calls `compile_source_v06`, not `compile_source_v08`, and hardcodes `actual_compiler_result = "MXBC_V2_VERIFIED"`; it is not v0.8 evidence despite its name.
- **Graph hardening TypeError leaks:** `strongly_connected_components(3, None)/(3,5)` and `reject_recursive_graph(3, None)` raise built-in `TypeError`, contradicting the docstring “never raises a built-in TypeError.” Reproduction: `reports/audits/repro35_graph.py`.
- These are historical merged-#35 gaps, not current `#36` defects; they remain in #36’s dependency list for the next mission.

## 5. CI / test summary

| Claim | Evidence | Status |
|---|---|---|
| Current CI #618/#619 job/step success at `f36cade8...` | Actions run/job metadata; logs | VERIFIED |
| Full 831/831, M2 52/52, M5 26/26, adversarial 41/41 | Local exact-SHA runs | VERIFIED |
| CI log tail exact full-count line | Not directly readable | NOT VERIFIED from CI tail; local reproduction verified |
| M2 forged/no-failure/same-delta/construct rejection | 41-test suite + focused 52/52 | VERIFIED |
| M2 original failure preservation / deterministic reduction | `11712c1`, `f9232c5`, `dfe3dff6`, `b3823b5`, tests | VERIFIED |
| M5 stale artifact/CFG/source-map/chain rejection | 41-test suite + 26 provenance tests | VERIFIED for those cases |
| M5 identity-digest field binding | Reproduction script accepts forged digests | **FAILED** |
| “M5 source-bound implementation was not unnecessarily modified” | `semantic_identity_v08.py` +355/−22; commits 48aab7e/a3ca482/d102ed2 | PARTIALLY VERIFIED / imprecise |
| Required checks/ruleset/external controls | 403 / not available | BLOCKED / NOT VERIFIED |
| Included reviewer suite `test_adversarial_review.py` at `f36cade8` | 22/26: 3 errors + 1 failure; QA 26/26 historical 744a201 | FAILED |
| Historical #34 M2 same-delta/M5 cross-source gaps | #34 `fc25c9db` reproduction; #36 rejects | FAILED as closure; #36 repair VERIFIED |
| Historical #35 guard not wired / 1000-case v0.6 campaign / TypeError leaks | `d0e46a08` reproduction | FAILED for enforcement/campaign/docstring claims |

## 6. Conclusion

- M2 verification is strong: forged/no-failure/same-delta/construct rejection, original-failure preservation, deterministic reduction, and 15 direct Oracle tests pass at exact HEAD.
- M5 verification is strong except the identity-digest field gap: the verifier accepts a self-consistent forged build when only `identity.semantic_digest`/`provenance_digest` are replaced and the chain is recomputed. The specific “fail-closed against forged/tampered identity digests” claim is **FAILED**.
- Current CI #618/#619 is green at `f36cade8...` (16/16 steps each); check-runs/ruleset/external controls are NOT VERIFIED; #36 is not merge-ready.
- The included reviewer suite `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/evidence/test_adversarial_review.py` is **FAILED 22/26** at the tip (3 errors + 1 failure; stale fixtures/test_25 order); QA 26/26 is historical at `744a201`. The evidence bundle must be updated/labeled before Owner review.
- Historical predecessor gaps: #34 M2 cause-blind minimization/M5 cross-source forgery and #35 guard-not-wired/1000-case v0.6 campaign/TypeError leaks were reproduced and are superseded by #36’s source rebuild/construct identity/rejection fixes, but remain documented dependency risks.
- Required corrective action: add the two digest comparisons and a regression test, fix/label the reviewer suite, commit/push a new SHA, rerun Push/PR CI, update the PR body/QA evidence, then Owner review/merge decision.
