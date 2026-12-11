# Independent Regression & Evidence Review — MX-ATOM V0.8 M2/M5 Corrective

**Mission:** MX-ATOM V0.8 M2/M5 corrective (`mission/m2-m5-corrective-20261211`)
**Review target (authoritative):** branch tip `0f8480e309cf039101b019483f678a9455980a23`
(= `origin/mission/atom-v0-7-core-001`), verified from a pristine `git archive HEAD` snapshot.
**Reviewer:** automated/agentic independent regression & evidence review. Not a human expert
review and not a substitute for human QA sign-off. Four concurrent subagents were in scope;
this report covers only the reviewer's disjoint scope (M2 minimizer + M5 provenance/identity
adversarial verification). I did not rely on the implementation authors' conclusions.
**Date:** 2026-12-11 (Asia/Dhaka); evidence snapshot times in UTC noted below.

---

## 0. Bottom line

* **Branch tip `0f8480e` is green on the repository's own suites:** full 767-test suite
  `OK` (85.664s), focused M2 4/4 `OK` (3.228s), focused M5 12/12 `OK` (0.340s), combined
  M2/M5 file run 28/28 `OK` (35.133s).
* **My independent adversarial suite (26 checks) finds 6 distinct gaps on the branch tip:**
  18 checks pass; 4 test methods fail (`test_03`, `test_16`, `test_17`, `test_23`) and 1 test
  method errors across 3 subtests (`test_22`, counted as 6 error units with `test_11/12/13`).
  The most substantive are:
  * **F-M5-1 (high):** a forged semantic model (`IntLiteral 41 -> 42`) with recomputed
    semantic/typed-IR digests is **accepted**, while the emitted MXBC still computes 48
    (not 49). The verifier does not re-derive the MXBC from the model or cross-check node
    semantics, so the "forged self-consistent core rejection" criterion is not met for
    model-level tampering with two recomputed digests.
  * **F-M2-1 / F-M5-2:** a forged original signature is accepted (minimizer trusts the
    supplied `FailureEvidence.failure_signature`), and `build.identity` is preserved but not
    bound/verified by `verify_provenance_chain_v08` (swapping it for a different source is
    accepted).
  * **F-M2-2:** controlled parse (`ParseError`), runtime (`MXBCV2RuntimeError`) and semantic
    (`TypeCheckError`) candidate errors escape `minimize_counterexample`; it catches only
    `SemanticIdentityError`.
  * **F-M5-3 / F-M5-4 (documentation):** the docstrings claim `SemanticIdentityError` for
    every rejection (semantic/type/parse errors actually raise `SemanticCoreV06Error`) and
    do not document the post-emission defense-in-depth order/limitation.
* **Passing independent checks include:** the 120-set independent minimizer oracle, original
  signature recomputation, ADD-specific same-delta different-opcode rejection, minimized ADD
  construct retention, the real `41+(7)` ADD regression (clean 48 / defective 49), minimized
  source/expected/actual consistency, the real campaign failure branch (200/200 failures with
  ADD-retaining minimizations and a matching artifact), a clean 200-case campaign (0 failures),
  alternate-MXBC stale-digest rejection, source-map opcode/index/order/cardinality binding,
  22 malformed-input cases all raising `SemanticIdentityError`, CLI exit codes/JSON/rejection,
  the post-emission `emit -> verify` order with tampered emission rejected, and chain
  determinism/single-link tamper detection.
* **The shared working tree is dirty with other actors' uncommitted edits** (5 modified files
  plus a new adversarial test file). At the snapshot it was syntactically broken in
  `tests/test_semantic_identity_v08.py` (IndentationError line 374), so its full suite was not
  green (779 collected, 1 import error). Its own 15-test adversarial file passed 15/15 and its
  focused M2/M5 run passed 48/48, but those changes are **not committed and not part of the
  branch tip**; I did not modify or commit them. They are a moving target and must be committed
  and re-verified as a whole before being treated as the deliverable.

---

## 1. Scope, safety, and method

