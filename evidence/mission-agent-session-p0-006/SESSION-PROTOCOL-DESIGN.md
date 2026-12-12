# Native Agent Session Protocol v1 — Design

The protocol uses only the currently implemented ATOM v0.2 subset: Int parameters/returns, function calls, local bindings, conditional branches, comparisons, and checked integer arithmetic. No grammar, type, opcode, MXBC, or runtime extension is introduced.

A session is a caller-carried signed-64-bit integer token. It is not an in-process heap object, database record, file, or runtime-owned persistent memory. A caller resumes by passing the returned token into a later independent invocation.

The protocol has two phases:
1. `session_step(session, input, authorization)` classifies input and records a proposed action plus authorization decision. An authorized action is PENDING and blocks another step until a result is supplied.
2. `record_action_result(session, result)` accepts a caller/adapter-supplied result code. A reported success advances logical state; a reported failure preserves it. The function only records the supplied result. It does not execute an external action.

Command codes: 1=Inspect, 2=Advance. Action codes: 101=Inspect, 202=Advance, 900=Reject (reserved for explicit rejection representation). Authorization: 0=denied, 1=authorized. Result: 0=not received, 1=reported success, 2=reported failure.

Negative return values are protocol errors: -1 invalid session, -2 invalid authorization/result, -3 sequence exhausted, -4 logical state exhausted, -5 pending action or invalid result transition. `session_step_status` returns 1 for processable input, 0 for unsupported input, or the applicable negative protocol error. Unsupported input returns the exact original session token from `session_step`.

This is deterministic, caller-owned session continuity. It does not generate unique session IDs, store history, authenticate the caller, or prove that an external adapter actually ran.
