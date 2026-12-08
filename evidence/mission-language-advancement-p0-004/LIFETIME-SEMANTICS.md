# P0-004 Lexical Scope and Local Lifetime Semantics

1. Function parameters are initialized at function entry and visible throughout the function body.
2. A let declaration evaluates its initializer before introducing the new name.
3. A local is visible from its declaration point through the remainder of its lexical block and descendant blocks.
4. A nested block may use an enclosing local.
5. Exiting a block removes its declarations from the source-level environment.
6. Sibling branches have separate environments; one branch cannot read a name declared only in the other.
7. Every normally completing block emits KILL_LOCAL for its own slots in reverse declaration order.
8. A RETURN terminates its path. No cleanup or other instruction is emitted after RETURN.
9. The verifier checks that LOAD_LOCAL is definitely initialized on every incoming CFG path; source visibility alone does not grant initialization.
10. No mutable assignment or uninitialized declaration was added.

This is a source-language lexical-scope contract paired with the P0-003 path-sensitive CFG lifetime contract.
