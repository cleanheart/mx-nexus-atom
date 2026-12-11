# MX-ATOM V0.8 — Complete Source-to-MXBC Provenance Binding

**Mission ID:** MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001  
**Status:** PREPARED — NOT AUTHORIZED FOR IMPLEMENTATION  
**Priority:** P0 — semantic correctness and artifact provenance  
**Prepared from:** PR #36 final evidence-reconciliation HEAD `5a4753f2e8309f6721f7c69f3cbd476d8ea747a5`  
**Dependency:** PR #36 must receive Project Owner approval and be merged before this mission is rebased or integrated into the shared preparation line.  
**Mission branch:** `mission/atom-v08-source-to-mxbc-provenance-20261212`

## 1. Objective

Close the roadmap gap for a verifiable, end-to-end correspondence chain across the supported v0.8 executable subset:

`Original UTF-8 Source → Source Span → AST Node → Semantic Entity/Binding → Typed IR Instruction → Verified CFG Block/Instruction → MXBC v2 Instruction/DEBUG Record`.

The current v0.8 provenance-chain tests prove important post-emission consistency and reject several self-consistent forgeries. The roadmap still marks the complete Source Span-to-MXBC adversarial identity chain as Planned. The present compiler path is built on the v0.6 semantic backend; the v0.2 AST and v0.4 source-map facilities are not, by themselves, proof that every executable source node is bound through every later stage. This mission must establish the actual path and avoid claiming full coverage from disconnected component tests.

## 2. Baseline to inspect before implementation

Inspect, record exact file SHAs, and map call paths for:
- `mx/semantic_identity_v08.py`
- `mx/semantic_core_v06.py`
- `mx/ast_v2.py`, `mx/parser_v2.py`, `mx/typecheck_v2.py`
- `mx/ir_v2.py`, `mx/control_flow_v2.py`, `mx/bytecode_v2.py`
- `mx/source_map_v04.py`, `mx/diagnostics_v04.py`
- `tests/test_provenance_chain_v08.py`
- `tests/test_semantic_identity_v08.py`
- `tests/test_diagnostics_source_map_v04.py`
- `tests/test_control_flow_v2.py`, `tests/test_mxbc_v2_contract.py`
- `docs/roadmap/atom-self-hosting-v0.8-preparation.md`

Produce a stage-by-stage trace for at least one function call and one branch program, naming the actual producer, consumer, retained representation and verifier at each edge. Explicitly identify stages that are currently parallel, reconstructed, inferred or absent. No implementation begins until this map distinguishes real bindings from similarly named fields.

## 3. Bounded implementation scope

Implement only the smallest supported vertical slice needed to bind every executable node/instruction in the chosen v0.8 subset. Do not expand the language grammar, introduce new runtime capabilities, change MXBC v2 wire format/opcodes, or replace the authoritative backend.

Required behavior:
1. Give each executable AST node a deterministic, collision-checked identity tied to its original source span and owning function/scope.
2. Preserve exact original UTF-8 byte spans and character offsets through parsing and any source transformation; define half-open interval semantics and Unicode column semantics.
3. Bind each semantic entity, name resolution and call edge to the originating AST node identity.
4. Bind each emitted typed-IR instruction to one or more explicit originating AST node identities; reject missing, duplicate, dangling or impossible mappings.
5. Bind CFG instructions and terminators to the same typed-IR/source identities, including both true/false branch edges, jumps, loop back-edges and call sites.
6. Bind MXBC instruction indices and DEBUG records to the verified CFG/source identities; prove complete coverage for all executable instructions, not just equal list lengths.
7. Recompute the complete binding from retained original source during verification. Do not trust caller-supplied mapping tables or digests as their own oracle.
8. Keep semantic identity, source provenance, artifact integrity and authenticity as distinct concepts. SHA-256 is integrity only; no authorship/signature claim.

If a source construct cannot be mapped soundly through the current backend, reject it from the claimed complete subset or explicitly narrow the mission's acceptance boundary. Never fabricate a span or assign a nearby node as a substitute.

## 4. Required artifacts

