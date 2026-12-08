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
