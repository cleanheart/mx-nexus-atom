# MX-ATOM Review 002 — Finding Register

| ID | PR | Severity | Status | Finding | Gate |
|---|---:|---|---|---|---|
| PR4-F01 | 4 | HIGH | VERIFIED | CI run tested merge SHA, not current PR head; branch 12 behind Main | Exact-head CI + update |
| PR4-F02 | 4 | LOW | VERIFIED | Exact-byte digest only establishes byte identity, not source authenticity | No code gate; preserve claim boundary |
| PR5-F01 | 5 | HIGH | DISPUTED | Linear IR verifier lacks stack/local type-flow verification; forged IR candidate not executed | Reproduce + fix + negative test |
| PR5-F02 | 5 | LOW | VERIFIED | v0.1 is SUM_EVEN-only Python bootstrap, not native backend | Correctly documented |
| PR5-F03 | 5 | LOW | VERIFIED | Four language frontends remain design-only | Do not claim implemented |
| PR5-F04 | 5 | MEDIUM | NOT_VERIFIED | INT64_MIN source literal may be unrepresentable | Boundary test + define rule |
| PR6-F01 | 6 | HIGH | VERIFIED | CFG verifier revision lacks complete nested record shape checks | Use hardened #7 verifier + adversarial tests |
| PR6-F02 | 6 | LOW | VERIFIED | if/else parser/typechecker/lowering coherent in declared subset | No immediate code gate |
| PR6-F03 | 6 | HIGH | VERIFIED | PR #6 depends on PR #5 branch | Ordered integration only |
| PR7-F01 | 7 | HIGH | VERIFIED | CFG verifier does not enforce operand stack maximum | Add guard + 1,024/1,025 tests |
| PR7-F02 | 7 | LOW | VERIFIED | Structural CFG fail-closed validation improved | Preserve |
| PR7-F03 | 7 | HIGH | VERIFIED | PR #7 depends on #5 and #6 | Ordered integration only |
| PR11-F01 | 11 | CRITICAL | VERIFIED | PR #11 wire format conflicts with Main frozen MXBC v2 contract | Owner-level contract resolution |
| PR11-F02 | 11 | MEDIUM | VERIFIED | Decoder accepts empty DEBUG section but encoder omits it | Reject empty DEBUG or define canonical rule |
| PR11-F03 | 11 | MEDIUM | NOT_VERIFIED | Full resource boundary and differential test matrix absent | Add required tests |
| PR11-F04 | 11 | MEDIUM | VERIFIED | DEBUG iterable materialized before maximum enforced | Bound iteration before allocation |

Status meanings: VERIFIED = evidence directly confirms the finding; DISPUTED = source indicates a risk but an executable reproducer is still required; NOT_VERIFIED = acceptance evidence is absent, not a proven defect.
