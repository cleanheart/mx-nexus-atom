# MX-ATOM — PR #33–#36 স্বাধীন ইতিহাস ও রেডিনেস অডিট

- **Audit ID:** MX-ATOM-20261211-PR33-36-INDEPENDENT-RETROSPECTIVE
- **Repository:** `cleanheart/mx-nexus-atom`
- **Reviewer:** This ChatGPT conversation (Engineering Coordinator). চারটি virtual agent (Agent A–D) প্রেরণ করা হয়েছিল এবং তাদের চূড়ান্ত সারসংক্ষেপ এই রিপোর্টে অন্তর্ভুক্ত করা হয়েছে। তারা একই model-এর procedural role-finding ছিল; মানুষ-independent বা independent-model reviewer নয়। গুরুত্বপূর্ণ দাবিগুলো coordinator-এর নিজের exact-SHA/CI/local test ও reproduction দিয়ে যাচাই করা হয়েছে; সাব-এজেন্ট ফলাফল corroboration হিসেবে।
- **Date:** 2026-12-11 (Bangladesh Standard Time)
- **Mode:** Read-only audit। কোনো PR merge/close, Main/Production/Contract পরিবর্তন, force-push/rebase, release/deploy, বা পুরনো branch-এর অপরিবর্তিত সংশোধন করা হয়নি।
- **Audit artifacts:** এই রিপোর্ট, JSON evidence matrix, PR #36 adversarial results, এবং Source-to-MXBC remaining gaps একটি isolated audit branch-এ push হবে; চূড়ান্ত branch head SHA ও CI run চূড়ান্ত উত্তরে রেকর্ড করা হবে।

## Status vocabulary

শুধু নিচের শব্দ ব্যবহার করা হয়েছে:

`VERIFIED`, `PARTIALLY VERIFIED`, `NOT VERIFIED`, `FAILED`, `BLOCKED`

প্রমাণ না থাকলে PASS/merge-ready/CI-success বলা হয়নি।

## Protected / baseline state

| Item | Value | Status |
|---|---|---|
| `main` | `7f2d7894e438123684e755031c279aa95191b69a` | VERIFIED (read-only; no write) |
| PR #36 base | `0f8480e309cf039101b019483f678a9455980a23` | VERIFIED |
| Frozen Contract blob | `c01268d49cda864254cd70cc012f9d88e3df7fac` | VERIFIED; base→HEAD diff empty |
| `production` branch/tag | `git ls-remote` থেকে পাওয়া যায়নি | NOT VERIFIED |
| Check-runs / combined status | GitHub MCP-এ `403 Resource not accessible by personal access token []` | BLOCKED / NOT VERIFIED |
| Ruleset / branch protection / required checks | endpoint 403; `mergeable: clean` থেকে অনুমান করা হয়নি | NOT VERIFIED |
| Write-capable credential | unavailable; push/merge/PR comment/release/deploy attempted নয় | BLOCKED |

## Executive summary

1. **PR #33** (`0f8480e...`) এখনো `open`/`draft`/unmerged। এর 41-file diff 41+ V0.8 files/reports includes; এটা pure V0.7 PR নয়, cumulative V0.7/V0.8 prep branch। Historical exact-head run #493 (f48bfebc) 719/719 VERIFIED, কিন্তু current head 0f8480e-এ local 767/767 এবং CI #557/#556 success; PR body-এ current-head CI/767 citation নেই। তাই body-এর “Final report Exact-Head CI Run #493” current PR head-এর evidence নয়; history/superseded।

2. **PR #34** (`fc25c9db...`) 2026-12-11T08:29:43Z-এ `cleanheart`-এ merge হয়েছে; merge commit `0f8480e...` (parents `1f8a7a7f...` + `fc25c9db...`) এবং PR #35 merge `adfd12c0...` full history-এ ancestor হিসেবে যাচাই হয়েছে। CI #552/#553 job-স্তরে success; local 767/767। কিন্তু `fc25c9db` অবস্থায় `mx/v08_property_campaign.py`-এ AST `Call` import ও `nonlocal loops` declaration ছিল না; #36-এর `469ca35` সেগুলো ঠিক করে। #34-এর “M2/M5 closure” historical baseline, final closure নয়; #36-এ M5-ও +355/−22 বাড়েনি বরং source-bound identity digest/CFG rebuild যোগ করে।

3. **PR #35** (`d0e46a08...`) 2026-12-10T14:31:06Z-এ merge হয়েছে; merge commit `adfd12c0...` (parents `91e85d0c...` + `d0e46a08...`) full history-এ `f36cade8`-এ ancestor; `d0e46a08` ও `03577720` PR #34 HEAD-এ ancestor। CI #519/#518 job success; local 740/740। PR body-এ গঠিত limitations (full Source→…→MXBC chain, single-block CFG, graph-wide CFG, native String/runtime recursion, self-hosting) স্পষ্টভাবে কাগজে লেখা আছে; এগুলো hidden gap নয়, তবে PR #36-এও তাদের অনেকটা বাকি।

4. **PR #36** (`f36cade8...`) `open`/`draft`/unmerged; base `0f8480e...`; 34 commits/22 files/+4646/−156। Current CI:
   - Push run #618/ID `48805008071`, job `150052870151`, success, 17 steps, head `f36cade8...`।
   - PR run #619/ID `48805021015`, job `150052914195`, success, 17 steps, head `f36cade8...`, synthetic merge `211e5873...` (GITHUB_SHA), `pull_request.head.sha`/`pull_request_head_sha` = `f36cade8...`।
   - Local: full 831/831; M2 focused 52/52; provenance 26/26; combined adversarial 41/41; প্রায় সব focused subsets pass।
   
   তবে **M5 identity-digest binding gap** রয়েছে: `mx/semantic_identity_v08.py`-এ `expected_semantic_digest`/এবং `expected_provenance_digest` compute হয়, কিন্তু `identity.semantic_digest`/`provenance_digest` কে compare হয় না। একটি forged build যেখানে canonical model/entities preserved এবং chain digest recomputed হলে verifier গ্রহণ করে; এটি PR body-এর “M5 fail-closed against forged/tampered identity digests” claim-এর বিপরীত। Severity Medium; M2 strong, M5 overall PARTIALLY VERIFIED, নির্দিষ্ট identity-digest binding claim FAILED।
   
   এছাড়া PR #36 body-এ “M5 source-bound implementation was not unnecessarily modified” wording imprecise: `semantic_identity_v08.py` PR #34→#36 diff-এ +355/−22; `48aab7e`, `a3ca482`, `d102ed2` commits আছে। “Implementation PASS” regression suite-এর জন্য সত্য, কিন্তু fail-closed identity-digest claim-এর জন্য overstated।

5. **Next Source-to-MXBC mission:** নিরাপদভাবে **start করা যাবে না**। Prepared spec branch-এর head `b13b0bec...` (`MISSION-SPEC.md` blob `e521131f...`) **PR #36-এর current head `f36cade8`-এ base নয়**; এর parent `5a4753f...` (report snapshot)। Spec-এ শেষে “Implementation authorization: *** GRANTED” লেখা আছে, কিন্তু শিরোনামে “PREPARED — NOT AUTHORIZED FOR IMPLEMENTATION” ও “Do not start implementation ... until Project Owner has approved and PR #36 has been merged”। এই contradiction থাকায় spec unauthorized/broken; “GRANTED” সরিয়ে ফেলে বা explicit Owner approval ও PR #36 merge-এর পর আবার rebase করতে হবে। PR #36-এর M5 gap, check-runs 403, external controls NOT VERIFIED—এগুলোও আগে সমাধান/নিশ্চিত করতে হবে।

**সারসংক্ষেপ:** #36-এর code/tests/current CI exact head-এ শক্ত, কিন্তু M5 identity-digest gap থাকায় “fail-closed” claim পূর্ণ নয়; required-check/ruleset/external controls 403/NOT VERIFIED। #36-কে Owner-এর review-এর জন্য technically প্রস্তুত হতে পারে, কিন্তু merge-ready নয়। Next mission implementation-এ যাবে না; প্রস্তুতি/বেসলাইন map আগে, তারপর explicit Owner approval এবং PR #36 merge।

## 0. Subagent corroboration / material corrections

চারটি subagent (Agent A–D) এর চূড়ান্ত সারসংক্ষেপ নিচে অন্তর্ভুক্ত করা হলো; তাদের মূল অনেক দাবি coordinator-এর reproduction/CLI দিয়ে যাচাই করা হয়েছে। এগুলো একই model-এর procedural role-finding, মানুষ-independent reviewer নয়।

