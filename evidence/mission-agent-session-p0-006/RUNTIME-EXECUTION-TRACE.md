# Runtime Execution Trace

Expected values asserted by the dedicated test module; final exact-SHA CI is pending at the time this document is authored.

- Init: token = 1,000,000,000,000,000.
- Inspect + authorize: sequence=1, state=0, action=101, authorization=1, result=0 (PENDING).
- While pending, another step returns -5.
- Caller supplies result=1: sequence=1, state=1, action=101, authorization=1, result=1.
- Resume with Advance + deny: sequence=2, state=1, action=202, authorization=0, result=0.
- Resume after denial with Advance + authorize: sequence=3, state=1, action=202, authorization=1, result=0.
- Caller supplies result=2: sequence=3, state=1, action=202, authorization=1, result=2.

The test caller passes each returned integer to a separately compiled/runtime-invoked entry point, demonstrating caller-carried resume. A supplied result code is not proof of external action execution.
