# MX-ATOM V0.8 — M2 Final Gap Repair

**Verdict: PASS**  
**Initial audited HEAD:** `ff5a616d36278c9cb2404a6373eb36cfba1086f3`  
**Tested code/test SHA:** `d8f3942ccc905e68a7b9a194c8e637a17bc105ba`  
**PR:** #36 — Open / Draft / Unmerged

## Defects found during this re-verification

The initial M2 closure did not directly test Oracle Function Call and Loop execution. Inspection of `mx/v08_property_campaign.py` found two concrete defects:

1. `independent_expected()` used `isinstance(node, Call)`, but `Call` was absent from the `mx.ast_v2` import list. Evaluating a function-call expression therefore reached an undefined symbol.
2. Nested `execute_block()` modified the outer `loops` counter using `loops += 1`, but did not declare `nonlocal loops`. While/For execution therefore failed when incrementing the counter.

## Repairs

File: `mx/v08_property_campaign.py`

- Imported `Call` from `mx.ast_v2`.
- Declared `nonlocal loops` in `execute_block()`, so nested While/For executions share the bounded counter.
- Preserved the independent interpreter design: v0.2 parser + Python evaluator; it does not call the v0.8 compiler, typed IR, CFG builder or MXBC VM.
- Preserved original-source replay as mandatory in minimization. The legacy `verify_original=False` argument cannot bypass replay.
- Oracle expected values, evaluator actual values and source-derived construct identity are recomputed; caller-supplied claims are not trusted.

## Direct Oracle tests

File: `tests/test_m2_m5_corrective_adversarial.py`

The new `IndependentOracleFunctionAndLoopTests` class contains 15 direct tests:

| Test area | Direct evidence |
|---|---|
| Arithmetic | Arithmetic precedence returns the expected value |
| Function Call | Valid call and multiple nested calls execute |
| Invalid Call | Wrong argument count and wrong argument type reject |
| Recursion | Recursive calls reject at the configured depth limit |
| While | Correct loop result; invalid condition rejects; loop limit rejects |
| For | Correct loop result; invalid condition rejects; loop limit rejects |
| Nested loops | Nested For loops execute with shared bounded accounting |
| Malformed source | Parser failure becomes controlled `CampaignOracleError` |
| Oracle/evaluator mismatch | Minimization rejects a non-reproducible evaluator result |

All 15 tests call `independent_expected()` or the real minimizer replay path directly. They are not CFG compilation substitutes.

## Exact commands and CI results

Both GitHub Actions events executed the workflow on exact SHA `d8f3942ccc905e68a7b9a194c8e637a17bc105ba`.

- `python -m unittest discover -s tests -v` — **831 tests, OK**.
- `python -m unittest tests.test_semantic_identity_v08 tests.test_m2_m5_corrective_adversarial.M2MinimizerRejectionTests tests.test_m2_m5_corrective_adversarial.M2CampaignFailureBranchTests tests.test_m2_m5_corrective_adversarial.IndependentOracleFunctionAndLoopTests -v` — **52 tests, OK**.
- `python -m unittest tests.test_provenance_chain_v08 -v` — **26 tests, OK**.
- `python -m unittest tests.test_m2_m5_corrective_adversarial -v` — **41 tests, OK**.

**Push:** run 600 / ID `48795310296` / job `150018776486` — SUCCESS.  
**Pull request:** run 601 / ID `48795319341` / job `150018806374` — SUCCESS.

The two CI job logs list all 15 direct Oracle tests as `ok`. Full suite and focused test commands completed with `OK`; no failed or skipped test was used to claim PASS.

## M2 conclusion

**M2: PASS on tested SHA `d8f3942...`.** The missing Call symbol and loop-counter scope defect are repaired. Function Call, While, For, nested loops, invalid inputs, limits and replay mismatch now have direct test evidence.

Local execution in the ChatGPT runtime was unavailable; the reported execution evidence is from the two exact-SHA GitHub Actions runs above.
