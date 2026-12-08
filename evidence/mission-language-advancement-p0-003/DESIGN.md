# P0-003 Design

## Scope
Implement forward definite-initialization analysis over the existing typed CFG without changing MXBC v2.0 wire format or opcode IDs.

## Graph model
For every function, derive:
- successor sets from JUMP, BRANCH and RETURN terminators;
- predecessor lists by reversing those edges;
- the reachable set from the entry block.

Unreachable blocks remain rejected and never contribute state.

## Abstract state
Each block input is:
- operand-stack type sequence;
- set of definitely initialized local slots.

The entry state marks parameter slots initialized and all other locals uninitialized.

## Join rule
Stack type sequences must match exactly. The initialized-local set is intersected across incoming reachable edges. A local is readable only if it is present in that intersection.

## Solver
A worklist propagates transfer results. When an incoming state becomes more restrictive, the successor is enqueued again. Back-edges therefore participate in fixed-point convergence. A second validation pass checks LOAD_LOCAL and KILL_LOCAL against the converged state, avoiding premature acceptance/rejection while predecessor states are incomplete.

## Limits
The source grammar currently has structured if/else but no loop or assignment statement. Loop convergence is therefore tested at the typed CFG/IR layer. Source diagnostics still lack exact source byte spans/line-column mapping; that remains open work.