| PR | Subagent-এর নতুন/গুরুত্বপূর্ণ finding | Coordinator-এর verification | সংশোধিত status/severity |
|---|---|---|---|
| #33 | 29/41 files V0.8/M2/M5; শুধু 9 V0.7-specific + 3 metadata; PR body শুধু V0.7 বলে। PR #33 base `493866f` PR #32-এর head; PR #32 open/draft/unmerged। | `git diff --name-only` 41 paths ভাগ করে 29/9/3 গুনে যাচাই; `git merge-base`/PR metadata-এ PR #32 unmerged দেখা যায়। | High scope misrepresentation; PR #33 “V0.7-only” claim **FAILED**; overall PARTIALLY VERIFIED, merge-ready নয়। |
| #33 | Body-এর “Final report Exact-Head CI Run #493/f48bfebc/719” historical; current head-এ #556 exact head 0f8480e, #557 PR event synthetic merge `0408f51fcf25063f211dd6a41ec2bc74d92fc3b3`; CHANGELOG #552 `93e924d...`-এ different branch। | Job log/#557/#556 metadata; local 767/767 at 0f8480e; #493 719/719 historical; #552 branch/SHA metadata। | High stale/misleading “Final” citation; historical #493 VERIFIED, current-head attribution **FAILED**। |
| #33 | V0.7 wrapper recursion reject, কিন্তু `mx/semantic_core_v06.compile_source_v06` recursion accept + emit; V0.7 recursive DFS 1500-function acyclic chain-এ unhandled `RecursionError`; 950 accepted, 1000 timeout। | `repro33_recursion.py`: v07 REJECTED, v06 ACCEPTED_RECURSION MXBC_V2_VERIFIED; `repro33_chain.py`: V07_1500_CHAIN RAISED RecursionError। | Medium: unqualified recursion claim **FAILED for V0.6**; V0.7 deep-chain robustness gap। |
| #34 | M2 minimizer cause-blind: `_failure_signature` only (type, delta); uniform off-by-one evaluator-এ original `41+(7)` 48→47 and candidate `41-7` 34→33 same −1; #34 returns REDUCED/SUB, #36 rejects `different_construct_identity`। | `repro34_m2c.py`: `STATUS: REDUCED`, minimized `fn main() -> Int { return 41-7 }`, actual 33, signature −1। | High historical: “M2 closure” **FAILED as closure**; #36 repair VERIFIED. |
| #34 | M5 cross-source constant swap: honest `42+(7)`, swap `41+(7)` MXBC/verified_cfg, recompute artifact/source-map digests; #34 accepts chain `32af12ef...`; #36 rejects `MXBC constant does not match AST literal value`। | `repro34_m5b.py`: ORIGINAL_ACCEPT `34ff9a38...`, FORGED_ACCEPT `32af12ef5ff1ab05883d3aea2d2a82901ef210d3dde5a5334d990d872280320d`; #36 behavior per subagent/code inspection। | High historical: “M5 closure” **FAILED as closure**; #36 repair VERIFIED. |
| #35 | `validate_instruction_provenance` `compile_source_v08`-এ call হয় না; patch করলেও build `MXBC_V2_VERIFIED` হয়, guard invocations 0। 1000-case test `compile_source_v06` ব্যবহার করে, `actual_compiler_result` hard-coded `"MXBC_V2_VERIFIED"`; `graph_hardening_v08` malformed input-এ TypeError leak (docstring “never raises TypeError” false)। | `repro35_guard_not_wired.py`: BUILD_VERIFICATION MXBC_V2_VERIFIED, GUARD_INVOCATIONS 0; `repro35_graph.py`: তিনটি TypeError। #519 log-এ `GITHUB_SHA=806fb164d120b0dc70ef49e06fe5c2c19a34f903` synthetic; #518 exact-head। | Medium: “guard” enforcement claim **FAILED**; Medium: 1000-case v0.8 claim **PARTIALLY VERIFIED/NAME MISLEADING**; Low/Medium: TypeError **FAILED** for docstring claim। |
| #36 | Included reviewer suite `test_adversarial_review.py` f36cade8-এ 22/26: 3 errors + 1 failure. test_11/12/13 stale fixtures (original actual 49, কিন্তু defect inject না; real evaluator 48 != 49); test_25 order expectation `["emit","verify"]` vs actual `["emit","verify","emit"]` (source rebuild extra emit); rejection behavior still passes. QA report 26/26 historical 744a201। | `python -m unittest discover ... test_adversarial_review.py -v` → `Ran 26 tests; FAILED (failures=1, errors=3)`; exact tracebacks দেখা গেছে। | Medium: evidence bundle/QA claim **FAILED**; implementation/adversarial suites 52/52, 26/26, 41/41 green। #36 technically Owner-reviewable with known gap, but evidence bundle must be updated/labeled; not merge-ready। |
| Next mission | Spec-only preparation branch exists; spec says “not authorized” but final “GRANTED”; branch base 5a4753f not f36cade8; PR #36 unmerged। | Branch b13b0bec parent 5a4753f; f36cade8 not ancestor; spec blob e521131f; GRANTED line চোখে পড়েছে। | Implementation **BLOCKED**; spec-only preparation/read-only baseline map possible, not implementation। |

**সংশোধিত সারসংক্ষেপ:** PR #33/#34/#35/#36 সবগুলোর overall **PARTIALLY VERIFIED**; #33/#34 historical closure claims **FAILED as closure**, #35 guard/campaign enforcement claim **FAILED**, #36 implementation green কিন্তু included reviewer suite/QA evidence red। কোনো PR merge-ready নয়; #36 Owner-review-এর জন্য technically প্রস্তুত, কিন্তু M5 identity gap + reviewer-suite red + 403/controls থাকায় evidence bundle পূর্ণ নয়। Audit mission-এর artifacts এই সংশোধনে আবার commit/push/CI হবে।

---

## 1. PR #33 — V0.7 Native Language Semantic Expansion

### 1.1 Metadata / current state

