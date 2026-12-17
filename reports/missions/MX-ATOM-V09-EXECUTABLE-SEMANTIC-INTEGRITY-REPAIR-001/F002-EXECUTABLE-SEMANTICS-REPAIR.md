# F-002 Executable Semantic Integrity Repair

Mission: MX-ATOM-V09-EXECUTABLE-SEMANTIC-INTEGRITY-REPAIR-001  
Repository: cleanheart/mx-nexus-atom  
Working branch: mission/atom-v0-9-adversarial-graph-invariants-001  
Repair implementation: `mx/identity_binding_v09.py`  
Manifest schema: `ATOM.MXBC.IDENTITY-BINDING`, version 2  
MXBC wire contract: v2.0 unchanged

## 1. Root cause reproduced

The pre-repair verifier authenticated the manifest's unkeyed digest and the artifact digest, then checked function identity, ABI, CALL occurrences and CALL targets. It did not compare the complete decoded executable body with an expected executable representation reconstructed from Source. An attacker able to change both the artifact and manifest could recompute both hashes.

Pre-repair characterization was run by GitHub Actions Push run 48950028778 against source commit `cf90772d456ab326c29e76f32de63f5aedd77be5`. The first attempt ended with a test-harness assertion failure for the extra-local case because the test incorrectly required a changed VM result. Importantly, the verifier-acceptance assertion had already passed; that artifact changed the local layout while retaining VM output 101. The other five cases also passed their verifier-acceptance assertions. The logs preserve the actual changed outputs for the five value-changing cases.

## 2. Forgery matrix

| Scenario | Pre-repair verifier | Pre-repair original → forged VM | Repaired verifier |
|---|---|---:|---|
| Function body constant 101 → 102 | ACCEPTED after rehash | 101 → 102 | REJECTED before VM |
| CALL argument 101 → 102 | ACCEPTED after rehash | 102 → 103 | REJECTED before VM |
| Different-length body (1 → 200 + 1) | ACCEPTED after rehash | 1 → 201 | REJECTED before VM |
| Entry function body 101 → 102 | ACCEPTED after rehash | 101 → 102 | REJECTED before VM |
| Extra unused local slot | ACCEPTED after rehash | 101 → 101 | REJECTED before VM |
| Branch comparison constant -4 → 0 | ACCEPTED after rehash | 1 → 2 | REJECTED before VM |

Forged artifact SHA-256 values are printed in the exact-SHA CI log under `F002_REPAIR_REJECTED`. The test deliberately does not pass the forged artifact to the VM after the repaired verifier rejects it. The pre-repair CI log contains the actual VM execution results.

## 3. Repair architecture

The verifier now constructs two separate canonical executable representations:

1. Expected representation: parse and type-check the supplied Source, rewrite declared functions and call references to stable backend symbols, then lower the Source AST to a verified CFG.
2. Actual representation: decode the supplied MXBC v2 binary and reconstruct its CFG from the actual binary records.

Both are canonicalized by Stable Function Identity, not Function array position. The representation includes:

- Program version and trusted entry Function Identity.
- Function Identity and ABI: parameter types, return type and complete local type layout.
- Entry BasicBlock and every BasicBlock ID.
- Every instruction in execution order, with exact opcode and operand.
- Every terminator, including RETURN, JUMP and BRANCH operands.
- CALL target Stable Function Identity and argument count.
- Complete block ordering and control-flow topology.

The canonical executable digest is stored as `executable_semantics_sha256` in manifest version 2. This digest is not treated as a trust anchor: the verifier independently rebuilds the expected representation from Source and compares the actual decoded representation directly. Rehashing the manifest cannot make different executable semantics equal.

Debug source spans remain provenance/debug metadata and are excluded from executable semantics. They cannot change runtime behavior. The MXBC v2.0 binary wire layout and its frozen numeric Function ID rule are unchanged.

## 4. Trusted build context

The verifier accepts the expected language and entry function as explicit verification context. The manifest cannot choose a different entry point and then authenticate itself by rehashing. The compiler passes its selected language and entry to the verifier. Callers verifying an artifact produced with non-default settings must pass those same trusted settings explicitly.

## 5. Exact-SHA test evidence

- Pre-repair reproduction commit: `cf90772d456ab326c29e76f32de63f5aedd77be5`.
- Pre-repair Push run: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48950028778
- Pre-repair reproduction artifact: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48950028778/artifacts/16606561040
- Repaired six-case test suite: `tests/test_v09_f002_forgery_reproduction.py`.
- Corrected focused-suite expectation: the wrong CALL target is now rejected by the earlier complete executable-semantics comparison, so its expected diagnostic was updated from the later CALL-multiset check.
- Successful exact-head CI and final artifact SHA are recorded in the mission evidence report after the final CI run completes.

## 6. Remaining limitations

This repair closes the six reproduced artifact-forgery paths in the tested v0.9 subset. Expected Source CFG generation currently reuses the production CFG lowering implementation. The decoded-binary reconstruction is independent of encoding and binary record parsing, but this is not a wholly independent second compiler. A separate AST interpreter / independently specified lowering oracle is still needed to rule out common-mode lowering defects across all language constructs.

The verifier's sidecar digest is unkeyed. It proves deterministic linkage and detects accidental or inconsistent mutation; it does not prove who built or approved the artifact. Trusted authenticity is F-005 and remains separate.
