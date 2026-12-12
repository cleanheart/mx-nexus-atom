# P0-011 | Independent QA
**Mission:** MX-ATOM-P0-011-LANGUAGE-PROTOTYPE-001 · **Base:** `373275f5153abac907ae693b6709670be1fdae8a` · **Tested prototype commit:** `d23f5eb3d23894bb1a45165dbf78ae6acb0f2d9b` · **Branch:** `research/atom-p0-011-language-prototype-001`.

Independent QA owned `tests/oracle.py` and `tests/test_acceptance.py`, ran the finalized suite 17/17, and separately inspected loop targets, convergence and cleanup. Source-tree oracle computes values and loop visits without calling the binder, CFG or symbolic runtime. The acceptance suite compares actual runtime counts/values as well as target roles, cleanup, and error categories/spans. It shares syntax/AST only. An initial integration run exposed a mismatch in the test's expected semantic diagnostic exception class: the final tests assert actual `FrontendError` codes, keeping syntax distinct; no failure suppressed. No authorized-scope blocker found.

Limits: handcrafted graphs in the tests are not a public/adversarial ingestion interface; symbol execution and oracle do not certify binary, admission/resource behavior, or complete language coverage. QA-06 and MXBC20-ENTRY-NONZERO remain separate and untouched.
