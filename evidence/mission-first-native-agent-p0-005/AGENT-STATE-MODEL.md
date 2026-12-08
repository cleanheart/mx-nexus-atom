# P0-005 Agent State Model

State is a non-negative integer supplied explicitly by the caller. The kernel does not claim persistent storage; the caller carries the returned state into the next invocation.

Input codes:
- 1: inspect intent
- 2: advance intent
- Any other integer: invalid intent

Transition rules:
- Valid intent 1 or 2: next_state = state + 1.
- Invalid intent: next_state = state.
- Action 101 for inspect, 202 for advance, 900 for rejection.
- Status 1 for accepted input, 0 for rejected input.

Packed result: next_state * 100000 + action_code * 100 + status_code. Decode status as value % 100, action as (value // 100) % 1000, and next_state as value // 100000. This representation is an explicit Int encoding, not a native record.
