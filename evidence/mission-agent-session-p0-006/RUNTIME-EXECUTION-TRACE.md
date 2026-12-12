# Runtime Execution Trace

These values are asserted by passing P0-006 runtime tests. Each call is a separate compiler/runtime invocation; returned token integers are explicitly passed by the test caller to the next invocation.

- Init: token = 1,000,000,000,000,000.
- Inspect + authorize: sequence=1, state=0, action=101, authorization=1, result=0 (PENDING).
- While pending, another step returns -5.
- Caller supplies result=1: sequence=1, state=1, action=101, authorization=1, result=1.
- Resume with Advance + deny: sequence=2, state=1, action=202, authorization=0, result=0.
- Resume after denial with Advance + authorize: sequence=3, state=1, action=202, authorization=1, result=0.
- Caller supplies result=2: sequence=3, state=1, action=202, authorization=1, result=2.

An unsupported command returns the exact previous session integer and status 0. An authorization value outside 0/1 returns -2. A reported action failure does not advance logical state.

The test caller supplies the result code; this demonstrates the result-receipt protocol, not a real external action execution.
