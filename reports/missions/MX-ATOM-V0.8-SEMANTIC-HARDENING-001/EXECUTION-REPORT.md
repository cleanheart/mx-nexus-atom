# MX-ATOM-V0.8-SEMANTIC-HARDENING-001 — Execution Report

**Status:** Implementation and exact-head CI verified; bounded acceptance gaps remain.  
**Branch:** `mission/atom-v0-8-semantic-hardening-001`  
**Preparation base at branch creation:** `d0e061808b79a0e02e79210cee5a8b6fd1db9378`  
**Current implementation revision covered by this report:** `3f28ad06a8386c0f17ed708fcf4867c3fc4c310d`

## 1. Implemented capability

### Semantic identity and canonical serialization
- `mx/semantic_identity_v08.py` defines versioned canonical serialization and domain-separated SHA-256 identities for Program, Function, ASTNode, Binding, Scope, Type and CallEdge.
- Semantic identity and source-provenance digest are separate.
- Canonical serialization rejects invalid/noncanonical values and is tested across alpha-renaming, whitespace/comment changes, multilingual fixtures and multiple PYTHONHASHSEED settings.

### Recursion and call-graph safety
- `mx/graph_hardening_v08.py` implements iterative strongly connected components (SCC) analysis with vertex/edge limits.
- Direct and indirect recursion are rejected before backend artifact generation through `analyze_identity_v08` and `compile_source_v08`.
- Tests exercise direct/indirect cycles, a 10,000-node acyclic graph and oversized-graph rejection.
- Semantic call edges are compared with verified CFG CALL edges and decoded MXBC CALL edges.
- Runtime recursion remains unsupported.

### Generated and metamorphic testing
- 1,000 deterministic bounded Int arithmetic programs; campaign seed `20261210`, generator `ATOM-PROP-V08-1`.
- VM output is compared against a direct arithmetic reference evaluator.
- The campaign is limited to the Int arithmetic expression subset; it is not arbitrary AST or full-language property testing.
- 500 deterministic single-block CFGProgram cases are checked, each paired with an invalid missing-target mutation.
- These are not 500 generated multi-block or join-heavy CFGs.

### Provenance integrity
- The V0.8 guard checks one-to-one ordered instruction/source-map records, opcode consistency, source-span bounds and nonempty AST node identity.
- Synthetic missing, reordered, shifted and tampered records are rejected.
- Semantic/CFG/decoded-MXBC call-edge parity is tested.
- **Remaining gap:** a complete adversarial end-to-end identity chain across every Source Span → AST Node → Semantic Entity → Typed IR → CFG → MXBC stage is not yet proven. Existing V0.6 provenance construction remains authoritative.

### ATOM-authored executable components
1. Existing V0.7 operator/function contract helpers remain preserved.
2. V0.8 binding contract validator is in the preparation branch and has its own exact-head CI evidence.
3. Typed-expression validator is compiled and executed using the existing compiler/VM.
4. CFG Block/Terminator Validator is implemented in `examples/self_hosting_v08/cfg_block_validator.atom`, compiled through `compile_source_v08`, and executed in the existing MXBC v2 VM. Its test checks deterministic bytecode and 11 positive/negative cases.

The CFG Block/Terminator Validator is a **local single-block contract validator**, not a graph-wide CFG verifier. The Python verifier remains authoritative.

### Native String boundary
- Six String boundary tests exercise the Python reference model: invalid UTF-8 classes, NFC concatenation, embedded NUL, byte/scalar length distinction, borrowed-owner retention and immutable builder snapshots.
- No native String runtime, String type ID, opcode, ABI or MXBC v2 section was implemented.

## 2. CI evidence — each run proves only its tested SHA

| Run | Tested SHA | Result |
|---|---|---:|
| #504 | `6541ef7a3563a5b575080b24c2d95da958112e85` | 731/731 |
| #505 | `29c78d3ab053820a62c18092bd5eff30f7144fdd` | 737/737 |
| #506 | `044a673d59bfe67501eab0f022acaea74d644510` | 737/737 |
| #507 | `323764198f15faecccfb8aac23cc0074049d16c2` | 739/739 |
| #508 | `60298f71fe89648f5df483680925e5f87d0d2bcf` | 739/739 |
| #511 | `e94233a5754a357fc8c85cfa1a2e843df619d3d6` | 740/740 |
| #512 | `37451f2543b2e035fbdfdde305317f367e45811a` | 740/740 |
| #513 | `3f28ad06a8386c0f17ed708fcf4867c3fc4c310d` | 740/740 |

All listed runs completed SUCCESS. Run #513 is the exact-head evidence for the implementation/documentation revision identified at the top of this report. Its compiler job ID is `148979359238`; the job log records the full repository test suite and the CFG Block/Terminator Validator test as passing.

Run #504 generated the deterministic property evidence artifact:
- Artifact ID: `16374452677`
- Size: 22,569 bytes
- SHA-256: `8dd78d1a4550d6f7dd7ce45048ab2849c9c26bb39fa788b85dbf699f7e7de838`
- Retention through 2027-01-09

The artifact records 1,000 generated cases. All passing cases have a null minimized-counterexample field; an actual failing-case minimization workflow has not been demonstrated.

## 3. Corrected integration and report status

An earlier implementation tested SCC independently but did not enforce it through the V0.8 semantic-analysis entry point. This integration gap was corrected in `323764198f15faecccfb8aac23cc0074049d16c2`. Run #507 tested that exact SHA and passed 739 tests. The V0.8 compiler entry now rejects recursive source call graphs before the V0.6 backend emits an artifact.

The CFG Block/Terminator Validator was subsequently added and tested. Runs #511–#513 establish the code/test, report-revision and final README-revision evidence respectively. The report no longer describes the CFG validator as design-only or SCC as standalone-only.

## 4. Acceptance gaps and limitations

- Full adversarial Source Span → AST Node → Semantic Entity → Typed IR → CFG → MXBC identity-chain verification remains outstanding.
- Generated CFG campaign is single-block; multi-block, join-heavy generated CFG coverage remains outstanding.
- The local ATOM CFG Block/Terminator Validator does not replace graph-wide Python CFG verification.
- Native String runtime and ABI do not exist; only Python reference-model boundaries are tested.
- Python remains the authoritative compiler bootstrap; this is not full self-hosting.
- Runtime recursion, break/continue, floats, I/O and host capabilities remain outside the current supported scope.
- The 1,000-case arithmetic campaign does not prove arbitrary-language semantic preservation.

## 5. Compatibility and promotion boundary

No change was made to the V0.1 compiler/VM or frozen MXBC v2 binary contract. No Main/Production change, release, deployment or production promotion is included. PR #35 targets only `mission/atom-v0-8-prep-001`. Any future String runtime or binary-format change requires a separate compatibility proposal and explicit Owner approval.

**Final assessment:** V0.8 semantic identity, bounded arithmetic property testing, compiler-entry SCC recursion rejection, call-edge parity checks and the fifth bounded ATOM-authored CFG Block/Terminator component are implemented and covered by the exact-head CI evidence listed above. The full provenance chain, multi-block CFG generation and native String runtime remain open work; therefore this is not a claim that all V0.8 acceptance criteria or full self-hosting are complete.
