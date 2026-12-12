# P0-005 Source Implementation

Primary artifact: `examples/mx_agent_kernel_p005.atom`.

Functions: `classify_input`, `select_action`, `transition_state`, `status_code`, and entry `agent_step`.

The source makes decisions from the runtime-provided input; it does not merely return one hardcoded constant. Input 1 and input 2 choose different actions. Unknown input chooses rejection and preserves state. A caller can pass the returned next state to a subsequent invocation.

The complete source is compiled using `compile_source_mxbc_v2(..., entry="agent_step")`, decoded by `decode_mxbc_v2`, and executed using `run_mxbc_v2` in the P0-005 tests.
