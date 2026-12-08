# P0-005 Test Results

New test module: `tests/test_agent_kernel_p005.py`.

All 13 P0-005 tests passed in the full repository run. Coverage: initialization, input classification, distinct decisions, state transition across invocations, invalid input rejection, deterministic repeat execution and compilation, complete source-to-MXBC-to-runtime execution, invalid-token diagnostics, malformed syntax, missing delimiter/EOF, semantic scope diagnostic, Unicode byte offsets, and LF/CRLF/CR parser span mapping.

Full repository suite: 398 tests run, all passed. Failures: 0. Errors: 0. Skips: 0. The dedicated workflow groups also passed; group totals overlap the full suite and must not be summed.
