# V0.7 Execution Report Revision History

- Initial report revision: records V0.7 implementation scope, Gate A–D evidence, ATOM component, String Python reference model, historical CI failures and successful run attribution.
- Implementation baseline: branch `mission/atom-v0-7-core-001`, based on V0.6 revision `493866f1b975e3cd7db5a6f2fba001e25aa48354`.
- Implementation/test revision: Run #490 / ID `48484484032`, tested SHA `3dd585b5c6c5cf5c9c350e9aaac4995545dcb0a1`, SUCCESS, 719/719.
- Initial execution-report revision: Run #491 / ID `48484689139`, tested SHA `3ca5a9e7ba22dc7d26703112c70c75bc02b7f36e`, SUCCESS, 719/719.
- Prior evidence-attribution revision: Run #492 / ID `48484846582`, tested SHA `2f3b8c161d2dc3d4ff7fdba676feaf6eaed53860`, SUCCESS, 719/719.
- **Pre-correction V0.7 branch HEAD:** Run #493 / ID `48485030123`, tested SHA `f48bfebcc295100fbfa635a8fcb00d5bd8e92220`, SUCCESS, full suite 719/719, 0 failed, 0 skipped. Job `compiler` / ID `148941678251`; complete log: `python -m unittest discover -s tests -v`, `Ran 719 tests in 4.362s`, `OK`; runner summary records the same SHA.
- **Current mission correction:** Adds Run #493 as the final pre-correction V0.7 Exact-Head evidence and records its full job-log proof. The new documentation commit is a distinct SHA and needs its own Exact-Head CI. Do not attribute Run #493 to that new commit.

- **Intermediate documentation revision:** Run #494 / ID `48487748873`, tested SHA `8edaaa8d7f256b769f9975c839f7ce5457ad96e8`, SUCCESS, 719/719 (0 failed, 0 skipped); compiler job ID `148950790075`, full log records `Ran 719 tests in 6.967s`, `OK`. This is historical, not the final correction.
- **Documentation correction commit:** Run #495 / ID `48487926536`, tested SHA exactly `03577720d11786bdb8a5cc56ad83c23bbb2b4692`, SUCCESS, 719/719 (0 failed, 0 skipped); compiler job ID `148951357894`, full log records checkout of that exact SHA, `python -m unittest discover -s tests -v`, `Ran 719 tests in 5.998s`, `OK`, and CI summary commit SHA `03577720...`. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48487926536
- Run #493 remains the pre-correction report revision (SHA `f48bfebcc295100fbfa635a8fcb00d5bd8e92220`, 719/719); Run #494 is the intermediate report revision (SHA `8edaaa8d7f256b769f9975c839f7ce5457ad96e8`, 719/719); Run #495 verifies correction commit `03577720...`. No run is attributed to a different tested SHA.
- This attribution update creates a new documentation revision. Its own Exact-Head CI must pass before Final Documentation Verification is PASS.

- **Historical-attribution update verification:** Run #498 / ID `48490664777`, tested SHA exactly `52cad30f4950e26e31f10dc2e1dd886b0b00e74f`, SUCCESS, full suite 719/719 (0 failed, 0 skipped); compiler job ID `148960472291`, full log records `Ran 719 tests in 6.165s`, `OK`. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48490664777
- The present entry records Run #498 and therefore creates a new documentation commit. Exact-Head CI for that final documentation commit is required before Final Documentation Verification can be marked PASS.


- **Final attribution-report revision:** Run #503 / ID `48491529928`, exact tested SHA `ee18e472797e0a7abc00d0c437923153e0ece9d5`, SUCCESS, 719 passed, 0 failed, 0 skipped; compiler job ID `148963344483`; full log `Ran 719 tests in 4.838s`, `OK`; final CI revision record matches the SHA. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48491529928
- This entry records Run #503. The new documentation commit must receive its own Exact-Head CI; do not attribute Run #503 to the new commit.
