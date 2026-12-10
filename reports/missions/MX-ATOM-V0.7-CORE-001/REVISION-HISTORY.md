# V0.7 Execution Report Revision History

- Initial report revision: records V0.7 implementation scope, Gate A–D evidence, ATOM component, String Python reference model, historical CI failures and successful run attribution.
- Implementation baseline: branch `mission/atom-v0-7-core-001`, based on V0.6 revision `493866f1b975e3cd7db5a6f2fba001e25aa48354`.
- Implementation/test revision: Run #490 / ID `48484484032`, tested SHA `3dd585b5c6c5cf5c9c350e9aaac4995545dcb0a1`, SUCCESS, 719/719.
- Initial execution-report revision: Run #491 / ID `48484689139`, tested SHA `3ca5a9e7ba22dc7d26703112c70c75bc02b7f36e`, SUCCESS, 719/719.
- Prior evidence-attribution revision: Run #492 / ID `48484846582`, tested SHA `2f3b8c161d2dc3d4ff7fdba676feaf6eaed53860`, SUCCESS, 719/719.
- **Pre-correction V0.7 branch HEAD:** Run #493 / ID `48485030123`, tested SHA `f48bfebcc295100fbfa635a8fcb00d5bd8e92220`, SUCCESS, full suite 719/719, 0 failed, 0 skipped. Job `compiler` / ID `148941678251`; complete log: `python -m unittest discover -s tests -v`, `Ran 719 tests in 4.362s`, `OK`; runner summary records the same SHA.
- **Current mission correction:** Adds Run #493 as the final pre-correction V0.7 Exact-Head evidence and records its full job-log proof. The new documentation commit is a distinct SHA and needs its own Exact-Head CI. Do not attribute Run #493 to that new commit.
