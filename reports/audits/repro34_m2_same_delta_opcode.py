"""Reproduce the #34 M2 cause-blind minimizer at fc25c9db.

Run from the PR #34 head worktree:
    PYTHONPATH=. python reports/audits/repro34_m2_same_delta_opcode.py

Expected: STATUS: REDUCED; minimized input 'fn main() -> Int { return 41-7 }',
actual 33, signature ['INT_RESULT_MISMATCH', -1].
This is historical: #36 rejects the same candidate with
different_construct_identity.
"""
from mx.v08_property_campaign import (
    make_failure_evidence, minimize_counterexample, _compile_and_run,
    _failure_signature,
)

original = "fn main() -> Int { return 41 + (7) }"
candidate = "fn main() -> Int { return 41-7 }"
for label, source in [("original", original), ("candidate", candidate)]:
    build, actual = _compile_and_run(source)
    print(label, "actual=", actual, "len=", len(source))

evidence = make_failure_evidence(original, 48, 47, seed=1)
print("ORIG SIG:", evidence.failure_signature)
print("CAND SIG:", _failure_signature(34, 33))
print("MIN:", minimize_counterexample(evidence, [(candidate, 34)])["status"])
