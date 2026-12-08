# P0-005 Test Results

New test module: `tests/test_agent_kernel_p005.py`.

The first exact-SHA run included 11 P0-005 tests, all passed. Two additional diagnostic-span regression tests have since been added; final test count and results are pending the current branch head's exact-SHA CI.

Coverage: initialization, input classification, distinct decisions, state transition across invocations, invalid input rejection, deterministic repeat execution and compilation, complete source-to-MXBC-to-runtime execution, invalid-token diagnostics, malformed syntax, missing delimiter/EOF, semantic scope diagnostic, Unicode byte offsets, and LF/CRLF/CR parser span mapping.

First full repository run: 398 tests, all passed; failures 0, errors 0, skips 0. This count belongs to the earlier SHA and is not the final P0-005 count.
