# P0-004 Source Scope Design

## Language policy
No mutable assignment syntax or uninitialized declaration was added. Existing `let name: Type = expression` remains initialized-at-declaration and immutable in this subset.

## Scope model
- Function parameters are installed in the function's outer lexical environment and occupy the first local slots.
- The function body has its own declaration environment.
- Each `if` arm is checked in a fresh child environment copied from the parent.
- Nested arms receive another child environment.
- Declarations are visible only after declaration and only in the environment in which they were declared and its descendants.
- Child declarations do not flow to the parent or sibling arm.
- Sibling branches may independently declare the same identifier because their environments are disjoint.
- A child scope may read parent bindings; it cannot export its own bindings.

The existing grammar already makes every `if` arm a Block. This mission did not introduce a new standalone-block or mutable-assignment grammar production.

## Lowering
The CFG lowerer allocates a distinct local slot for each lexical declaration. On a normally completing block exit, it emits reverse-order `KILL_LOCAL` markers for that block's slots before the control-flow edge. A block terminated by RETURN receives no post-return cleanup instruction; the terminator ends the path and dead instructions are not emitted.

## Verifier contract
P0-003's must-initialized dataflow remains authoritative. Parameter slots start initialized. STORE_LOCAL initializes a slot; KILL_LOCAL removes its initialized fact. The source checker and CFG verifier therefore enforce complementary layers: lexical name visibility and path-sensitive runtime initialization.
