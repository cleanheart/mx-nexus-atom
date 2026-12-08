# Session State Model

Session token layout:

`1,000,000,000,000,000 + sequence*1,000,000,000 + agent_state*10,000,000 + action*10,000 + authorization*1,000 + result`

| Field | Range | Meaning |
|---|---:|---|
| Version | exactly 1 | Protocol version marker (top-level token range 1e15 to less than 2e15) |
| Sequence | 0..999,999 | Count of valid recognized requests |
| Agent state | 0..99 | Logical state; changes only after a reported successful action result |
| Action | 0, 101, 202, 900 | None, Inspect, Advance, Reject |
| Authorization | 0..1 | Caller denied or authorized proposed action |
| Result | 0..2 | No result, reported success, reported failure |

Transition rules:
- New session starts at version 1, sequence 0, state 0, no action, no authorization, no result.
- Recognized input increments sequence and stores the proposed action and caller authorization.
- Unsupported input returns the exact previous token and status 0.
- Authorization denied records the proposed action and denial, increments sequence, but does not change logical state.
- Authorization granted records a pending action; another step is blocked until a result is supplied.
- Reported success increments logical state by one (maximum 99); reported failure leaves logical state unchanged.
- The action result call preserves sequence and records the result.
- Invalid token, invalid authorization/result, exhausted sequence/state, or illegal transition is rejected.

The session integer is the only state carrier. The caller must retain it and supply it on resume. No hidden runtime persistence exists.
