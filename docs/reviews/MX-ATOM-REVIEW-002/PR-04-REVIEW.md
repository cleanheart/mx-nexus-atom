# PR #4 Independent Review — Regression, Architecture & Compatibility

Mission: MX-ATOM-REVIEW-002  
PR: https://github.com/cleanheart/mx-nexus-atom/pull/4  
Head: `eec4c7f043fb7e08432b94029f7766fde83cf3da`  
Base branch: `main`; current Main at review: `7f2d7894e438123684e755031c279aa95191b69a`  
Changed files: 4; additions: 237; deletions: 0. PR remains Open, Unmerged.

## Scope inspected
- `.github/workflows/exact-quote-regression.yml`
- `docs/architecture/native-language-roadmap.md`
- `docs/architecture/qarina-evidence-architecture.md`
- `tests/test_exact_quote_bytes.py`
- Referenced implementation: `mx/arabic_evidence.py`

## Findings

### PR4-F01 — CI evidence is not for the current PR head
- Severity: HIGH (acceptance/evidence gate)
- Status: VERIFIED
- Location: `.github/workflows/exact-quote-regression.yml`, lines 1–53; evidence-writing step records `GITHUB_SHA`.
- Test: `tests/test_exact_quote_bytes.py`, lines 10–66.
- CI: Run [46490741048](https://github.com/cleanheart/mx-nexus-atom/actions/runs/46490741048), job `exact-quote`, Success; 13/13 tests passed.
- Exact tested SHA recorded in job log: `c3fd3e6c913e32666522af3aa58edf134bb6be1f`.
- Current PR head SHA: `eec4c7f043fb7e08432b94029f7766fde83cf3da`.
- Assessment: tested SHA != current head SHA. The run is a pull_request merge-ref run, not exact-head evidence under the owner’s rule. The PR branch is also 12 commits behind current Main and 5 commits ahead; rebase/update and exact-head CI are required.

### PR4-F02 — Exact-byte digest behavior is correctly scoped, not proof of source authenticity
- Severity: LOW
- Status: VERIFIED
- Location: `mx/arabic_evidence.py`, `verify_quote_bytes`, lines 147–153; `tests/test_exact_quote_bytes.py`, lines 10–66.
- Specification: `docs/architecture/qarina-evidence-architecture.md`, §1 and §4.
- Test evidence: 13/13 exact-byte cases passed in Run 46490741048, but on the mismatched SHA above.
- Assessment: function compares exact bytes with the declared SHA-256 and rejects wrong input types/digest mismatch. The architecture correctly states that a digest establishes byte identity only, not attribution, authenticity, scholarly reliability, or truth. No source-authenticity claim should be inferred from this test.

## Architecture assessment
The Qarina document is explicitly marked proposed/not implemented/not scholarly certified. Its separation of source artifacts, passages, lexemes, claims, evidence, review, and decision records is coherent as a design baseline. It explicitly prohibits AI consensus from becoming truth and preserves unresolved ambiguity. The native-language roadmap correctly calls the existing implementation narrow and avoids claiming a general-purpose language.

## Compatibility and integration
PR #4 is independent of PRs #5–#7 and #11. Its branch diverges from current Main (5 ahead, 12 behind; merge base `0be53a7af9f91d3c9344f72c638b3a0fd391a68a`). No runtime/compiler compatibility regression is introduced by this PR’s four added files.

## Decision
**READY_AFTER_CORRECTION**

Required before merge: update/rebase on current Main, run the exact-quote workflow on the exact resulting head SHA, and preserve the SHA/test record. No source-code correction is presently identified. Do not use Run 46490741048 as current-head acceptance evidence.
