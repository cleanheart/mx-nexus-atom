# P0-005 Agent Architecture

The first ATOM-native agent is a deterministic, bounded decision kernel, not an LLM or conversational model.

Source: `examples/mx_agent_kernel_p005.atom`. Entry function: `agent_step(state: Int, input: Int) -> Int`.

Pipeline: source parser and AST -> semantic/type validation -> typed CFG -> canonical MXBC v2.0 encoder -> strict decoder/verifier -> MXBC runtime.

The kernel separates classification, action selection, state transition, and status generation into ATOM functions. The host interface supplies two Int values. The kernel returns one Int with documented field encoding because the current language has no records or strings.
