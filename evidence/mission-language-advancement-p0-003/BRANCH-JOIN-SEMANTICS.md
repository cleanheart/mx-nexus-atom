# Branch-Join Local Lifetime Semantics

## ATOM Must-Initialized Join (MIJ) rule
For a block B with reachable predecessors P:

`IN_stack(B)` must be identical on every incoming edge.

`IN_init(B) = intersection(OUT_init(P) for P in predecessors(B))`.

A slot is definitely initialized at B only if every reachable incoming path leaves it initialized.

## Transfer
- STORE_LOCAL(s): add s to the initialized set.
- KILL_LOCAL(s): remove s from the initialized set.
- LOAD_LOCAL(s): require s in the initialized set; otherwise reject.
- Other typed operations preserve local initialization state.

## Loop rule
The entry state is fixed from parameters. Back-edge outputs are merged with the current block input using intersection. The worklist repeats until no input state changes. Because local initialization sets can only lose bits at joins and the graph is finite, the analysis reaches a fixed point.

## Meaning
This is an ATOM-specific contract and implementation of conventional forward must-dataflow analysis, not a claim that the underlying intersection algorithm is newly invented.
