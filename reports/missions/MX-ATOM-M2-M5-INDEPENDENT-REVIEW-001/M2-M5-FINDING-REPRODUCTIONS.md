# M2/M5 Finding Reproductions

**Frozen SHA:** `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`  
**Rule:** historical results at `f36cade8e078010df7430e39f9adb374a6dc00f0` are not current-head evidence. Re-run each script against a clean checkout of the frozen SHA.

## M5 digest-binding finding

Prior script: [repro_m5_identity_gap.py](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro_m5_identity_gap.py)

Command:
```bash
PYTHONPATH=. python reports/audits/repro_m5_identity_gap.py
```

Historical expected result at `f36cade8...`: original build accepted; semantic and provenance digest fields forged; outer chain digest recomputed; forged build also accepted. This is the confirmed prior finding.

At frozen HEAD, expected result: original build accepted; forged semantic digest rejected; forged provenance digest rejected; recomputed outer chain cannot bypass identity digest binding.

New regression suite:
```bash
python -m unittest tests.test_m5_identity_digest_binding -v
```
Exact-head CI evidence: 5 tests passed in job `150241267880` and job `150241241762`.

## M2 same-delta / different-opcode

Prior script: [repro34_m2_same_delta_opcode.py](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro34_m2_same_delta_opcode.py)

Run at frozen HEAD:
```bash
PYTHONPATH=. python reports/audits/repro34_m2_same_delta_opcode.py
python -m unittest tests.test_semantic_identity_v08 -v
python -m unittest tests.test_m2_m5_corrective_adversarial.M2MinimizerRejectionTests -v
```
Expected: same numeric delta but SUB construct cannot replace an ADD-specific failure; minimized result must retain source-derived ADD construct identity and independently replay the same failure.

## M5 cross-source substitution

Prior script: [repro34_m5_cross_source.py](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro34_m5_cross_source.py)

Run at frozen HEAD:
```bash
PYTHONPATH=. python reports/audits/repro34_m5_cross_source.py
python -m unittest tests.test_m2_m5_corrective_adversarial.M5ProvenanceAdversarialTests -v
```
Expected: source/core substitution is rejected after the verifier rebuilds source-derived semantic model, CFG, MXBC and source map. Reviewer must inspect that the test changes source and preserves the relevant attack preconditions, rather than relying on a trivial stale digest.

## Compiler provenance guard wiring

Prior script: [repro35_guard_not_wired.py](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro35_guard_not_wired.py)

Run at frozen HEAD:
```bash
PYTHONPATH=. python reports/audits/repro35_guard_not_wired.py
python -m unittest tests.test_semantic_identity_v08 -v
python -m unittest tests.test_provenance_chain_v08 -v
```
Review focus: explicit `validate_instruction_provenance` helper has no call site in compiler modules in a static search, while `compile_source_v08` invokes `verify_provenance_chain_v08` and source-map reconstruction occurs in the v0.6 backend. Determine whether this is complete by contract or leaves a required guard unwired. Do not assume either outcome.

## Malformed graph / identity inputs

Prior script: [repro35_graph.py](https://github.com/cleanheart/mx-nexus-atom/blob/mission/audit-pr-33-36-independent-20261211/reports/audits/repro35_graph.py)

Run at frozen HEAD:
```bash
PYTHONPATH=. python reports/audits/repro35_graph.py
python -m unittest tests.test_provenance_chain_v08 -v
python -m unittest tests.test_m5_identity_digest_binding -v
```
Expected: public entry points reject malformed graph/provenance/identity values with the declared domain error; no raw TypeError/AttributeError leaks.

## Review discipline

For every reproduction, record exact command/environment, exact output, reviewed SHA, whether historical failure reproduces, root cause, minimal correction and regression test. Adjacent CI PASS does not substitute for executing the specific reproduction.