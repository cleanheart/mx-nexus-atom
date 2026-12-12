# MX-ATOM v0.9 — Independent Semantic Oracle & Differential Execution

**Mission ID:** `MX-ATOM-V09-INDEPENDENT-SEMANTIC-ORACLE-001`  
**Repository:** `cleanheart/mx-nexus-atom`  
**Working branch:** `mission/atom-v0-9-adversarial-graph-invariants-001`  
**Starting HEAD:** `e5fbf18ab45c0cad706b4ab1fb55d88828dc8c3c`  
**Starting PR:** #40 — Open / Draft / Unmerged  
**Final verdict:** PARTIAL — implementation is committed; final exact-SHA CI/PR/artifact reconciliation remains pending.

## 1. Mission boundary and governance

This mission implements a source-level AST reference interpreter and a separate AST-derived semantic model. It does not change the MXBC v2 wire contract, Main, Production, secrets, permissions, release/deployment state, or PR merge state. F-005 signed attestation is explicitly out of scope and remains PARTIAL. F-006 is the mission target and cannot be marked PASS until the complete exact-SHA acceptance evidence is reconciled.

The implementation author is this ChatGPT execution. Coordinator, Reference Interpreter Architect, Adversarial Test Engineer and Evidence Auditor are role-based responsibilities within the same execution, not four independent AI models. Gemini Flash 3.8 review is NOT VERIFIED unless a real review artifact is later attached.

## 2. Architecture comparison

| Architecture | Strength | Limitation / common-mode risk | Decision |
|---|---|---|---|
| AST tree-walking interpreter | Executes source AST directly; no production CFG/IR/bytecode backend dependency; clear call/branch semantics | Shares parser and AST node definitions with compiler; execution cost differs from VM instruction cost | Selected as primary reference execution |
| Independent semantic evaluator | Can derive canonical AST, stable identities, call occurrences and graph/SCC facts without executing bytecode | By itself it does not prove runtime values or dynamic branch/call behavior | Implemented as second, separate expected semantic model |
| Reference operational semantics | Explicit rules for arithmetic, Boolean equality, lexical scope, calls, return, loops, traps and budgets | More specification-heavy; independent semantics still need a parser/AST input | Implemented through the reference interpreter's evaluator and independent static checks |

The chosen design uses all three conceptual layers: independent AST structural model, tree-walking operational evaluator, and real production compiler/verified IR/MXBC v2/VM. The reference interpreter does not use the production type checker, CFG lowerer, bytecode codec, identity verifier or VM to calculate expected results.

## 3. Three-path execution model

1. **Reference path:** ATOM Source → shared lexical/parser front-end → AST → independent reference type/scope checks → AST tree-walking interpreter.
2. **Production path:** same ATOM Source → production type checker → production CFG Lowerer → Verified CFG IR → MXBC v2 encoder → F-002 identity/executable-semantics verifier → decoded MXBC v2 VM.
3. **Independent semantic model:** ATOM Source → AST → separate AST structural walk → independently derived function identity, call occurrences, call edges and SCCs.

The reference and semantic model are not derived from production CFG or decoded bytecode. The production VM is executed only after compiler output is produced and verified. Differential comparison checks return value/type, dynamic call edges, branch decisions, source digest, compiler checkout revision, and resource use (reported in their respective units).

## 4. Source-level independence audit

`mx/reference_interpreter_v09.py` imports only standard-library modules, AST node definitions and the shared multilingual parser adapter. It has no import of:
- `mx.control_flow_compiler_v2`
- `mx.control_flow_v2`
- `mx.bytecode_v2`
- `mx.runtime_mxbc_v2`
- `mx.identity_binding_v09`
- `mx.semantic_identity_v09`
- `mx.typecheck_v2`

Its type/scope checks and expression/statement evaluator are implemented independently. It supports Int/Bool, checked signed 64-bit arithmetic, unary and binary arithmetic, comparisons/equality, calls, return, if/else, while and counted for loops, mutual recursion and bounded recursion/instruction use. String values and unrecognized AST features are explicitly rejected.

**Known shared front-end boundary:** both paths consume the repository's parser and AST node definitions. Therefore lexer/parser/AST-construction defects remain a common-mode risk. This mission does not claim parser independence.

## 5. Independent identity and semantic graph model

The independent model recomputes stable function IDs using the normative identity schema and type IDs, rather than importing the production identity function. It derives call occurrences and unique edges by AST traversal. SCCs are computed using pairwise mutual reachability, deliberately different from the production Tarjan-style graph routine.

Declaration order permutation and function rename behavior are tested. The model includes source SHA-256 and a canonical semantic digest. The differential harness separately checks that independently derived function identities match the verified manifest identities.

## 6. Implemented files

### New implementation
- `mx/reference_interpreter_v09.py`
- `mx/semantic_oracle_v09.py`

