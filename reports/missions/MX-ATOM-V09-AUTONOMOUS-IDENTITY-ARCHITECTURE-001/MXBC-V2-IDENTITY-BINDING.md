# MXBC v2.0 Identity Binding — Compatibility Note

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation snapshot SHA: c830944361066c5048ea856b7dfb733843e60581

## Frozen wire contract preserved

No change was made to:
- 24-byte MXBC v2.0 header
- section IDs, ordering or payload layouts
- Function record field widths/order
- numeric Function ID allocation rule
- CALL opcode or its numeric target operand
- DEBUG record shape or semantics
- INTEGRITY digest coverage
- v1/v2 decoder separation

The v2.0 contract requires Function IDs to equal source declaration order and records to be serialized in that order. This remains authoritative.

## Identity binding model

Source Function Identity is stable across source declaration permutations. The compiler creates a backend symbol of the form $atom$fn$v1$<identity digest>. The existing Function name field stores this backend symbol. The encoder still assigns numeric IDs by source order. CALL instructions continue to encode numeric IDs.

A versioned .mxid.json sidecar binds:
- source stable ID and AST Function Node ID
- source qualified name and ABI signature
- backend symbol
- artifact-local numeric Function ID
- exact source SHA-256
- exact MXBC SHA-256
- call occurrence ledger and unique identity-level graph edges
- entry Function Identity

Decoder-side verification resolves numeric CALL IDs to decoded Function Records, obtains the stable ID from the backend symbol, and validates the complete mapping against source and manifest.

## Compatibility consequences

Existing v0.6/v0.8 compiler paths and MXBC v2.0 format remain unchanged. v0.9 compiled Function names are now opaque identity-derived backend symbols, so diagnostic tools must use the verified manifest for source names. This is a v0.9 compiler-output presentation change, not a binary layout change.

A raw backend Function Record reorder that violates source declaration order is rejected. Recompiling a source declaration permutation is accepted and preserves stable identities while changing local numeric Function IDs.

No v2.0 contract edit or v2.1/v3 format proposal is included. Any future self-contained identity table requires a separately versioned contract and Owner approval.