* **Read-only with respect to implementation.** I did not edit `mx/`, `tools/`, `tests/`, or any
  existing report. My writes are confined to
  `reports/missions/MX-ATOM-V0.8-M2-M5-CORRECTIVE-001/evidence/` (this report's test file and logs).
  I did not commit, push, create branches, merge, revert, release, deploy, force-push, or delete
  branches. No `git worktree`/`checkout` was used in the main repository; the pristine snapshot
  was made with `git archive HEAD` into `/tmp/mxatom-review/head`.
* **No modification of protected refs.** `main` = `7f2d7894e438123684e755031c279aa95191b69a`
  (unchanged); there is **no production branch and no tags**; the frozen contract blob
  `c01268d49cda864254cd70cc012f9d88e3df7fac` is the blob of
  `docs/architecture/mxbc-v2-binary-contract-v1.0.md` in both HEAD and the working tree, and
  `git diff main..HEAD -- <contract>` is empty.
* **Independent oracle / counterexamples.** The M2 oracle is a separate implementation in
  `evidence/test_adversarial_review.py` (own signature derivation, own selection/replay), not a
  call to the production minimizer. The M5 forged-core and identity-swap cases are constructed
  by mutating real builds and recomputing the affected digests, not by using the production
  verifier to decide the expected result.
* **Working tree caveat.** Other concurrent actors modified the shared working tree while I
  reviewed (see §6). The authoritative target is the committed branch tip; the dirty tree was
  used only for a secondary snapshot and was not treated as the review target.

### Exact commands and results (branch tip `0f8480e`, pristine snapshot)

| Purpose | Command (cwd = pristine snapshot) | Exit | Result | Time |
|---|---|---:|---|---:|
| Full repository suite | `python -m unittest discover -s tests -v` | 0 | `Ran 767 tests` / `OK` | 85.664s (91s wall) |
| M2 focused 4 (report command) | `python -m unittest tests.test_semantic_identity_v08.SemanticIdentityV08Tests.test_property_campaign_is_reproducible_and_can_minimize_a_failure ... test_minimizer_rejects_different_failure_and_no_failure ... test_minimizer_is_deterministic_and_handles_empty_candidates ... test_original_failure_evidence_is_immutable -v` | 0 | `Ran 4 tests` / `OK` | 3.228s |
| M5 focused 12 | `python -m unittest tests.test_provenance_chain_v08 -v` | 0 | `Ran 12 tests` / `OK` | 0.340s |
| M2/M5 files combined | `python -m unittest tests.test_semantic_identity_v08 tests.test_provenance_chain_v08 -v` | 0 | `Ran 28 tests` / `OK` | 35.133s |
| Independent adversarial suite | `python _review_adv.py -v` (copy of `evidence/test_adversarial_review.py`) | 1 | `Ran 26 tests` / `FAILED (failures=4, errors=6)` | 36.777s |

Logs: `evidence/logs/head_full.log`, `focused_head.log`, `adversarial_head.log`.

Initial shared-tree baseline before other actors' edits: full suite `Ran 767 tests / OK`,
116.039s, exit 0 (log `.corrective-baseline.log` / early run at 15:2x).

---

## 2. M2 — independent verification

### 2.1 Independent oracle and randomized candidate sets — PASS

`test_01_independent_oracle_matches_randomized_candidate_sets`: 120 generated originals
(`return value + (delta)` under an ADD-only +1 defect) and shuffled candidate subsets
(1–8 candidates, including constants, SUB, ADD, equal-length duplicates). The production
`minimize_counterexample` and the independent oracle agreed on status, minimized source,
expected, actual, and signature for all 120; every reduced source was shorter than the
original. The oracle implements the documented contract independently (own
`oracle_signature`, own `min`/`sorted` selection, own replay).

### 2.2 Original signature recomputation — PASS

`test_02_original_signature_recomputed_from_values`: for `(48,49)`, `(49,48)`, `(7,-7)`,
`(-3,3)`, `(True,False)`, `(1,True)`, `("a","b")`, `(None,0)`, `(1,1.0)`, the stored
`FailureEvidence.failure_signature` equals an independent re-derivation (int delta or the
`VALUE_MISMATCH` tuple). A no-failure pair (`0,0` and `5,5`) raises `ValueError` from
`make_failure_evidence`; evidence is frozen (`FrozenInstanceError` on assignment). The
signature is recomputed from values at evidence-construction time, not stored stale.

### 2.3 Forged original signature — FAIL (F-M2-1)

`test_03_AC_forged_original_signature_rejected`: the original `41 + (7)` has expected 48,
actual 49, signature `["INT_RESULT_MISMATCH", 1]`. Forging the evidence signature to
`["INT_RESULT_MISMATCH", 999]` and supplying a candidate that reproduces 999
(`return 1047`, expected 48) makes the production minimizer return
`REDUCED` with `minimized_failure = {input_program: "return 1047", expected_result: 48,
actual_result: 1047, failure_signature: [..., 999]}`. That counterexample does **not**
reproduce the original failure (delta 1, not 999). Root cause: `minimize_counterexample`
trusts the caller-supplied `failure_signature` and never re-derives it from
`expected_result`/`actual_result`; only candidates are checked against it. The real campaign
always builds evidence with `make_failure_evidence`, so this requires a caller-supplied forged
evidence object; it is an API-level robustness gap, not a demonstrated campaign exploit.

### 2.4 Same-delta different-opcode rejection and ADD construct retention — PASS (with a documented caveat)

With an **ADD-only** defect (the real decoded MXBC is executed with ADD returning
`left + right + 1`):

* `test_04`: original `41 + (7)` (expected 48, actual 49, delta 1). A SUB candidate
  `return 50-1` (expected 49; under the ADD-only defect it computes 49, i.e. no failure) is
  rejected when alone (`NO_REDUCTION`). With an ADD candidate `return 0 + (7)` (expected 7,
  actual 8, delta 1) present, the minimizer selects the ADD source, not the SUB source.
* `test_05`: the minimized source contains `+`, is shorter than the original, and replays to
  the same signature (`INT_RESULT_MISMATCH`, 1).
* `test_07`: clean real VM computes `41 + (7) = 48`; the ADD-defective execution of the same
  real artifact computes 49; minimization retains the ADD construct.

**Documented caveat (G-M2-1):** with a **global** +1 defect, a SUB candidate carrying the same
numeric delta is accepted (`test_06`). The minimizer has no opcode/construct awareness; it
accepts any smaller candidate that reproduces the stored signature. ADD-specific retention
therefore holds only when the defect is ADD-specific (so a different-opcode candidate does not
reproduce). The existing repo test
`test_property_campaign_is_reproducible_and_can_minimize_a_failure` injects a **global** +1 and
asserts minimization to `return 7` (ADD dropped); it passes but does not demonstrate ADD-specific
retention. This is a test-coverage gap, not an implementation failure of the ADD-specific case.

### 2.5 Minimized source/expected/actual assertions — PASS

`test_08`: for a `REDUCED` result, `minimized_failure.input_program` equals the selected
candidate source, `expected_result` equals the candidate oracle expectation,
`actual_result` equals a fresh evaluation, `failure_signature` equals the original signature,
the source is shorter, `original_failure` is the frozen original (including seed and
`GENERATOR_VERSION`), `reproducible` is true, and re-running the minimizer is stable.

### 2.6 Real campaign failure branch and clean campaign — PASS

`test_09_real_campaign_failure_branch_with_add_defect`: patched
`mx.v08_property_campaign._compile_and_run` to compile through the real v0.8 entry and execute
the real decoded MXBC with an ADD-only +1 defect (not a stub result). `run_campaign(count=200)`
produced **200/200 failures**. Every failure record:
`failure_evidence.minimization_status == "REDUCED"`; the minimized source contains `+`, is
shorter than the original, has signature `["INT_RESULT_MISMATCH", 1]`, and
`actual_result - expected_result == 1`; the in-memory records match the written JSONL artifact
(line count, statuses, and minimized ADD sources). `test_10_clean_campaign_has_no_failures`:
unpatched `run_campaign(count=200)` produced 0 failures, all `minimized_counterexample` and
`failure_evidence` null, all determinism flags true.

### 2.7 Controlled parse/runtime/semantic errors — FAIL (F-M2-2)

`test_11/12/13` and `test_22`: with the real `_evaluate_candidate`, short candidates that are
syntactically invalid (`fn main() -> Int { return }`), raise a runtime error
(`fn main() -> Int { return 1 / 0 }`), or carry a v0.6 semantic/type error
(`fn main() -> Int { return true }`) cause `minimize_counterexample` to **escape** with
`mx.parser_v2.ParseError`, `mx.runtime_mxbc_v2.MXBCV2RuntimeError: Division by zero`, and
`mx.typecheck_v2.TypeCheckError: Return: expected Int, got Bool`, respectively. The minimizer
catches only `SemanticIdentityError`; the v0.6 backend raises `SemanticCoreV06Error` (with
`ParseError`/`TypeCheckError` as `__cause__`) and the VM raises `MXBCV2RuntimeError`, neither
of which is caught. The campaign's own generated candidates are valid arithmetic, so this does
not affect the real campaign path (§2.6), but the minimizer API does not isolate arbitrary
evaluator failures as its docstring/robustness might imply.

---

## 3. M5 — independent verification

### 3.1 Fully consistent alternate MXBC with stale `artifact_digest` — PASS

`test_14`: a fully valid alternate build (`x + 2`, same shape) has its MXBC swapped into the
original core while the original `artifact_digest` is retained. The early digest gate rejects
with `SemanticIdentityError("MXBC artifact digest mismatch")` before decoding/acceptance.
`test_15`: swapping in the alternate MXBC and updating `artifact_digest` to the alternate's
real digest, but leaving the original source-map/CFG pair, is rejected (observed:
`verified CFG differs from decoded MXBC`).

### 3.2 Forged self-consistent core — FAIL (F-M5-1, high)

`test_16_AC_forged_self_consistent_core_model_tamper_rejected`: starting from the core for
`return 41 + (7)`, the `IntLiteral` node carrying 41 is changed to 42 in `semantic_model`;
`semantic_digest` and `typed_ir.semantic_digest`/`typed_ir_digest` are recomputed; `mxbc`,
`artifact_digest`, `source_map`, `provenance`, and `verified_cfg` are left as the original.
`verify_provenance_chain_v08` **accepts** it and returns a chain digest, while the emitted MXBC
still computes 48 (41 + 7), not 49 (42 + 7). The verifier checks internal digest consistency
and source-map/CFG binding but does not re-derive the MXBC from the semantic model or
cross-check node semantics against instructions/source-map entries. This is the concrete
"forged self-consistent core" acceptance gap: an in-memory forger with build access who updates
two digests can splice a mismatched model. Rejection would require an external anchor or
re-derivation that the current API does not perform.

### 3.3 `build.identity` preservation/verification — PARTIAL (F-M5-2)

`test_19` (preservation and independent binding) PASSES: `build.identity` equals a fresh
`analyze_identity_v08` (canonical bytes, semantic/provenance digests); the canonical record's
`semantic_model` equals `core.semantic_model`; `identity.call_edges` equals the CALL targets
derived from the decoded MXBC; and `identity.identities`, `semantic_digest`, and
`provenance_digest` recompute independently under the documented canonical envelope + SHA-256
scheme (including domain-separated `ATOM.ID.V1.*` identities and CallEdge records).

`test_17_AC_build_identity_swap_rejected` FAILS on the branch tip: replacing `build.identity`
with a fresh identity for a different source (`return 1 + 2`) on a build for
`return 41 + (7)` is **accepted** (chain digest returned). `verify_provenance_chain_v08` reads
only `core_build` and does not bind or verify `build.identity`; the chain record does not
include it. The shared working tree adds `_verify_identity_binding` and populates
`identity.artifact_digest`/`source_map_digest` (uncommitted), which is the right direction but
is not in the branch tip.

`test_18_GAP_legitimate_build_of_different_source_is_accepted` documents the inherent absence
of an external anchor: a fully consistent build of a different source is accepted. That is not
by itself a forgery (it is a valid build of different source), but it shows the gate is
integrity/consistency, not authenticity.

### 3.4 Source-map/CFG binding — PASS

`test_20`: mutating a source-map entry's `opcode` (to SUB), `block_id` (99),
`instruction_index` (99), `function_index` (99), duplicating an `mxbc_instruction_index`,
reversing the entry order, adding a duplicate entry, and dropping the last entry are all
rejected with `SemanticIdentityError`. This covers opcode binding, block/instruction indices,
function indices, duplicate provenance, order, and cardinality (the existing tests cover
`node_id`/span tampering; mine covers the binding fields the existing tests miss).

### 3.5 Error contract / malformed inputs — PASS for type, FAIL for documented accuracy

`test_21`: 22 malformed-build cases (`core_build=None`, `build=None`, object without
`core_build`, `mxbc` as bytearray/str/None, digest None/int/63-char/uppercase/non-hex,
`typed_ir` None/list, `semantic_model` None/list, `functions` None, `provenance` None,
`source_map` None/[], `verified_cfg` None, `verification` wrong) all raise the declared
`SemanticIdentityError` — no leaked `TypeError`/`AttributeError`/`KeyError`.

`test_22_AC_docstring_error_contract_accuracy` ERRORS on all three sources: the module docstring
and `compile_source_v08` docstring say every rejection raises `SemanticIdentityError`, but
parse/semantic/type errors raise `SemanticCoreV06Error` (caused by `ParseError` /
`TypeCheckError`). This is **F-M5-3** (documentation/contract accuracy), not a rejection
failure: the errors are still controlled, just not the documented type.

### 3.6 CLI — PASS

`test_24`: valid example with `--json` exits 0 and reports `verification: MXBC_V2_VERIFIED` and
an `ATOM.SEMANTIC.V1:` digest; a simple `--run` file exits 0 and prints `vm_output: 42`; a
recursive source exits 1 with `rejected by the v0.8 entry point` and no traceback; a missing
file exits 2 with `source file not found`. The CLI uses `compile_source_v08` /
`execute_source_v08` (the shipped v0.8 path).

### 3.7 Post-emission defense-in-depth — behavior PASS, documentation FAIL (F-M5-4)

`test_25`: patching the v0.6 emitter to return a tampered MXBC (stale digest) makes
`compile_source_v08` raise `SemanticIdentityError` after the emitter ran, and the recorded order
is exactly `["emit", "verify"]`; a clean build also has order `["emit", "verify"]` and returns a
build. This proves the gate is post-emission defense-in-depth (it cannot prevent the v0.6
backend from emitting bytes; it rejects forged/tampered emitted artifacts and returns no build
on failure). `test_23_AC_docstring_post_emission_defense_in_depth_documented` FAILS because
neither the module nor `compile_source_v08` docstring mentions the post-emission order, the
"cannot prevent emission" limitation, or that a build is returned only after the gate. The
implementation behavior is correct; the documentation is incomplete/misleading.

`test_26`: chain digest is deterministic; 7 single-link tamper classes (MXBC byte flip,
artifact-digest flip, semantic model truncated without a digest update, typed-IR digest flip,
provenance dropped, source-map digest flip, `verified_cfg=None`) are all rejected.

---

## 4. Findings summary

| ID | Area | Severity | Observed on branch tip `0f8480e` | Reproduction |
|---|---|---|---|---|
| F-M5-1 | M5 forged self-consistent core | **High** | Forged `IntLiteral 41->42` with recomputed semantic/typed-IR digests is accepted; artifact still computes 48 | `test_16` |
| F-M2-1 | M2 forged original signature | Medium | Forged signature delta 999 accepted; minimized `return 1047` does not reproduce the original delta-1 failure | `test_03` |
| F-M5-2 | M5 `build.identity` not bound/verified | Medium/High | Swapping `build.identity` for a different source is accepted | `test_17` |
| F-M2-2 | M2 controlled errors escape | Medium | Parse/runtime/semantic candidate errors escape; only `SemanticIdentityError` is caught | `test_11/12/13` |
| F-M5-3 | M5 docstring error contract | Low/Medium | Docstring says `SemanticIdentityError` for every rejection; semantic/type/parse errors raise `SemanticCoreV06Error` | `test_22` |
| F-M5-4 | M5 post-emission documentation | Low | Docstrings omit the post-emission order/limitation/"build only after gate" | `test_23` |
| G-M2-1 | M2 no opcode/construct awareness | Documented | Global +1 defect accepts a same-delta SUB candidate; ADD retention requires an ADD-specific defect | `test_06` |
| G-M5-1 | M5 no external anchor | Inherent limitation | A consistent build of a different source is accepted | `test_18` |

**Test-coverage notes (not implementation failures):**
* The existing M2 campaign test injects a global +1 and expects `return 7` (ADD dropped); it
  passes but does not demonstrate ADD-specific retention. Recommend an ADD-only-defect variant.
* The existing M5 tests cover alternate stale digest and `node_id`/span tampering, but not the
  forged model with recomputed digests, `build.identity` swap, or source-map opcode/index
  tampering; my suite adds those (they fail on the branch tip, pass on the working tree's new
  15-test adversarial file at its snapshot).

---

## 5. Working tree / concurrent uncommitted changes (not the review target)

At 09:36–09:44 UTC on 2026-12-11, the shared working tree had **uncommitted modifications by
other actors** (not authored by me) to:

* `mx/semantic_identity_v08.py` (adds `_verify_identity_binding`, `require_stored_digest`,
  identity artifact/source-map binding, `SemanticCoreV06Error` -> `SemanticIdentityError`
  wrapping, post-emission docstring) — sha256 `ccd79d550288509ffbbbf7fd1ea3e894be0830e9c6211d4484126b67e798cccc`
* `mx/v08_property_campaign.py` (recomputed forged-original signature rejection with `ValueError`,
  rejection reasons, expanded minimizer) — sha256 `f9c1a9b1bed59810a859003a1ce373407c42299cbb44aaaf5a5470f8ed4c93ba`
* `tools/atomc_v08.py` — sha256 `5cd7ad98e3b1c50705af0f21f325a4172e08a1258403f5d92b8ad9775cb5e571`
* `tests/test_semantic_identity_v08.py`, `tests/test_provenance_chain_v08.py` (modified)
* new `tests/test_m2_m5_corrective_adversarial.py` (15 tests: C1 forged signature / forged
  candidate expected / same-delta different opcode / no failure; C2 `41+(7)` ADD minimization and
  real campaign failure branch; C3 alternate stale digest, build-identity mismatch, forged
  self-consistent core, stale identity/artifact pair; error/CLI contracts)

Snapshot results at that moment (not committed, not the branch tip):

* New 15-test adversarial file: `Ran 15 tests / OK`, 10.567s, exit 0.
* Focused M2/M5 files: `Ran 48 tests / OK`, 121.191s, exit 0.
* Full suite: `Ran 779 tests / FAILED (errors=1)`, 61.762s, exit 1 —
  `tests/test_semantic_identity_v08.py` line 374 `IndentationError: unexpected indent`
  (mid-edit), so the working tree was not green/commit-ready at the snapshot.
* My pre-refactor adversarial suite against that WIP: `Ran 26 tests / FAILED (failures=6,
  errors=2)`, mostly API drift (the new minimizer raises `ValueError: forged failure signature...
  does not match expected/actual` instead of returning `NO_REDUCTION`; stricter candidate
  filtering; the new `require_stored_digest`/second verify changes the emitted order assertion).
  This is expected mid-refactor and is **not** a verdict on the WIP.

The working tree is a moving target. If the WIP fixes are the intended deliverable, they must be
committed as a whole (including the broken test file) and re-run with the full suite and this
adversarial suite; I did not commit, push, or verify them as a complete change set.

---

## 6. Residual limitations and non-claims

1. **Automated agentic review, not human expert review.** I am one of four concurrent subagents
   with a disjoint scope. I do not claim to be a human expert, to be independent of the other
   agents' work, or to replace human QA sign-off. The implementation authors' conclusions were
   not relied upon; the checks above are my own executions/counterexamples.
2. **Review target is the committed branch tip `0f8480e`.** The dirty working tree WIP was not
   verified as a whole and is not the deliverable unless committed and re-reviewed.
3. **No external anchor (G-M5-1).** `verify_provenance_chain_v08` proves internal consistency
   and digests, not authenticity against an expected source/artifact. A fully consistent build
   of a different source is accepted. Forging F-M5-1 requires in-memory access to the build
   object and recomputation of two digests; it is not a remote/external attack without build
   access.
4. **F-M2-1 requires a caller-supplied forged `FailureEvidence`.** The campaign itself builds
   evidence via `make_failure_evidence`, so the demonstrated campaign path is not forged; the
   gap is in the minimizer API's trust model.
5. **F-M2-2 does not affect the real campaign's candidate set.** The campaign generates valid
   arithmetic; the clean 200-case run has 0 failures and the ADD-defective 200-case run
   minimizes every failure to an ADD-retaining source. The gap is API robustness for invalid
   candidates.
6. **Timings are local Windows-host timings, not CI timings.** I did not re-run GitHub Actions
   or query `gh`; the existing reports cite Run #552 at SHA `93e924d...`, which is older than
   the branch tip `0f8480e`. This review is local, from the committed tree.
7. **No claim that the corrective diff modified protected refs.** Verified: `main` unchanged at
   `7f2d789...`; no production branch/tag; frozen contract blob `c01268d4...` unchanged in HEAD
   and the working tree; `git diff main..HEAD -- <contract>` empty. The corrective diff touches
   source/tests/docs/reports but not the frozen contract or `main`.
8. **The existing reports' CI evidence is not re-executed here.** This report is based on local
   execution of the committed tree; CI run #552/SHA `93e924d` is not the branch tip and was not
   re-run.

---

## 7. Evidence artifacts

* `evidence/test_adversarial_review.py` — independent 26-check adversarial suite (M2 oracle,
  forged signature, ADD-specific retention/real campaign failure branch, controlled errors,
  alternate stale digest, forged self-consistent core, identity swap/preservation, source-map
  binding, malformed inputs, docstring/CLI, post-emission order, chain tamper).
* `evidence/logs/head_full.log` — full 767-test `OK` run on the pristine HEAD snapshot.
* `evidence/logs/focused_head.log` — combined M2/M5 file run, 28/28 `OK`.
* `evidence/logs/adversarial_head.log` — 26-check run: 4 failures, 6 errors (the findings).
* `evidence/logs/worktree_full_779_import_error.log` — dirty-tree full suite, 779 collected,
  1 import error (mid-edit test file).
* `evidence/logs/wt_new_adv.log` — dirty-tree new 15-test adversarial file, 15/15 `OK`.
* `evidence/logs/wt_focused.log` — dirty-tree focused M2/M5, 48/48 `OK`.
* `evidence/logs/adversarial_worktree2.log` — my pre-refactor suite against the dirty WIP
  (API drift; not a verdict).

**Recommended next actions (for the owner, not performed by me):**
1. Fix F-M5-1 by re-deriving/binding the MXBC to the semantic model (or adding an external
   anchor) before accepting a build; do not rely on digest recomputation alone.
2. Fix F-M5-2 by binding `build.identity` (canonical model, domains, call edges, and populated
   artifact/source-map digests) into `verify_provenance_chain_v08`.
3. Fix F-M2-1 by re-deriving/validating the original signature from `expected_result`/
   `actual_result` before minimization.
4. Fix F-M2-2 by catching the declared v0.6 error type (`SemanticCoreV06Error`) and controlled
   runtime errors as non-reproducing candidates, or document the narrower contract.
5. Correct F-M5-3/F-M5-4 docstrings to state the actual error type and the post-emission
   order/limitation.
6. Add an ADD-only-defect campaign test (the current global +1 test drops ADD) and M5 tests for
   forged model/recomputed digests, identity swap, and source-map opcode/index tampering.
7. Commit the dirty-tree WIP as a whole (fixing the `test_semantic_identity_v08.py` indentation
   error), then run the full suite and the 26-check adversarial suite on the committed SHA.