# Agent Source Implementation

Source: `examples/mx_agent_session_p006.atom`
Tests: `tests/test_agent_session_p006.py`

Entry functions:
- `session_init`
- `session_step`
- `session_step_status`
- `record_action_result`

Helpers decode token fields, validate version/ranges/transitions, classify command integers, select action codes, pack the next token, and record caller-supplied result codes.

The implementation is source-level ATOM. It compiles through the current source compiler and MXBC v2.0 encoder; tests execute the resulting artifact using the strict MXBC decoder/verifier and VM. No unsupported language feature was added.
