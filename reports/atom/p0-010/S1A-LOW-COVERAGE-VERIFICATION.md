# P0-010 S1A coverage — corrected-fixture evidence reconciliation

**Corrected fixture: verified locally and independently reviewed. GitHub Actions: BLOCKED pending an authorized CI ref.** The earlier REJECT applies to `bf5398cef62afceb3ce15c997df811edd4f7dbff`, not this corrected revision. Historical report retained verbatim below.

**Exact tested revision:** `f2bab985144a1b68fb45a9c3d545399201400b6c`  
**Branch at preflight:** `test/atom-s1a-parser-coverage`, matched exact revision.  
**Correction parent:** `fcb329eb150ba88a9379e616ef18633aba2284f9`. [Correction-only comparison](https://github.com/cleanheart/mx-nexus-atom/compare/fcb329eb150ba88a9379e616ef18633aba2284f9...f2bab985144a1b68fb45a9c3d545399201400b6c) is one commit changing only `tests/test_for_loop_p010.py`, +3/−3. Against the S1A parser base `6cec568c534fc29d1d63b684010b93094a08d271`, the branch contains the test additions and historical evidence report only. Accepted parser source is unchanged.

## Exact-SHA local results

GitHub pinned-tree export: **120** fixture/source/test blobs matched by Git blob SHA-1 and byte count against the exact tree. Tested fixture blob: `d3db5a18c538af5e3e800e83224c1d3028f9b6e7`. No temporary newline corrections or substitutions beyond fetching that exact blob. CPython 3.12.16, Linux 6.18.64 x86_64, `PYTHONHASHSEED=0`, `PYTHONDONTWRITEBYTECODE=1`; execution 2026-12-08 13:32 UTC.

| Independent command | Actual | SHA-256 of raw output |
|---|---|---|
| `python3 -m unittest tests.test_for_loop_p010 -v` | **25/25 OK**, exit 0 | `4ee097a4af0e45108d2b72fb7060826f40db09ba9effca97287bdca373195c9f` |
| `python3 -m unittest discover -s tests -v` | **479/479 OK**, exit 0 | `5b93fe50bcc725d1910ade6b9a28fa52b942dd9b186f79c8d90073649dd9cab6` |

These test counts overlap. Raw logs, environment, exact SHA, exit statuses and manifest are preserved in the separately delivered `S1A-f2bab985-RAW-EVIDENCE.zip`. No GitHub Actions PASS is claimed from this local run.

## Independent fixture and assertion review

An independent read-only reviewer compared the pinned fixture against its parent. At [lines 269, 279 and 300](https://github.com/cleanheart/mx-nexus-atom/blob/f2bab985144a1b68fb45a9c3d545399201400b6c/tests/test_for_loop_p010.py#L262-L312), only newline spelling changes: actual LF/CRLF for header test source, actual LF position search, and actual LF between declarations for the quoted call-comma case. No expected exception or assertion was weakened. The four delimiter positions × two line endings still assert the complete half-open UTF-8 byte range plus start/end line and column. All seven grammar-level negatives still assert ParseError. The prior fixture LexError block is resolved on the revised SHA.

## Exact-SHA GitHub CI path

No push, workflow_dispatch or pull_request run was found for the tested SHA at reconciliation. The [pinned compiler workflow](https://github.com/cleanheart/mx-nexus-atom/blob/f2bab985144a1b68fb45a9c3d545399201400b6c/.github/workflows/atom-compiler-ci.yml) listens to pushes on `mission/**` or `mirror/**`, not `test/**`. It declares workflow_dispatch on the tested ref, but this workflow file is absent from the default branch `main`. [GitHub's manual-dispatch requirements](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow) require the workflow on the default branch. No Main change is needed or proposed.

**Proposed path, pending separate approval for a CI-only ref:** an authorized maintainer can create a dedicated, non-protected `mission/ci-s1a-coverage-f2bab98` ref at the correction's parent `fcb329eb150ba88a9379e616ef18633aba2284f9`, then fast-forward only that ref to `f2bab985144a1b68fb45a9c3d545399201400b6c` with a normal authenticated push (no force, no file edits, no PR). Inspected the exact commit's workflow push filters: only the compiler workflow matched this candidate ref, not release/deploy workflows. Wait for that push-triggered workflow and verify run head SHA, job checkout, final revision and full/focused results match `f2bab985144a1b68fb45a9c3d545399201400b6c`. Do not dispatch or substitute the later report commit. **No CI ref was created and no run was claimed here.**

---

# P0-010 S1A LOW coverage follow-up verification

**Result: REJECT the exact test-only coverage commit as written (fixture defect, not a parser regression).** This does not reverse the separate S1A implementation review or confer Owner acceptance.

- Branch: `test/atom-s1a-parser-coverage`
- Tested commit: `bf5398cef62afceb3ce15c997df811edd4f7dbff`; branch matched at preflight.
- Base and merge base: `6cec568c534fc29d1d63b684010b93094a08d271`
- [Exact diff](https://github.com/cleanheart/mx-nexus-atom/compare/6cec568c534fc29d1d63b684010b93094a08d271...bf5398cef62afceb3ce15c997df811edd4f7dbff): only `tests/test_for_loop_p010.py`, +52/−0, one commit. It adds four delimiter positions × two line endings, start/end UTF-8 offsets, line/column checks, and seven grammar negatives.

## Independent execution

Git blob-verified source and test export from the exact pinned base, with only the exact coverage test blob substituted; Linux x86_64, CPython 3.12.16, `PYTHONHASHSEED=0`.

| Command | Exact tested result |
|---|---|
| `python3 -m unittest tests.test_for_loop_p010 -v` | **FAIL**: 25 unittest cases, nine subtest errors |
| `python3 -m unittest discover -s tests -v` | **FAIL**: 479 unittest cases, the same nine subtest errors; no other errors/failures |

**MEDIUM: incorrect line-break fixtures.** At [lines 269 and 279](https://github.com/cleanheart/mx-nexus-atom/blob/bf5398cef62afceb3ce15c997df811edd4f7dbff/tests/test_for_loop_p010.py#L269-L295), the Python literals use doubled backslashes for LF and CRLF in both the join and line-start search. The generated ATOM source receives literal backslashes rather than line endings. At [lines 297–301](https://github.com/cleanheart/mx-nexus-atom/blob/bf5398cef62afceb3ce15c997df811edd4f7dbff/tests/test_for_loop_p010.py#L297-L301), the multi-function comma fixture has the same problem. The unchanged lexer reports `Unexpected character '\\'` before the expected `ParseError`. This explains eight span subtest errors plus one call-comma error. The tests did not reach the desired parser path in those cases.

**Controlled local diagnostic:** in a disposable copy, corrected only those line-break literals and left expected errors, spans, all fixture grammar and all assertions unchanged. Focused suite became **25/25 OK**. This supports a test-fixture diagnosis; it is not a PASS for the GitHub commit. No test or product file was changed on the remote branch by this verification. Recommended next step: a separate fixture-only correction under Owner authorization, then verify the corrected SHA.

## GitHub Actions

No push, manual-dispatch, or PR runs found for the exact tested SHA. The existing compiler workflow accepts manual dispatch but its push filters omit `test/**`. The connected tool has no dispatch operation, and the cloud GitHub browser was signed out and returned a 404 for this private workflow. Therefore **GitHub Actions for this SHA was not run or confirmed**. The earlier #236 tests the base and is not substituted. This verification commit adds documentation only and does not alter historical commits, S1A implementation, or Main.
