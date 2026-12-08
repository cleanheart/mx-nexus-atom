# P0-006 Test Results

Dedicated test module: `tests/test_agent_session_p006.py`.

Coverage includes initialization, Inspect and Advance classification, pending-action blocking, success/failure result handling, state transitions, caller-carried resume across separate runtime invocations, authorization denial, explicit invalid-input status and exact token preservation, invalid authorization, invalid session, sequence bounds/exhaustion, deterministic repeated execution, full source-to-MXBC-to-runtime, signed-64-bit boundary, runtime overflow, and P0-005 regression.

The first runs exposed one test expectation mismatch: the MXBC runtime raises `MXBCV2RuntimeError`, not the lower-level `RuntimeV2Error`. The test was corrected to assert the actual public MXBC runtime exception. The final exact-SHA suite result is pending and must supersede this interim note.
