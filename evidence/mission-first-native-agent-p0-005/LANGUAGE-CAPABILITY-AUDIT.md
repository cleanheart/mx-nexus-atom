# P0-005 Language Capability Audit

Inspected v0.2 lexer/parser AST, type checker, CFG compiler, MXBC v2.0 encoder/strict decoder, and runtime.

Supported and used: Int, Bool, function declarations/calls, typed parameters/returns, local bindings, arithmetic, equality/comparison, if/else, typed CFG, MXBC v2.0, bounded runtime execution.

Not available in the inspected source subset: strings, collection types, loops, user-defined record types, native persistent state, I/O/console output. No language extension is introduced in this mission. Input reception is through the runtime's existing typed entry-argument interface. Observable output is the returned integer plus runtime trace/instruction count.