| Field | Value |
|---|---|
| State | `open`, `draft: true`, unmerged |
| Base | `mission/atom-v0-6-core-001` @ `493866f1b975e3cd7db5a6f2fba001e25aa48354` |
| Head | `mission/atom-v0-7-core-001` @ `0f8480e309cf039101b019483f678a9455980a23` |
| Size | 58 commits, 41 files, +3750/−2 |
| `mergeable` | `clean` (but `mergeable_state` not checked; 403 for checks/ruleset) |
| Updated | 2026-12-11T14:45:02Z (PR #36-এর সাথে সাধারণ timestamp; #33-এর নিজের updated_at নিয়ে এখানে scope-limited) |
| Merged? | No |

### 1.2 Full history / ancestry / current diff

- Local full history (after `git fetch --unshallow`):
  - `0f8480e...` is PR #34 merge commit; parents `1f8a7a7f...` (base branch current) and `fc25c9db...` (PR #34 head)।
  - `493866f...` is ancestor of `0f8480e...`; `fc25c9db...` is ancestor of `0f8480e...`; `d0e46a08...`/PR #35 are ancestors of `fc25c9db...`।
  - `git diff --stat 493866f...0f8480e...` = 41 files, +3750/−2; `git diff --name-only` includes:
    - `mx/semantic_identity_v08.py`, `mx/v08_property_campaign.py`, `tools/atomc_v08.py`
    - `tests/test_semantic_identity_v08.py`, `tests/test_provenance_chain_v08.py`, `tests/test_m2_m5_corrective_adversarial.py`
    - `docs/roadmap/atom-self-hosting-v0.8-preparation.md`, `docs/roadmap/atom-v0.8-cfg-block-validator-prep.md`
    - multiple V0.8 mission reports (`FINAL-VERDICT.md`, `STATE-MAP.md`, `M2/M5` reports, `SHA-MANIFEST.txt`)
  - **Scope finding:** PR #33 head is not a clean V0.7-only delta. Of 41 changed files, 29 are V0.8/M2/M5-specific (`mx/semantic_identity_v08.py`, `mx/graph_hardening_v08.py`, `mx/v08_property_campaign.py`, `tools/atomc_v08.py`, eight V0.8 test files, V0.8 examples, and V0.8/M2/M5 reports), 9 are V0.7-specific (`mx/semantic_core_v07.py`, `mx/string_model_v07.py`, two V0.7 test files, the V0.7 example, two V0.7 docs/reports), and 3 are metadata (`README.md`, `CHANGELOG.md`, `.github/workflows/atom-compiler-ci.yml`). The PR title/body’s “V0.7” scope is incomplete/misleading; the merge commit message itself acknowledges the V0.8/M2/M5 bundle. The 41-file/+3750 stat is technically true for the cumulative diff, but it is not a pure V0.7 change set.
  - **Base/stacking:** PR #33 base `493866f1...` is PR #32’s head; PR #32 is `open`/`draft`/unmerged. PR #33 is therefore stacked on an unmerged PR, not on main.
  - **#557 vs #556:** run #557 (PR event, job `149847424936`) records the synthetic PR merge commit `0408f51fcf25063f211dd6a41ec2bc74d92fc3b3`, not the head SHA; run #556 (push, job `149847412645`) records exact head `0f8480e...`. The body cites neither.

### 1.3 CI / test evidence

| Evidence | Exact SHA / run | Result | Status |
|---|---|---|---|
| PR body historical “Final report Exact-Head CI Run #493” | run `48485030123`, job `148941678251`, head `f48bfebcc295100fbfa635a8fcb00d5bd8e92220` | job success; local full suite at f48bfebc: **719/719 OK** (command: `python -m unittest discover -s tests`) | VERIFIED (historical snapshot) |
| Current PR #33 head CI — #556 push | run `48745327735`, job `149847412645`, head `0f8480e...` | job success, 17 steps; log records exact head `0f8480e...`; local 767/767 OK | VERIFIED (exact-head) |
| Current PR #33 head CI — #557 PR event | run `48745331094`, job `149847424936`, synthetic merge `0408f51fcf25063f211dd6a41ec2bc74d92fc3b3` | job success, 17 steps; log records synthetic PR merge commit, not head SHA | VERIFIED (PR-merge result, not head) |
| CHANGELOG “Run #552 passed: 767 full-suite tests” | run `48743702440`, job `149841969453`, SHA `93e924d851c1bffe9a402b602d61f4dfff8c87d4`, branch `mission/m2-m5-repair-20261211` | job success, 17 steps; 767 count; but #552 is an ancestor of the PR head, not the PR head branch | VERIFIED (historical/different branch), NOT current-head evidence |
| PR body citation #493 719/719 | `f48bfebc...`, run `48485030123`, job `148941678251` | job success; local 719/719 OK; historical snapshot before later commits | VERIFIED (historical); SUPERSEDED for current head |
| Current PR #33 head local suite | `0f8480e...` | **767/767 OK** (`python -m unittest discover -s tests`) | VERIFIED (local reproduction) |

**Key point:** PR #33 body says “Final report Exact-Head CI Run #493 ... tested SHA f48bfebc ... 719/719.” That is exact for the report snapshot, but **not** the current PR head `0f8480e...`. The current head has #556 (push, exact head `0f8480e...`) and #557 (PR event, synthetic merge `0408f51f...`) success, plus local 767/767. The CHANGELOG’s #552 is a different branch/commit (`93e924d...`, ancestor of the head). The body/CHANGELOG should cite #556/767 for the current head and explicitly label #493/#552 historical; as written they mislead an Owner into treating stale SHAs as current.

### 1.4 Claims / limitations / compatibility

- V0.7 semantic expansion tests: `tests/test_semantic_core_v07.py` (direct/indirect recursion rejection, `reject_recursive_graph`), `tests/test_semantic_identity_v08.py` (before artifact), `tests/test_v08_production_path_v08.py`; full 767 pass. Direct/indirect recursion rejection is VERIFIED for the V0.7 wrapper. **But** `mx/semantic_core_v06.compile_source_v06` accepts direct/indirect recursion and emits `MXBC_V2_VERIFIED`; rejection is a V0.7-wrapper property, not a V0.6/production-pipeline invariant. The V0.7 recursive DFS also raises unhandled `RecursionError` on a valid 1500-function acyclic chain (950 functions accepted; 1000 timed out in the subagent probe); no test covers deep acyclic chains. Status: PARTIALLY VERIFIED / Medium gap.
- Python String reference model / 12 conformance tests: body claims; full suite passes, but exact test count/claim not independently traced in this audit. Status: **PARTIALLY VERIFIED**.
- Multilingual fixtures / byte-identical MXBC: body claims; full suite passes; exact per-fixture assertions not independently traced. Status: **PARTIALLY VERIFIED**.
- Main/v0.1/frozen contract unchanged: contract blob `c01268d4...` at base/current; no Contract path in #33 diff? We did not enumerate #33 diff for Contract; the PR #36 diff has no Contract path, and contract blob is unchanged at base/current. For #33 specifically, the full diff includes V0.8 reports but the contract blob is unchanged. Status: **PARTIALLY VERIFIED** (blob unchanged; no dedicated Contract-path check for #33).
- Experimental limitations: PR body admits no recursion in runtime, etc. These are documented, not hidden. The PR is a preparation/expanded experiment, not a production-ready compiler.

### 1.5 Defects / severity

| ID | Severity | Finding | Evidence | Status |
|---|---|---|---|---|
| A-01 | High | Current-head CI/767 not cited; body’s “Final report Exact-Head” is historical f48bfebc/719; #557 is synthetic merge 0408f51f, #556 is exact head 0f8480e; CHANGELOG #552 is a different branch. | PR #33 body/CHANGELOG; runs #493/#552/#556/#557; local 719/767 | FAILED for current-head attribution; historical #493 VERIFIED |
| A-02 | High | 29/41 changed files are V0.8/M2/M5; only 9 V0.7-specific + 3 metadata; “V0.7-only” scope misleading; base is unmerged PR #32 head. | `git diff --name-only 493866f..0f8480e`; PR #32 metadata | FAILED for “V0.7-only” scope; VERIFIED for 29/9/3 classification |
| A-03 | High | `mx/semantic_core_v06.compile_source_v06` accepts recursion and emits MXBC_V2_VERIFIED; V0.7 recursive DFS raises unhandled RecursionError on a 1500-function acyclic chain; no deep-chain test. | `repro33_recursion.py`, `repro33_chain.py`; `mx/semantic_core_v06.py`/`v07.py` | PARTIALLY VERIFIED (V0.7 rejects; V0.6 accepts; deep chain crashes) |
| A-04 | Info | #33 remains open/draft/unmerged; head includes PR #34/#35 history; stacked on unmerged PR #32; not a clean standalone V0.7 deliverable. | PR metadata; ancestry | VERIFIED |
| A-05 | Low | Exact per-fixture/multilingual/12-test claims not independently traced; full-suite pass only. | Body; full suite 767 | PARTIALLY VERIFIED |

### 1.6 Overstated / superseded claims

- “Final report Exact-Head CI Run #493 ... 719/719” → historical snapshot; current head is 0f8480e with 767/767, #556 exact head and #557 synthetic merge 0408f51f. **FAILED for current-head attribution; #493 VERIFIED historical.**
- “V0.7-only/41-file scope” → 29/41 files are V0.8/M2/M5; **FAILED for V0.7-only scope**; 29/9/3 classification VERIFIED.
- CHANGELOG “Run #552 passed: 767...” → #552 is on `mission/m2-m5-repair-20261211` at `93e924d...`, an ancestor of the head; **different-branch citation**, not current-head evidence.
- “Direct and indirect recursion rejected before bytecode generation” → true for V0.7 wrapper; false/unqualified for V0.6, which accepts and emits; V0.7 1500-chain crashes. **PARTIALLY VERIFIED / Medium gap.**
- “12 conformance / multilingual / byte-identical” → plausible and full suite passes, but exact claims not independently traced; **PARTIALLY VERIFIED**, not a current defect.

### 1.7 Remaining implementation work

- Update PR #33 body/CHANGELOG: cite #556/767 for the exact current head; label #493 historical and #552 different-branch; explicitly state 29/41 V0.8/M2/M5 files and the unmerged PR #32 base.
- Add deep acyclic-chain regression or explicit limitation for the V0.7 recursive DFS; qualify the recursion claim for V0.6 vs V0.7 wrapper; add a test that `compile_source_v06` is not treated as the v0.7 gate.
- If #33 is intended as a clean V0.7 PR, split V0.8 files/reports or re-scope the description; otherwise label it “V0.7/V0.8 cumulative preparation.”
- No new code change required for the historical V0.7 claims; the current head passes 767. The main work is scope/CI documentation and deep-chain robustness.

---

## 2. PR #34 — V0.8 Semantic Hardening and Native Runtime Preparation

### 2.1 Metadata / current state

| Field | Value |
|---|---|
| State | `closed`, merged 2026-12-11T08:29:43Z by `cleanheart` |
| Base (at open) | `03577720d11786bdb8a5cc56ad83c23bbb2b4692` |
| Head | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` |
| Size | 39 commits, 32 files, +2886/−2 |
| Merge commit | `0f8480e309cf039101b019483f678a9455980a23` (parents `1f8a7a7f...`, `fc25c9db...`) |
| Merged? | Yes (GitHub API `merged: true`; merge commit ancestry verified) |
| Base branch current | `1f8a7a7f...` (parent of merge) |

### 2.2 Full history / ancestry

- `git cat-file -p 0f8480e` shows parents `1f8a7a7f` and `fc25c9db`; `git cat-file -p adfd12c0` shows parents `91e85d0c` and `d0e46a08`.
- `d0e46a08` (PR #35 head) is ancestor of `fc25c9db` and `f36cade8`; `adfd12c0` (PR #35 merge) is ancestor of `f36cade8`; `03577720` is ancestor of `fc25c9db`; `493866f` is ancestor of `0f8480e`.
- This verifies the PR #34 body’s claim “PR #35 merge preserved in ancestry: adfd12c0” — **VERIFIED** with full history, not just PR metadata.
- `fc25c9db` is PR #34 head and is the base for #36 (via `0f8480e`).

### 2.3 CI / test evidence

| Evidence | Exact SHA / run | Result | Status |
|---|---|---|---|
| PR body historical #552/ID `48743702440`, job `149841969453`, SHA `93e924d851c1bffe9a402b602d61f4dfff8c87d4`, 767 tests | job success, 17 steps | metadata verified; 767 count from body/local later | VERIFIED (job) / 767 local at fc25c9db |
| PR body #553/ID `48743921092`, job `149842697283`, SHA `fc25c9db...`, 767 tests | job success, 17 steps | metadata verified | VERIFIED |
| Local full suite at `fc25c9db` | `fc25c9db...` | **767/767 OK** | VERIFIED |
| Artifact `16499907177` / SHA-256 `324b7e7870ac9388bdab3f148d4310ccaa07c030deab0b9d124041bbddc5840d` | #552 run | not downloaded/re-hashed in this audit | NOT VERIFIED |

### 2.4 Claims / M2/M5 implementation vs later corrections

PR #34 body claims M2/M5 original implementation and closure. Later #36 commits show:

- `469ca35` “M2 AST Call import and nonlocal loop counter repair”: adds `Call` import and `nonlocal loops`; at `fc25c9db` those were missing. This is a real defect in the merged #34 M2 implementation for function calls/loops. **The #34 “M2 closure” claim is historical and incomplete.**
- `11712c1` “M2: independent Oracle instead of replayed evaluator” and `dfe3dff6`/`b3823b5` test corrections: #34’s M2 oracle was replay-based; #36 replaced it with independent Oracle tests/implementation. #34’s “independent Oracle” wording was not yet true.
- `48aab7e`/`a3ca482`/`d102ed2`: M5 identity digest/CFG rebuild/source-map digest fixes; #34’s M5 implementation was later extended/changed; `mx/semantic_identity_v08.py` PR #34→#36 diff +355/−22.
- `93e924d`/other commits: earlier M2 fixes; #34 is a baseline, not final.

**Conclusion:** PR #34’s merge fact is VERIFIED, but its “M2/M5 closure / final implementation” claims are **FAILED as closure** and SUPERSEDED by #36. The merged #34 code had real call/loop defects, a cause-blind M2 minimizer, and a non-source-bound M5 verifier; #36 fixed/extended them. Do not use #34 as final M2/M5 closure evidence.

### 2.4b Material M2/M5 corrections verified in this audit

- **M2 unsound acceptance (High, historical).** `mx/v08_property_campaign.py` at `fc25c9db` defines `_failure_signature` as `("INT_RESULT_MISMATCH", actual - expected)` only; `minimize_counterexample` accepts any smaller candidate with the same type/delta and has no construct/opcode binding. With a uniform off-by-one evaluator (`actual - 1`), original `fn main() -> Int { return 41 + (7) }` (expected 48, actual 47) and candidate `fn main() -> Int { return 41-7 }` (expected 34, actual 33) both have signature `["INT_RESULT_MISMATCH", -1]`; PR #34 returns `REDUCED` and minimizes to the SUB expression. PR #36 rejects with `different_construct_identity`. Reproduction: `reports/audits/repro34_m2_same_delta_opcode.py` → `STATUS: REDUCED`, minimized input `fn main() -> Int { return 41-7 }`, actual 33, signature −1.
- **M5 cross-source constant swap (High, historical).** At `fc25c9db`, `verify_provenance_chain_v08` checks MXBC sha256/artifact digest, decoded CFG/verified CFG equality, source-map cardinality/locations/opcodes/spans and digests, but does not recompile the original source or compare MXBC constants to AST literal values. Taking an honest build from `42 + (7)` and swapping in the `41 + (7)` MXBC/verified_cfg while recomputing `artifact_digest`/`source_map_digest` produces `FORGED_ACCEPT: ATOM.PROVENANCE.CHAIN.V08:32af12ef5ff1ab05883d3aea2d2a82901ef210d3dde5a5334d990d872280320d`; PR #36 rejects the same forgery with `MXBC constant does not match AST literal value`. Reproduction: `reports/audits/repro34_m5_cross_source.py`.
- **#36 repairs:** `469ca35` adds `Call`/`nonlocal loops`; `11712c1` adds independent Oracle; `48aab7e`/`a3ca482`/`d102ed2` add identity digests/source rebuild/source-map digest/rejection order; the adversarial suite includes same-delta/different-opcode and cross-source constant cases. The M2/M5 implementation/adversarial suites are green at `f36cade8` (52/52, 26/26, 41/41), but the included reviewer suite is red at the tip (see 4.9).

### 2.5 Defects / severity

| ID | Severity | Finding | Evidence | Status |
|---|---|---|---|---|
| B-01 | High (historical) | `fc25c9db` M2 `mx/v08_property_campaign.py` missing AST `Call` import and `nonlocal loops`; function-call/loop execution/minimization broken until #36 `469ca35`. | `git show fc25c9db:... | grep` vs `git show 469ca35`; #36 body | VERIFIED |
| B-02 | High (historical) | M2 minimizer is cause-blind (same type/delta only); accepts `41-7` for `41+(7)` under a uniform off-by-one evaluator; #36 rejects `different_construct_identity`. | `repro34_m2_same_delta_opcode.py`; `mx/v08_property_campaign.py` at fc25c9db | FAILED as closure; #36 repair VERIFIED |
| B-03 | High (historical) | M5 verifier accepts a self-consistent cross-source constant swap (`42+(7)` model + `41+(7)` MXBC/verified_cfg with recomputed artifact/source-map digests); chain `32af12ef...`; #36 rejects constant mismatch. | `repro34_m5_cross_source.py`; `verify_provenance_chain_v08` at fc25c9db | FAILED as closure; #36 repair VERIFIED |
| B-04 | Medium | #34 M5 implementation lacked later source-bound identity digest/CFG rebuild; #36 added; #34 “closure” superseded. | `git diff fc25c9db..f36cade8 -- mx/semantic_identity_v08.py` (+355/−22); commits 48aab7e/a3ca482/d102ed2 | PARTIALLY VERIFIED / superseded |
| B-05 | Low | Artifact ID/SHA-256 from #552 not downloaded/re-hashed; only metadata/body claim. | GitHub artifact ID; no download | NOT VERIFIED |
| B-06 | Info | `mergeable_state: unknown` because PR is closed/merged; not a readiness signal. | PR metadata | VERIFIED (info) |

### 2.6 Overstated / superseded claims

- “M2/M5 closure” / “Closed scope” → historical baseline; #36 is the corrective closure. **FAILED as closure for #34’s minimizer/verifier; merge fact VERIFIED.**
- “M2 minimizer accepts same failure” → #34 only checks type/numeric delta; same-delta/different-opcode candidate is accepted. **FAILED for closure.**
- “M5 source-bound/direct SHA” → #34 checks digests/internal consistency but not source rebuild/constants; cross-source swap accepted. **FAILED for closure.**
- “Independent Oracle” in #34 → replay-based at that time; #36 `11712c1` changed it. **PARTIALLY VERIFIED (superseded by #36).**
- “M5 source-bound implementation” → later extended by #36; #34 version is not final. **PARTIALLY VERIFIED (superseded by #36).**
- Merge fact itself is **VERIFIED**; only closure/implementation wording is historical/failed.

### 2.7 Remaining implementation work

- #34 needs no new code for historical record; #36 carries the repairs. For the record, document #34 as a baseline with known M2 cause-blind minimization, M5 cross-source forgery, call/loop defects, and not final closure.
- If any #34-specific artifact is cited, download/re-hash the artifact and record the SHA-256; otherwise mark artifact NOT VERIFIED.
- #36 must include regression tests for same-delta/different-opcode and cross-source constant swap (it does) and update the reviewer suite/QA evidence (see 4.9); then Owner review/merge decision.

---

## 3. PR #35 — Semantic Identity and Hardening

### 3.1 Metadata / current state

| Field | Value |
|---|---|
| State | `closed`, merged 2026-12-10T14:31:06Z by `cleanheart` |
| Base (at open) | `d0e061808b79a0e02e79210cee5a8b6fd1db9378` |
| Head | `d0e46a08354f6dd34253dcd169de7fa5182ef117` |
| Size | 14 commits, 13 files, +778/−1 |
| Merge commit | `adfd12c0fc1ffa693622b7dd8344c94adfef2785` (parents `91e85d0c...`, `d0e46a08...`) |
| Merged? | Yes (GitHub API; ancestry verified) |

### 3.2 Full history / ancestry

- `d0e46a08` is ancestor of `fc25c9db` and `f36cade8`; `adfd12c0` is ancestor of `f36cade8`.
- `d0e06180` is ancestor of `d0e46a08`; `91e85d0c` is the PR #35 base branch current commit (parent of merge).
- Full history verifies the merge/ancestry, not just API metadata.

### 3.3 CI / test evidence

| Evidence | Exact SHA / run | Result | Status |
|---|---|---|---|
| PR body job IDs `149229928916`/`149229881603`, 740 tests | #519/ID `48568543899` PR event, #518/ID `48568530262` push, head `d0e46a08...` | both jobs success, 14 steps; local 740/740 OK | VERIFIED |
| Report revision #515/ID `48567923466` @ `bfe53c0e8ef450c1c580669777630c8219057807` | job success | report revision, not PR head | VERIFIED (report) |
| #511–#513 740 each | earlier commits | body historical | VERIFIED (metadata/body) |
| Local full suite at `d0e46a08` | `d0e46a08...` | **740/740 OK** | VERIFIED |

### 3.4 Claims / limitations / gaps

- Semantic identity/SCC/CFG/source-map integrity: full 740 passes; `tests/test_semantic_identity_v08.py`, `test_graph_hardening_contract_v08.py`, `test_control_flow_v2.py`, etc. Direct/indirect recursion rejection is tested. But the source-map integrity guard is not wired into `compile_source_v08`, and the 1000-case campaign calls `compile_source_v06`; the “hardening/guard” claims are broader than the tested components. Status: **PARTIALLY VERIFIED**.
- PR body explicitly admits remaining gaps: full Source→Span→AST→Semantic Entity→Typed IR→CFG→MXBC adversarial identity chain is outstanding; single-block CFG; graph-wide CFG validation in Python only; native String runtime/ABI; runtime recursion; full self-hosting. These are **documented limitations**, not hidden. Status: **VERIFIED** as documented gaps.
- 10,000-node DAG / 500 generated single-block CFG / 1000 Python graphs counts: body claims; exact counts not independently traced in this audit. Status: **PARTIALLY VERIFIED**.
- “Both compile and execute in existing VM”: full 740 passes; exact per-claim mapping not independently traced. Status: **PARTIALLY VERIFIED**.
- `mx/graph_hardening_v08.py` leaks built-in `TypeError` on malformed inputs (`strongly_connected_components(3, None)/(3,5)`, `reject_recursive_graph(3, None)`), despite its docstring “never raises a built-in TypeError.” The defensive tests use valid inputs; the TypeError leak is real. Status: **FAILED for docstring/enforcement claim; LOW/MEDIUM severity.**
- The 1000-case campaign test calls `compile_source_v06`, not `compile_source_v08`, and writes a literal `actual_compiler_result = "MXBC_V2_VERIFIED"`; it is not v0.8 evidence despite its name. Status: **FAILED for “v0.8 campaign” claim; test itself passes. Medium.**

### 3.5 Defects / severity

| ID | Severity | Finding | Evidence | Status |
|---|---|---|---|---|
| C-01 | Medium | Full Source→…→MXBC chain, multi-block/join-heavy CFG, graph-wide CFG validation, native String/ABI, runtime recursion, full self-hosting remain; PR body admits them. | PR #35 body; roadmap; spec | PARTIALLY VERIFIED / documented gaps |
| C-02 | Low | 10k/500/1000 counts and per-claim mapping not independently traced; full suite pass only. | Body; full suite 740 | PARTIALLY VERIFIED |
| C-03 | Medium | `validate_instruction_provenance` is not called by `compile_source_v08`; patching it still yields `MXBC_V2_VERIFIED` with 0 guard invocations. The “guard” is not an enforcement gate. | `repro35_guard_not_wired.py`; `mx/graph_hardening_v08.py`; `mx/semantic_identity_v08.py` | FAILED for enforcement claim; utility VERIFIED |
| C-04 | Medium | `tests/test_semantic_identity_v08.py:78-100` calls `compile_source_v06` and hardcodes `"MXBC_V2_VERIFIED"`; the 1000-case test is not v0.8 evidence. | Read test; `d0e46a08` | FAILED for “v0.8 campaign” claim; test itself passes |
| C-05 | Low/Medium | `mx/graph_hardening_v08.py` leaks built-in `TypeError` for malformed inputs; docstring “never raises a built-in TypeError” is false. | `repro35_graph.py`; `mx/graph_hardening_v08.py` | FAILED for docstring claim |
| C-06 | Info | `mergeable_state` not used; merged PR metadata is historical. | PR metadata | VERIFIED (info) |

### 3.6 Overstated / superseded claims

- “Source-map integrity guard / defensive instrumentation” → `validate_instruction_provenance` exists but is not wired into `compile_source_v08`; patching it still yields `MXBC_V2_VERIFIED` with 0 guard invocations. **FAILED for enforcement.**
- “1000-case v0.8 campaign” → the test calls `compile_source_v06` and hardcodes `"MXBC_V2_VERIFIED"`; the name is misleading. **FAILED for “v0.8 campaign” claim.**
- “Hardening” breadth → SCC/rejection/parity are real and tested, but the source-map guard/campaign/TypeError claims are overstated; **PARTIALLY VERIFIED.**
- No major overstatement in the body’s *documented remaining gaps*; those are accurate. The mismatch is between the body’s “guard/campaign” emphasis and the actual wiring/test scope.

### 3.7 Remaining implementation work

- Wire `validate_instruction_provenance` into `compile_source_v08` (or rename/remove the guard claim), add a test that patching it blocks MXBC emission and increments the guard invocation count, and add a malformed-input test asserting a defined error instead of built-in `TypeError`.
- Rebuild the 1000-case test against `compile_source_v08` with real v0.8 digests/determinism/double-compile fields, or rename it `test_1000_case_compile_source_v06` and keep it as a baseline.
- Full Source→…→MXBC chain, multi-block/join-heavy CFG, ATOM local graph-wide CFG, native String/runtime, runtime recursion, self-hosting (next mission) — these are documented gaps, not #35 defects.
- No new #35 code change is required for this audit; #35 is a merged historical baseline.

---

## 4. PR #36 — M2/M5 Corrective Repairs

### 4.1 Metadata / current state

| Field | Value |
|---|---|
| State | `open`, `draft: true`, unmerged |
| Base | `mission/atom-v0-7-core-001` @ `0f8480e309cf039101b019483f678a9455980a23` |
| Head | `mission/m2-m5-corrective-20261211` @ `f36cade8e078010df7430e39f9adb374a6dc00f0` |
| Size | 34 commits, 22 files, +4646/−156 |
| `mergeable` | `clean` (but required checks/ruleset 403/NOT VERIFIED) |
| Updated | 2026-12-11T14:45:02Z |
| Merged? | No |

### 4.2 Exact HEAD / CI attribution

| Run | Event / PR | Head SHA | Synthetic merge / GITHUB_SHA | Job | Conclusion | Steps | Time |
|---|---|---|---|---|---|---|---|
| #618 / ID `48805008071` | push / no PR | `f36cade8...` | — | `150052870151` compiler | success | 17/17 success | 14:41:06–14:42:08Z |
| #619 / ID `48805021015` | pull_request / PR #36 | `f36cade8...` (`pull_request.head.sha`, `pull_request_head_sha`) | `211e58733596298a0437f0431eb7adfad2c305ab` (GITHUB_SHA) | `150052914195` compiler | success | 17/17 success | 14:41:10–14:42:14Z |

- Run #619 log prints: `commit=211e5873...`, `head_sha=f36cade8...`, `pull_request_head_sha=f36cade8...`, `event=pull_request`, `run_id=48805021015`, `run_number=619`.
- Run #618 is a push at the same branch head; it is not a PR event. Both validate the same branch SHA `f36cade8...`.
- Historical runs (not current): #610/#611 @ `18bb9602...`; #614/#615 @ `5a4753f...`; #616 @ `5a4753f...` on the next-mission branch. They are not current HEAD evidence.
- Check-runs/combined status: **403** `Resource not accessible by personal access token []`; required checks/ruleset/branch protection **NOT VERIFIED**. `mergeable: clean` is not merge-readiness proof.

### 4.3 Local verification at exact HEAD `f36cade8...`

Commands/results (worktree detached at `f36cade8...`):

| Suite | Command | Result |
|---|---|---|
| Full repository | `python -m unittest discover -s tests` | **831/831 OK** |
| M2 focused (workflow command) | semantic identity + `M2MinimizerRejectionTests` + `M2CampaignFailureBranchTests` + `IndependentOracleFunctionAndLoopTests` | **52/52 OK** |
| M5 provenance | `tests.test_provenance_chain_v08` | **26/26 OK** |
| Combined M2/M5 adversarial | `tests.test_m2_m5_corrective_adversarial` | **41/41 OK** |
| P0-010 counted For loop | `tests.test_p0_010_counted_for_loop` | **29/29 OK** |
| Language v0.2 | `tests.test_language_v2` | **17/17 OK** |
| Integrated compiler/runtime | `tests.test_execution_v2` / `test_language_v2` integration | **11/11 OK** |
| Compiler vertical slice | vertical-slice command | **13/13 OK** |
| CFG/IR | CFG/IR focused | **31/31 OK** |
| V0.1 compatibility + bytecode | V0.1/bytecode focused | **14/14 OK** |
| Frozen MXBC v2 | frozen MXBC focused | **4/4 OK** |
| Rest | other focused modules | **105/105 OK** |

These counts match PR #36 body and the CI step success; the CI job logs’ full-suite exact tail was not directly readable, so the counts are **VERIFIED by local reproduction at the exact SHA**, not by reading the CI log tail.

### 4.4 M2 adversarial verification

Test inventory (current `tests/test_m2_m5_corrective_adversarial.py`, 41 tests):

- `M2MinimizerRejectionTests`: forged signature, forged expected, no-failure, same-delta SUB, 41+7 regression/construct identity, deterministic reduction/replay, JSONL determinism.
- `M2CampaignFailureBranchTests`: original-failure preservation / replay, alternate failure signature, no-reduction/rejection paths.
- `IndependentOracleFunctionAndLoopTests`: direct independent Oracle for function/loop cases (15 tests).

Key verified behaviors:

- M2 original failure preservation: `11712c1` fixes replay-based oracle; `dfe3dff6`/`b3823b5` tests pass; full 52/52 focused.
- Deterministic reduction: tests pass; `NO_REDUCTION != REDUCED` historical bug was fixed in local work; current head passes.
- Forged artifacts rejected: tests pass; the suite includes forged signature/expected/no-failure/same-delta/construct cases.
- Test authenticity: the adversarial suite uses real compiler/VM with a documented test-only decoded-program mutation for CFG/MXBC construction; it is not a mocked production path. The reviewer suite also includes source-map/CFG/identity swap cases. Test counts alone were not accepted; the rejection behaviors were traced.

**M2 conclusion:** strong; **VERIFIED** for the tested adversarial behaviors and deterministic reduction, subject to the test-only mutation being understood as a fixture-construction technique.

### 4.5 M5 adversarial verification

Test inventory/current cases:

- alternate MXBC with stale `artifact_digest` rejected;
- empty/malformed identity digests rejected;
- changed source map with recomputed digest rejected;
- structurally valid forged CFG targets rejected;
- identity digest tampering;
- stale provenance chain rejected;
- CLI malformed input;
- `test_16_AC_forged_self_consistent_core_model_tamper_rejected` and `test_17_AC_build_identity_swap_rejected` in the reviewer suite (902 lines) — these cover forged model/identity swaps.

**M5 strong except the identity-digest field gap below.**

### 4.6 Critical finding: M5 identity-digest binding gap

- **File:** `mx/semantic_identity_v08.py`, function `_verify_identity_binding`, around lines 270–300 (at `f36cade8...`; line numbers may shift with edits).
- **Observation:** `expected_semantic_digest` and `expected_provenance_digest` are computed from the canonical model/entities, but the function returns/uses them without comparing them to `identity.semantic_digest` and `identity.provenance_digest`. The verifier re-derives the chain from the canonical model and checks artifact/CFG/source-map/chain, but not those two metadata fields.
- **Reproduction:** a script in the worktree built a valid M5 artifact, then created a build with the same canonical model/entities but replaced `identity.semantic_digest`/`identity.provenance_digest` with alternate 64-hex strings, recomputed the provenance chain digest, and called `verify_provenance_chain_v08`. The verifier **accepted** the forged build.
- **Observed result:** `ACCEPTED_FORGED_IDENTITY_DIGESTS` / status ACCEPT; the test suite does not contain this exact case, so the 41/41 adversarial suite passes while the specific claim is false.
- **Severity:** Medium. The actual MXBC/CFG/source map/artifact are still bound; a deeper semantic forgery or actual bytecode tampering is not made easier. But the verifier’s stated “identity digest binding” is incomplete, and a self-consistent metadata-only forgery is accepted. It also weakens the audit trail: a build could carry wrong semantic/provenance digest labels while the rest is valid.
- **Why tests pass:** the existing tests replace the whole build identity or change the model/entities; they do not preserve canonical model/entities and swap only the digest fields. A new regression test is required.
- **Recommended fix:** in `_verify_identity_binding`, compare `identity.semantic_digest == expected_semantic_digest` and `identity.provenance_digest == expected_provenance_digest` (and/or recompute both from the same canonical object); add an adversarial test “forged identity digests with recomputed chain rejected.”
- **Status:** **FAILED** for the specific claim “M5 fail-closed against forged/tampered identity digests”; **PARTIALLY VERIFIED** for overall M5 gate (other bindings/rejections work).

### 4.7 Other PR #36 limitations / documented gaps

- Post-emission provenance gate: docstring admits it is defense-in-depth; no trusted external anchor/signature; SHA-256 is integrity only, not authenticity.
- `merge_group` event: not covered; PR/push only. No CI evidence for merge-group.
- Property campaign: bounded/generated cases; not exhaustive; adversarial tests are targeted, not proof of all possible reductions.
- CFG reconstruction: single-block/generated; no graph-wide/join-heavy native ATOM CFG validator; #35 gaps remain.
- Native String/ABI/self-hosting/runtime recursion: incomplete; Python bootstrap authoritative.
- Test-only decoded-program mutation: fixture construction for adversarial CFG/MXBC; not production mocking; still requires human review of fixtures.
- `mergeable: clean` not merge-readiness; required checks/ruleset 403; external deployment/production controls NOT VERIFIED; no `production` ref found.

### 4.8 PR #36 body claims vs evidence

| Body claim | Evidence | Status |
|---|---|---|
| M2/M5 implementation and regression evidence PASS | 831/831; 52/52; 26/26; 41/41; M5 gap 4.6 | PARTIALLY VERIFIED / OVERSTATED for M5 identity-digest |
| Current report-correction exact-head Push/PR CI PASS | #618/#619 jobs/steps success; logs head f36cade8 | VERIFIED |
| 15 new direct Oracle tests | `IndependentOracleFunctionAndLoopTests` 15; M2 focused 52/52 | VERIFIED |
| Full suite 831/831; M2 52/52; M5 26/26; adversarial 41/41; CFG/IR 31/31; V0.1 14/14; frozen 4/4; P0-010 29/29; v0.2 17/17; integrated 11/11; vertical 13/13 | local exact-head runs match | VERIFIED (local); CI log tail NOT VERIFIED |
| M5 source-bound implementation “not unnecessarily modified” | `semantic_identity_v08.py` +355/−22; commits 48aab7e/a3ca482/d102ed2 | PARTIALLY VERIFIED / imprecise |
| “M5 fail-closed against forged/tampered identity digests” | identity-digest gap 4.6; reproduction accepts | FAILED |
| Included reviewer suite `test_adversarial_review.py` 26/26 OK | 22/26 at f36cade8 (3 errors + 1 failure); QA 26/26 historical 744a201 | FAILED |
| “M5-FINAL-GAP-REPAIR: no new M5 implementation change required” | PR diff includes four M5 commits (48aab7e/a3ca482/a732668/d102ed2) before the tested SHA | PARTIALLY VERIFIED / ambiguous |
| “PR #36 remains NOT READY — BLOCKED because required-check/ruleset and external controls NOT VERIFIED” | check-runs 403; no production ref; external controls unavailable | VERIFIED (honest) |
| Next-mission spec prepared, branch at 5a4753f, spec commit b13b0bec | branch head b13b0bec; parent 5a4753f; spec blob e521131f | VERIFIED (branch/base); “based on current head” mismatch FAILED |
| Next-mission spec “Implementation authorization: *** GRANTED” | final line; spec header “PREPARED — NOT AUTHORIZED”; no Owner approval | FAILED / authorization blocked |

### 4.9 Stale/historical artifacts

- Root `MX-ATOM-V08-M2-M5-CORRECTIVE-QA-REPORT.md`: describes 744a201, 806/806, 16 adversarial tests, local-only evidence, no remote PR; current head f36cade8 has 831/831, 41 adversarial, PR #36 open/draft. **Historical snapshot; not current closure evidence.**
- `reports/missions/.../FINAL-VERDICT.md` and `SHA-MANIFEST.txt` at f36cade8 are report-snapshot 5a4753f; they include #614/#615 and explicitly say the report-correction commit’s own CI IDs must be in the PR description. They do **not** include #618/#619. This is by design; the PR body is the current external index. Treat the report bundle as historical/report-snapshot, not current final-head CI.
- PR #36 body historical SHAs `18bb9602...`, `72336a78...`, `d8f3942...`, runs #610/#611 are historical; current head is `f36cade8...`. Do not use old runs as current evidence.

### 4.10 Readiness

**Technically ready for Owner review?** Code/tests/current CI exact head: **PARTIALLY VERIFIED / technically reviewable with known gap**. The M2 side is strong; the M5 side is strong except the identity-digest field gap; current CI #618/#619 green; check-runs/ruleset/external controls NOT VERIFIED. The included reviewer suite is **FAILED** (22/26) at the tip, and QA 26/26 is historical, so the evidence bundle must be updated/labeled before Owner review. **Not merge-ready.** Recommend: fix M5 identity-digest comparison + reviewer-suite failures, commit/push, rerun CI (new SHA), then Owner review/merge. Do not call it merge-ready.

**Next mission start?** **NO** as prepared for implementation. The spec has an unauthorized “GRANTED” contradiction; the branch is based on 5a4753f, not f36cade8; PR #36 is unmerged; M5 gap/reviewer-suite red/403/controls remain. A safe sequence: (1) corrective M5 commit + reviewer-suite fix + CI; (2) Owner review/merge decision; (3) rebase next-mission spec to f36cade8 (or Owner-selected baseline) and remove “GRANTED”; (4) baseline map/depth; (5) explicit Owner approval; (6) only then isolated implementation. **Spec-only preparation/read-only baseline map** can proceed, but not implementation now.

---

## 5. Cross-PR trace (#33 → #34 → #35 → #36)

| Transition | Evidence | Finding |
|---|---|---|
| #33 V0.7 → #34 merge | #33 head 0f8480e = PR #34 merge; parents 1f8a7a7f/fc25c9db | #33 is cumulative and includes #34; not clean V0.7 |
| #35 → #34 | d0e46a08 ancestor of fc25c9db; adfd12c0 ancestor of f36cade8 | #34 includes #35; PR #34 body ancestry claim VERIFIED |
| #34 → #36 | fc25c9db is PR #34 head; 0f8480e is merge; #36 base 0f8480e | #36 corrects #34 M2 call/loop and extends M5 |
| #34 → #36 file changes | `mx/semantic_identity_v08.py` +355/−22; `mx/v08_property_campaign.py` +616/+ etc. | #36 materially extends M5/M2, not a cosmetic fix |
| #36 → next mission | next branch b13b0bec parent 5a4753f, not f36cade8 | Next mission prep is one commit behind and not on current #36 head |

---

## 6. Defects and severity (consolidated)

| ID | Severity | PR | Finding | Status |
|---|---|---|---|---|
| A-01 | High | #33 | Current-head CI/767 not cited; body’s “Final report Exact-Head” is historical f48bfebc/719; #557 synthetic merge 0408f51f, #556 exact head; CHANGELOG #552 different branch | FAILED for current-head attribution; historical #493 VERIFIED |
| A-02 | High | #33 | 29/41 files V0.8/M2/M5; only 9 V0.7-specific + 3 metadata; “V0.7-only” scope misleading; base unmerged PR #32 | FAILED for “V0.7-only”; VERIFIED for 29/9/3 |
| A-03 | Medium | #33 | V0.6 accepts recursion/emits MXBC_V2_VERIFIED; V0.7 1500-chain RecursionError; no deep-chain test | PARTIALLY VERIFIED |
| B-01 | High (historical) | #34 | M2 missing `Call` import / `nonlocal loops` at fc25c9db; fixed in #36 469ca35 | VERIFIED |
| B-02 | High (historical) | #34 | M2 minimizer cause-blind; same-delta/different-opcode accepted under uniform off-by-one; #36 rejects | FAILED as closure; #36 repair VERIFIED |
| B-03 | High (historical) | #34 | M5 accepts cross-source constant swap with recomputed digests; chain 32af12ef...; #36 rejects constant mismatch | FAILED as closure; #36 repair VERIFIED |
| B-04 | Medium | #34 | M5 later extended by #36; “closure” superseded | PARTIALLY VERIFIED |
| B-05 | Low | #34 | Artifact ID/SHA-256 not downloaded/re-hashed | NOT VERIFIED |
| C-01 | Medium | #35 | Full Source→…→MXBC chain/multi-block/graph-wide CFG/native String/runtime recursion/self-hosting remain; documented | PARTIALLY VERIFIED |
| C-02 | Low | #35 | 10k/500/1000 counts not independently traced | PARTIALLY VERIFIED |
| C-03 | Medium | #35 | `validate_instruction_provenance` not wired; patching still yields MXBC_V2_VERIFIED with 0 guard invocations | FAILED for enforcement |
| C-04 | Medium | #35 | 1000-case test calls `compile_source_v06`/hardcodes status; not v0.8 evidence | FAILED for “v0.8 campaign” |
| C-05 | Low/Medium | #35 | Graph hardening leaks built-in TypeError on malformed inputs; docstring false | FAILED for docstring |
| D-01 | High | #36 | M5 identity-digest fields not compared; forged digest build accepted | FAILED |
| D-02 | Low/Medium | #36 | “M5 not unnecessarily modified” imprecise; +355/−22 | PARTIALLY VERIFIED |
| D-03 | Info | #36 | Check-runs/ruleset/branch protection/external controls 403/NOT VERIFIED | BLOCKED |
| D-04 | Info | #36 | `merge_group` not covered; no native backend/self-hosting/runtime recursion | DOCUMENTED GAP |
| D-05 | Medium | #36 | Included reviewer suite 22/26 (3 errors + 1 failure); QA 26/26 historical 744a201 | FAILED |
| D-06 | Low/Medium | #36 | “M5-FINAL-GAP-REPAIR: no new M5 implementation change” ambiguous vs four M5 commits | PARTIALLY VERIFIED |
| D-07 | High | Next mission | Spec “GRANTED” contradicts “NOT AUTHORIZED”; branch base 5a4753f not f36cade8 | FAILED / authorization blocked |

---

## 7. Claims that were overstated or superseded

1. #33 “Final report Exact-Head CI Run #493 ... 719/719” → historical snapshot; current 0f8480e/767/#556 exact head/#557 synthetic merge 0408f51f; CHANGELOG #552 different branch. **FAILED for current-head attribution; #493 VERIFIED historical.**
2. #33 “V0.7-only/41-file scope” → 29/41 files V0.8/M2/M5; **FAILED for “V0.7-only” scope; 29/9/3 classification VERIFIED.**
3. #34 “M2/M5 closure / final implementation” → historical baseline; M2 cause-blind minimization and M5 cross-source forgery accepted; #36 repairs. **FAILED as closure for #34; merge fact VERIFIED.**
4. #34 “Independent Oracle” → replay-based at that time; #36 changed. **PARTIALLY VERIFIED (superseded by #36).**
5. #36 “M5 source-bound implementation was not unnecessarily modified” → +355/−22 and specific commits; **PARTIALLY VERIFIED / imprecise.**
6. #36 “M5 fail-closed against forged/tampered identity digests” → digest fields not compared; **FAILED for that specific claim.**
7. #36 included reviewer suite 26/26 OK / QA 26/26 → 22/26 at f36cade8 (3 errors + 1 failure); QA 26/26 historical 744a201. **FAILED for current-tip evidence bundle.**
8. #36 “M5-FINAL-GAP-REPAIR: no new M5 implementation change” → four M5 commits before the tested SHA; **PARTIALLY VERIFIED / ambiguous.**
9. Next-mission spec “based on PR #36’s current head” → branch base 5a4753f; **FAILED for “current head” claim; branch/base existence VERIFIED.**
10. Next-mission spec “Implementation authorization: ***” → contradicts “NOT AUTHORIZED”; **FAILED / authorization blocked.**

**Claims that remain valid:** merge facts for #34/#35; #33/#35/#34 CI job/step success and local full suite counts at their exact heads; #36 current CI #618/#619 job/step success; #36 local full/focused counts; #36 M2 adversarial rejection behaviors; #36 documented limitations/next-mission preparation branch existence.

---

## 8. Remaining implementation work

1. **#36 corrective M5 fix + reviewer-suite repair:** compare `identity.semantic_digest`/`provenance_digest` to expected values; fix `test_11/12/13` stale fixtures and `test_25` order expectation (or explicitly label them pre-fix); add regression test; commit/push; rerun CI; update PR body/QA evidence. Then Owner review/merge decision.
2. **#33 documentation/scope:** update current-head CI/767 (#556 exact head, #557 synthetic merge), cite #493 as historical, label #552 different-branch, state 29/41 V0.8/M2/M5 files and unmerged PR #32 base. Add deep acyclic-chain regression/limitation for the V0.7 DFS and qualify V0.6 recursion.
3. **#34 record:** mark historical baseline; document M2 cause-blind minimization, M5 cross-source forgery, call/loop defects; if citing artifact, download/re-hash; document #36 repairs as superseding closure.
4. **#35 record:** wire `validate_instruction_provenance` into `compile_source_v08` or remove/rename the guard claim; add guard-invocation/malformed-input tests; rebuild the 1000-case test against `compile_source_v08` or rename it `..._v06`; fix graph-hardening TypeError docstring/malformed inputs.
5. **Next mission:** remove/replace “GRANTED”; rebase spec to f36cade8 (or Owner-selected baseline) after #36 merge; update “based on current head” to actual base; baseline map/call-path; bounded implementation; acceptance gates; no Main/Production/Contract.
6. **External controls:** obtain check-runs/ruleset/branch protection read access or external evidence; production state; required checks; before merge/deploy claims.
7. **Audit branch hygiene:** remove stray repro scripts from worktrees, delete the old `audit/pr-33-36-independent-20261211` worktree/branch if it is not the intended final branch, and re-commit this updated audit to `mission/audit-pr-33-36-independent-20261211`.

---

## 9. #36 Owner-review readiness

- **Code/tests/current CI exact head:** PARTIALLY VERIFIED / strong. #618/#619 job/step success; local 831/831; M2 52/52; M5 26/26; adversarial 41/41; M5 gap 4.6. But the included reviewer suite is **FAILED 22/26** at the tip, and QA 26/26 is historical 744a201.
- **Merge readiness:** NOT READY — BLOCKED. Required checks/ruleset/branch protection/external controls NOT VERIFIED; M5 gap failed; reviewer-suite/QA evidence red; #36 open/draft/unmerged; no Owner approval.
- **Owner review:** Yes, with known gap. Owner can review code/tests/CI and the M5 gap, but the evidence bundle must be updated/labeled for the reviewer-suite failures before a final sign-off; merge should wait for corrective commit/CI and required-check evidence.
- **Do not** state “merge-ready,” “CI-success” from `mergeable: clean`, “26/26 OK” from a historical report, or “mission complete.”

---

## 10. Next Source-to-MXBC mission

- **Prepared spec:** `reports/missions/MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001/MISSION-SPEC.md` at next-mission branch head `b13b0bec...`; blob `e521131f...`; branch base `5a4753f...` (parent), not `f36cade8...`.
- **Contradictions/gaps:** “Status: PREPARED — NOT AUTHORIZED” vs final “Implementation authorization: *** GRANTED”; “based on PR #36’s current head” vs actual parent `5a4753f`; PR #36 unmerged; M5 gap; check-runs 403/external controls NOT VERIFIED.
- **Can start?** No implementation as prepared. Preparation/baseline map can proceed only as read-only/documentation, not implementation. Implementation requires: #36 corrective commit + reviewer-suite fix + CI; Owner review/merge decision; explicit Owner approval; rebase/remove GRANTED; baseline map/depth; acceptance gates.
- **Proposed safe sequence:** (1) fix M5 identity-digest + reviewer-suite failures + test; (2) new commit/CI; (3) Owner review/merge; (4) rebase next-mission spec to f36cade8 and remove GRANTED; (5) baseline map/call-path; (6) explicit Owner approval; (7) isolated implementation with dependencies enumerated; (8) no Main/Production/Contract changes, no release/deploy.
- **Do not start implementation now.** The spec branch is preparation/specification only, but it contains an unauthorized line; treat it as blocked for implementation.

---

## 11. Audit artifacts / commit / CI

This audit consists of the four required files:

1. `reports/audits/PR-33-36-INDEPENDENT-RETROSPECTIVE.md` (this report)
2. `reports/audits/PR-33-36-EVIDENCE-MATRIX.json`
3. `reports/audits/PR-36-M2-M5-ADVERSARIAL-RESULTS.md`
4. `reports/audits/SOURCE-TO-MXBC-REMAINING-GAPS.md`

The files are on an isolated audit branch. The exact branch-head commit SHA and the CI run/job IDs for the audit commit are recorded in the final response after push/CI; a commit cannot embed its own SHA without changing itself, so this report does not self-reference the final SHA. The audit branch does not change PR #36, Main, Production, or the frozen Contract.

Supporting reproduction scripts (not part of the four required deliverables): `reports/audits/repro33_recursion.py`, `repro33_chain.py`, `repro34_m2_same_delta_opcode.py`, `repro34_m5_cross_source.py`, `repro35_guard_not_wired.py`, `repro35_graph.py`, and `repro_m5_identity_gap.py`. They are deterministic scratch reproductions for the historical/current gaps and must be run from the relevant PR head worktree (or with `PYTHONPATH` pointing to it).

---

## 12. Limitations / unavailable evidence

- **Check-runs/combined status 403:** required checks/ruleset/branch protection/merge-readiness **NOT VERIFIED**.
- **`production` ref/tag:** not found; production write/deploy controls/deployment status **NOT VERIFIED**.
- **Write-capable credential:** unavailable; no push/merge/PR comment/release/deploy attempted.
- **Subagent results:** four virtual agents were dispatched and their final summaries returned; they are same-model (upstage/solar-mini-4-5:free) procedural role findings, not human or independent-agent consensus. Key new evidence was verified by coordinator reproduction/CLI; subagent findings are corroboration, not a substitute for exact-SHA proof.
- **Included reviewer suite:** `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/evidence/test_adversarial_review.py` is red at `f36cade8` (22/26; 3 errors + 1 failure). The failures are stale fixtures (`test_11/12/13` original actual 49 vs real 48) and an order expectation (`test_25` `["emit","verify"]` vs actual `["emit","verify","emit"]`); rejection behavior itself passes. QA 26/26 is historical at `744a201`.
- **Write-capable credential:** the GitHub MCP token lacked write access; no PR merge/close/PR comment/release/deploy or protected-ref push attempted. The audit branch was pushed via the local git remote and a separate channel; that does not imply write access to protected refs or PRs.
- **CI log tail:** full-suite exact “Ran 831 tests...” line was not directly readable from the available CI log tail; local reproduction at the exact SHA gives 831/831. Job/step conclusions and head SHAs are verified.
- **Check-runs/combined status 403:** required checks/ruleset/branch protection/merge-readiness **NOT VERIFIED**.
- **`production` ref/tag:** not found; production write/deploy controls/deployment status **NOT VERIFIED**.
- **Historical job logs:** #33/#34/#35 per-step exact logs not all re-fetched; metadata/local full suites are used.
- **Artifact hash:** #34 artifact ID/SHA-256 not downloaded/re-hashed; NOT VERIFIED.
- **External controls:** deployment/production/branch protection required-check enforcement NOT VERIFIED.
- **Authenticity:** SHA-256 is integrity only; no trusted anchor/signature; no cryptographic authenticity claim.

---

## 13. Conclusion

- **PR #33:** open/draft/unmerged; V0.7/V0.8 cumulative branch; historical 719/719 and current 767/767 verified; body/scope/stale CI citation issues (Medium/Low); no new code required.
- **PR #34:** merged historical baseline; merge/ancestry/CI/767 verified; M2 call/loop defect and M5 supersession are real but repaired in #36; artifact hash not verified; closure claims superseded.
- **PR #35:** merged historical baseline; merge/ancestry/CI/740 verified; remaining provenance/CFG/native String/self-hosting gaps documented; counts/claims partly verified.
- **PR #36:** open/draft/unmerged; current CI #618/#619 green at exact `f36cade8...`; local 831/831 and focused suites pass; M2 adversarial strong; M5 strong except identity-digest field gap (FAILED); PR body overstates “not unnecessarily modified” and “M5 fail-closed” in one respect; check-runs/controls 403/NOT VERIFIED.
- **#36 Owner review:** technically reviewable with known gap; **not merge-ready**.
- **Next mission:** not safe to start as prepared; spec has unauthorized GRANTED and base mismatch; wait for #36 corrective fix/CI, Owner approval, merge/rebase, and external-control evidence.
- **Mission complete?** No. The four audit artifacts exist on the isolated branch, but the final commit/CI and Owner approval are the remaining closure steps; the audit findings are complete, the mission is not a release/merge/implementation mission.
