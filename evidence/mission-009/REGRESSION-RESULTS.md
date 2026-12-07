# Mission 009 — Regression Results

**Exact tested source/test SHA:** `0918cc71ff0f8410f4d71aeeb005e50dbf7d2954`  
**GitHub Actions:** [Run 47814362868](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47814362868) — SUCCESS  
**Runner:** Ubuntu hosted runner, CPython 3.11.18

| Suite | Result |
|---|---:|
| Full repository | 422 PASS |
| Linear IR Type Safety | 31 PASS |
| CFG verifier/runtime | 22 PASS |
| MXBC v2 round-trip/runtime | 38 PASS |
| MXBC v2 adversarial decoder/CFG | 7 PASS |
| MXBC v1 regression | 13 PASS |
| Execution v2 regression | 11 PASS |

Mission 008 baseline was 396 tests. Mission 009 increased the full suite to 422; no baseline tests were removed to reach the count.

The workflow ran the full suite, each focused suite, and all five executable demonstrations. No tests were skipped in the successful run. Earlier failed runs remain in GitHub Actions history; the final successful run is the evidence of completion.
