# P0-008 Test Results

## Dedicated tests (6)
1. Parameter-derived Int local reassignment, source-to-MXBC encode/decode-to-VM, expected 12 — PASS.
2. Reassignment in both if/else arms, expected 20 and 30 — PASS.
3. Bool local reassignment, expected true — PASS.
4. Unknown assignment target rejected — PASS.
5. Assignment type mismatch rejected — PASS.
6. Assignment cannot implicitly create or shadow a local — PASS.

## Full suite
Run #197 / 47988231162; tested SHA 7fdabfeab01c41f49eef887938c7c5ccbc8993a8; Job 147213885349; SUCCESS; 448 tests; raw log: "Ran 448 tests in 2.420s" then "OK".
Run #198 / 47988278340; tested branch head SHA 7fdabfeab01c41f49eef887938c7c5ccbc8993a8; Job 147213992451; SUCCESS; 448 tests; raw log: "Ran 448 tests in 2.224s" then "OK".

Both CI runs are separate and independently report the full suite. Grouped test commands overlap and are not additive. All six P0-008 test methods are visible in Run #197 raw log with "ok".

- Run #197: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47988231162
- Run #198: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47988278340