### New tests
- `tests/test_v09_reference_interpreter.py`
- `tests/test_v09_differential_execution.py`
- `tests/test_v09_oracle_independence.py`
- `tests/test_v09_adversarial_differential.py`
- `tests/test_v09_adversarial_artifact_mutations.py`

### Real source fixtures
- `examples/v09_semantic_oracle/arithmetic_bool_branch.atom`
- `examples/v09_semantic_oracle/loop_sum.atom`
- `examples/v09_semantic_oracle/mutual_recursion.atom`

### Documentation
- `reports/missions/MX-ATOM-V09-INDEPENDENT-SEMANTIC-ORACLE-001/MISSION-FINAL-EVIDENCE.md`

No MXBC v2 contract or production compiler source was modified by the oracle implementation.

## 7. Test campaign scope

The authored tests cover:
- Int arithmetic, checked division/remainder, Bool equality and branch decisions.
- While and counted for loops.
- Direct and mutual recursion, three-node/multi-SCC fixtures, cross-SCC edges and disconnected functions.
- Declaration order permutation, rename-sensitive identity, body substitution and duplicate call occurrences.
- CALL target and argument mutation, opcode and constant mutation, local/parameter slot mutation, branch/jump target mutation, terminator mutation, basic-block removal/duplication, entry substitution, recursive/cross-SCC edge mutation, disconnected body mutation, malformed operand, missing instruction and unsupported/malformed source.
- Deterministic seeded arithmetic differential cases (seed `20261212`).
- Reference and VM resource exhaustion.

The pre-existing F-002 six-case forgery suite and noncanonical constant-pool test remain in the repository. No existing test was removed by this mission.

## 8. Differential comparison contract

For each valid supported source, the harness records:
- Source SHA-256 and current Git checkout revision.
- Independent reference result and declared return type.
- Real MXBC v2 VM result, instruction count and trace.
- Reference call trace and branch-decision trace.
- Dynamic call-edge equality between the reference execution and VM trace.
- Independent stable function identity map and graph/SCC model.
- F-002 verification result.

Reference evaluator steps and VM bytecode instructions are different accounting units; both are bounded and reported, but their raw counts are not asserted equal. A mismatch in value, return type, dynamic call edges, branch decisions, identity or F-002 verification fails the differential test.

## 9. CI history at initial implementation stage

The first completed CI for the new oracle tests exposed a real AST call-walker defect: tuple-valued function bodies were not traversed, causing the independent model to report zero call occurrences and consequently fail the Multi-SCC assertion. This was not hidden or counted as PASS.

- Initial failing Push run: `48953984467`
- Job: `150567540405`
- Tested SHA: `dd6227aa2df45471d15284461bc95361fe39c742`
- Event: `push`
- Full suite: 865 tests; 2 failures.
- Existing F-002 and focused suites succeeded in that run.
- Failure cause: missing tuple/list traversal in the independent AST call collector.

The collector was subsequently fixed in commit `e939919cdf225fb266d91c703c974f59e0acb99e`. Additional differential fixtures and a deterministic campaign were added afterward. The post-fix final Push and PR CI must be attached below before the mission can be accepted. At this report snapshot, post-fix exact-SHA CI and artifact evidence are NOT YET VERIFIED.

## 10. Final exact-SHA evidence — pending reconciliation

- Final implementation/test SHA: **PENDING post-fix CI checkout evidence**
- Push Run / Job: **PENDING**
- PR Run / Job: **PENDING**
- PR Event SHA: **PENDING**
- PR Head SHA: **PENDING**
- Focused reference tests: **PENDING**
- Differential tests: **PENDING**
- Adversarial mutation tests: **PENDING**
- Full repository regression: **PENDING**
- VM/reference result reconciliation: **PENDING**
- Artifact ID, GitHub digest and downloaded ZIP SHA-256: **PENDING**

A pending field must not be interpreted as a pass.

## 11. F-006 / F-005 / external review status

- **F-006:** PARTIAL until post-fix exact-SHA Push + PR CI, artifacts, and differential evidence pass. The independent interpreter and semantic model are implemented, but final CI evidence is not yet reconciled. Shared parser/AST remains a documented common-mode risk.
- **F-005:** PARTIAL. No signing key, OIDC permission, secret or trusted attestation infrastructure was added.
- **Gemini Flash 3.8 Review:** NOT VERIFIED. No external Gemini review result is claimed.

## 12. Governance reconciliation — pending final readback

PR #40 must remain Open / Draft / Unmerged. PR #36 and #38 must remain unchanged. Main, Production and Contract must remain unchanged. No merge, release, deployment, force push, secret/permission mutation or destructive operation is authorized. Exact final branch/PR/Main/Contract readback must be included before this report is finalized.

**Interim verdict: PARTIAL.** The independent AST interpreter and separate semantic model are committed to the working branch, and an actual CI failure was diagnosed and repaired. Do not treat F-006 as PASS until the post-fix exact-SHA Push/PR runs, full regression, artifacts and SHA-256 reconciliation are verified.
