# P0-003 Implementation

## Source changes
- `mx/control_flow_v2.py`: replaced acyclic topological-only state propagation with reachable-CFG worklist fixed-point analysis.
- Abstract incoming state now tracks exact operand-stack types and definitely initialized local slots.
- Join merges require exact stack agreement and intersect initialized-local sets.
- Local LOAD/KILL checks run after convergence.
- Cycle rejection was removed from the CFG verifier; unreachable blocks remain rejected.

## Regression additions
- Both branch predecessors initialize a local: accept.
- One predecessor kills a local: reject a join LOAD.
- STORE after the join restores usability: accept.
- Nested joins: accept when every path initializes.
- Loop back-edge: converge and accept when lifetime is restored.
- Loop back-edge cannot make an uninitialized exit appear safe: reject.
- Source-to-MXBC end-to-end branch program and invalid Bool-condition diagnostic tests added.

## Constraints
No MXBC v2 opcode, section, field width, encoding, or frozen contract change.
