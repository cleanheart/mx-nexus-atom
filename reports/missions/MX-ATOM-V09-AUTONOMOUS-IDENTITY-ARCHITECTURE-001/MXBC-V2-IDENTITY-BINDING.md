# MXBC v2.0 Identity Binding — Compatibility Note

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be

## Frozen wire contract preserved

No change was made to:
- 24-byte MXBC v2.0 header
- section IDs, ordering or payload layouts
- Function record field widths/order
- numeric Function ID allocation
- CALL opcode or numeric target operand
- DEBUG record shape or semantics
- integrity digest coverage
- v1/v2 decoder separation

The v2.0 contract requires Function IDs to equal source declaration order and records to be serialized in that order. This remains authoritative.

## Identity binding model

Source Function Identity is stable across source declaration permutations. The compiler creates a backend symbol of the form $atom$fn$v1$<identity digest>. The existing Function name field stores this backend symbol. The encoder still assigns numeric IDs by source order. CALL instructions continue to encode numeric IDs.

A versioned .mxid.json sidecar binds source stable ID, AST Function Node ID, source qualified name and ABI to backend symbol and artifact-local Function ID, along with exact source/MXBC hashes, entry identity, Call occurrences and unique identity-level graph edges.

Decoder-side verification resolves numeric CALL IDs to decoded Function Records, obtains stable identity from backend symbol, and validates the mapping against source and manifest.

## Compatibility consequences

Existing v0.6/v0.8 compiler paths and MXBC v2.0 format remain unchanged. v0.9 compiled Function names are opaque backend symbols, so diagnostic tools must use the verified manifest for source names. This is a v0.9 output presentation change, not a binary layout change.

A raw Function Record reorder that violates source declaration order is rejected. Recompiling a source declaration permutation is accepted and preserves stable identities while changing artifact-local numeric IDs.

No v2.0 contract edit or v2.1/v3 proposal is included. A future self-contained identity table requires a separately versioned contract and Owner approval.
