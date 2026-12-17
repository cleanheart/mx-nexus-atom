# Gemini Independent Review Package — F-002 Executable Semantic Integrity

Mission: MX-ATOM-V09-EXECUTABLE-SEMANTIC-INTEGRITY-REPAIR-001  
Repository: cleanheart/mx-nexus-atom  
Working branch: mission/atom-v0-9-adversarial-graph-invariants-001  
Exact tested code SHA: `b9177ef22375586f01ccb87f95fb539106f2f972`  
PR: #40 (Open, Draft, Unmerged)

## Review objective

Independently assess whether the F-002 repair prevents a modified MXBC v2 artifact from being accepted when Source is unchanged and unkeyed manifest and binary digests are recomputed. Do not assume correctness because CI passed. Attempt to falsify the implementation.

## Relevant implementation

- `mx/identity_binding_v09.py`: stable identity, manifest v2, canonical executable representation, source-to-decoded comparison, canonical decode/re-encode check, trusted entry/language context.
- `mx/semantic_identity_v09.py`: v0.9 public API.
- `mx/bytecode_v2.py`: frozen MXBC v2.0 encoder/decoder.
- `mx/control_flow_compiler_v2.py`: Source AST to verified CFG lowering.
- `mx/control_flow_v2.py`: CFG verifier.
- `mx/runtime_mxbc_v2.py`: actual bounded MXBC v2 VM.
- `tests/test_v09_f002_forgery_reproduction.py`: six rehashed forgery rejection cases.
- `tests/test_v09_identity_architecture.py`: identity, graph, entry substitution, canonical pool and decoded-call adversarial tests.

## Architecture

Expected semantics are generated from typed Source AST and lowered to CFG. Actual semantics are reconstructed by decoding the supplied MXBC v2 binary. Both representations are canonicalized using stable Function Identity and include function ABI/local layout, blocks, instructions, operands, terminators, control-flow targets, CALL target identity and program entry identity.

The MXBC v2.0 wire layout is unchanged. Numeric Function IDs remain artifact-local locators. The sidecar manifest is version 2 and binds source/artifact digests plus the executable semantics digest. The verifier compares expected and actual canonical semantics directly; it does not trust the manifest digest as proof of semantic equality.

## Required adversarial review

1. Determine whether any executable field is omitted from canonicalization.
2. Try body constant, opcode, operand, parameter/local layout, CALL argument/target, branch/jump target, terminator, entry, function-record and block-record mutations.
3. Recompute MXBC integrity and all unkeyed manifest digests after each mutation.
4. Try unused and referenced constant-pool mutations.
5. Try duplicate/missing/unknown function bindings and identity substitution.
6. Check decoder resource bounds and canonical re-encoding.
7. Check whether expected Source CFG and decoded CFG can share a common-mode bug.
8. Verify that a forged artifact is rejected before VM execution.
9. Assess whether entry and language are trusted external build inputs.
10. Evaluate F-005 signed-attestation proposal separately.

## Reproduced pre-repair findings

The prior verifier accepted all six rehashed scenarios:
- Body constant 101 → 102 (VM 101 → 102).
- CALL argument 101 → 102 (VM 102 → 103).
- Different-length function body (VM 1 → 201).
- Entry function body 101 → 102 (VM 101 → 102).
- Extra unused local slot (VM output remained 101 but executable layout changed).
- Control-flow constant -4 → 0 (VM 1 → 2).

## Repaired evidence

- Push CI: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48950856747
- PR CI: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48950860788
- Artifact: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48950856747/artifacts/16607290045
- Artifact ZIP SHA-256: `257b4e62e73668a70579a3f80cd8690dc379fd21ee847d8f2b439d925dd16d27`.
- Full regression: 832 passed.
- Focused v0.9 adversarial suite: 59 passed.
- F-002 six-case rejection suite: 6 passed.
- Additional unused constant-pool injection test passed.
- Real MXBC v2 VM output: 31.
- AST Call occurrences: 8; decoded CALL occurrences: 8; unique graph edges: 8.
- Binary SHA-256: `93ae950f66fa4a0990daa3392743401a369324a873e1485600793f2b28dff916`.

## Known limitations

- Expected Source CFG currently reuses production CFG lowering. Decoder reconstruction is independent, but a separate AST interpreter is not yet implemented. Assess common-mode risk.
- Independent oracle coverage is strong for stable identity, CALL graph/SCC reachability and six hand-specified fixture semantics, but not a full independent language semantics implementation.
- F-005 authenticity is DESIGNED / NOT IMPLEMENTED. No signing key, OIDC permission, secret or trusted public-key configuration was created.
- No Gemini review has been performed yet.

## Unresolved questions

- Is canonical executable representation complete for every currently supported opcode and CFG construct?
- Should typed executable IR be specified independently before backend lowering?
- Should semantic digest computation move to a separate verifier process/package?
- Which trusted attestation provider and trust-root policy should the Owner approve?
- Which additional mutation/property tests are required before F-002 is closed beyond this tested subset?

Reviewer: independently reproduce and cite source lines, tests and exact CI evidence. Return findings without being steered toward PASS.
