# P0-004 Independent Review

Status: PENDING.

No independent reviewer submission or independent Agent A/B/C/D execution is available in this run. The implementation author's own inspection and CI results are not represented as independent review.

Review should cover:
- P0-003 branch-join fixed-point dataflow and verifier compatibility.
- P0-004 parser span correctness, especially UTF-8 byte offsets and exclusive end positions.
- Lexical scope isolation across nested and sibling branches.
- KILL_LOCAL placement on normal exits and absence of post-RETURN instructions.
- Adversarial malformed source and diagnostic stability.