- `mx/source_identity_v08.py` (or an evidence-backed existing module extension): canonical source-node identity and cross-stage binding validator.
- A minimal integration into the actual v0.8 build/verification path.
- `tests/test_source_identity_v08.py`: direct unit and adversarial tests.
- `tests/test_source_to_mxbc_provenance_v08.py`: end-to-end executable vertical-slice tests.
- `reports/missions/MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001/BASELINE-MAP.md`
- `reports/missions/MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001/IMPLEMENTATION-REPORT.md`
- `reports/missions/MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001/ADVERSARIAL-RESULTS.md`
- `reports/missions/MX-ATOM-V0.8-SOURCE-TO-MXBC-PROVENANCE-001/SHA-MANIFEST.txt`

Artifact names are provisional until the baseline map confirms the correct module boundary. Any deviation must be explained.

## 5. Adversarial acceptance tests

At minimum:
- Unicode source with Bengali combining marks and Arabic combining marks: exact UTF-8 and character-span round trips.
- Whitespace/comment and frontend transformation cases: stable semantic identity while source provenance remains accurately distinct.
- Duplicate, overlapping, out-of-range, negative, reversed and zero-width spans according to the documented policy.
- AST node identity substitution, collision, omission and cross-function substitution.
- Semantic binding/name-resolution/call-edge forgery.
- Typed-IR instruction reordered, duplicated, omitted or rebound to a different AST node.
- CFG block/instruction/terminator source-map substitution.
- Branch true/false target swap, jump-target change, loop back-edge change and call-site swap with all dependent digests recomputed.
- MXBC instruction substitution, reorder, omission and DEBUG record remapping with artifact digest recomputed.
- Missing, malformed, stale and self-consistent-but-forged mapping/digest records.
- Original-source mutation and alternate-source substitution.
- Deterministic rebuild across repeated runs and distinct PYTHONHASHSEED values.
- Malformed input produces only declared stable error types; no traceback leaks through the CLI.
- Existing M2/M5 adversarial, V0.1 compatibility and frozen MXBC v2 suites remain green.

Every adversarial case must demonstrate the attacker's attempted mutation and the exact verifier rejection. A test that only mutates a digest without recomputing dependent fields is insufficient for semantic-binding claims.

## 6. Acceptance criteria

- [ ] Baseline call-path and stage map is evidence-backed and identifies actual producers/consumers.
- [ ] Every executable node in the explicitly bounded subset has a deterministic source identity.
- [ ] Every emitted instruction has a complete, unambiguous source/AST/semantic binding.
- [ ] CFG branch, jump, loop and call control-flow relationships are bound to the same source identities.
- [ ] MXBC instruction and DEBUG correspondence is complete and verified.
- [ ] Verification independently rebuilds the mapping from original source.
- [ ] Self-consistent forged IR/CFG/MXBC plus recomputed hashes are rejected when they diverge from source semantics.
- [ ] Unicode byte/character offsets and transformation mappings are correct.
- [ ] All adversarial and regression suites pass.
- [ ] Full repository suite passes.
- [ ] Exact final HEAD Push and PR CI both pass; PR event logs record the actual `pull_request.head.sha` separately from synthetic merge SHA.
- [ ] Roadmap status is updated only to the level directly supported by tests.
- [ ] Main/Production/Contract remain untouched; no merge, release or deployment without Owner authorization.

## 7. CI evidence requirements

Record exact:
- commit SHA and branch,
- workflow run ID, run number and event,
- synthetic PR merge SHA (if applicable),
- actual `pull_request.head.sha`,
- job ID and every required step conclusion,
- test command, exit code and test count.

Push and PR CI must run against the same exact branch HEAD. A PR event's synthetic merge SHA must never be mislabeled as the branch head. No previous SHA's CI may be reused as final-head evidence.

## 8. Explicit exclusions

- No self-hosted compiler implementation.
- No native String runtime or ABI.
- No new opcodes, MXBC format change or runtime recursion.
- No graph-wide CFG verifier written in ATOM.
- No claim of cryptographic authenticity or trusted build provenance.
- No changes to Main, Production or frozen Contract.
- No PR #36 merge, auto-merge or merge-queue operation.

## 9. Authorization gate

This branch contains mission preparation/specification only. It is based on PR #36's current head to preserve the tested dependency. Do not start implementation, open an integration PR, or transfer artifacts to the base/Main/Production/Contract lines until the Project Owner has approved and PR #36 has been merged. If PR #36 is declined or materially changed, re-audit and rebase this mission from the Owner-selected baseline; do not silently retarget it.

**Prepared verdict:** Bounded next mission selected. Implementation authorization: **NOT GRANTED**.
