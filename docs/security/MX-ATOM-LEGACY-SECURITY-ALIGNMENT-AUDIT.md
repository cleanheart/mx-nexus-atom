# MX-ATOM Legacy Security Alignment Audit
## Preliminary source audit — not a release or merge verdict

**Mission:** `MX-ATOM-SEC-FOUNDATION-001`  
**Status:** PRELIMINARY / PARTIAL — full historical audit and independent review pending  
**Repository:** `cleanheart/mx-nexus-atom`  
**Main baseline:** `7f2d7894e438123684e755031c279aa95191b69a`  
**Reviewed implementation snapshot:** PR #36 head `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`  
**PR #36 base:** `0f8480e309cf039101b019483f678a9455980a23`  
**Review method:** GitHub source/tree inspection of the exact PR #36 head and relevant normative documents. This report does not claim that tests were executed in this audit session.

## 1. Executive result

The prior ATOM work is **not fundamentally opposed** to Security by Construction. Several important foundations already align: canonical serialization, duplicate-key rejection, semantic/provenance digest binding, strict MXBC section validation, CFG verification, uninitialized-local checks, and bounded runtime execution.

However, the current implementation is **not yet a complete anti-tampering or anti-hacking architecture**. The most important distinction is between:
- byte integrity and authenticity;
- an internal digest chain and a trusted external origin;
- verifier-level lifetime tracking and actual memory erasure;
- a safe restricted language subset and a future host-capability security boundary.

No confirmed exploitable vulnerability is asserted by this preliminary source review. The findings below identify proven design limits, policy gaps, and a normative mismatch requiring resolution.

## 2. Findings

### F-001 — MXBC SHA-256 integrity is not artifact authenticity
**Classification:** GAP  
**Severity:** High for untrusted distribution; not a checksum bypass finding  
**Evidence:** `mx/bytecode_v2.py`, `encode_mxbc_v2` and `decode_mxbc_v2`; `docs/architecture/mxbc-v2-binary-contract-v1.0.md`, section 4.6.  
**Observed:** MXBC v2 computes SHA-256 over the header and preceding sections, stores the digest in INTEGRITY, and checks it before decoding. The normative contract explicitly states that the digest proves byte integrity only, not semantic validity or safe execution.  
**Meaning:** An attacker who can replace the entire artifact can also recompute this unkeyed digest. The checksum detects accidental or partial tampering relative to the stored digest; it does not establish who produced the artifact.  
**Correction:** Keep the checksum for corruption detection, but add a separately versioned authenticity envelope or signed manifest, trusted key identity, key-rotation/revocation policy, and external trust-anchor verification. Never treat a recomputed SHA-256 as proof of authorship.

### F-002 — V0.8 provenance gate is post-emission
**Classification:** GAP / architectural hardening required  
**Severity:** Medium; no external side effect demonstrated  
**Evidence:** `mx/semantic_identity_v08.py`, module contract and `compile_source_v08`.  
**Observed:** The module explicitly documents that the v0.6 backend emits MXBC, verified CFG and source map before the v0.8 provenance/digest gate. The function returns a build only after the gate passes, but the module states that bytes may already have been emitted in memory.  
**Meaning:** The current gate prevents a rejected build from being returned as accepted, but it is not a pre-emission-only design. The inspected code does not establish that rejected bytes were written to disk or externally published.  
**Correction:** Adopt a two-phase build pipeline: (1) preflight source, semantics, policy and provenance inputs; (2) emit into a quarantined in-memory/staging artifact; (3) independently decode and verify the artifact and bind all digests; (4) publish/return only after the final gate. Add tests proving no file, cache, artifact upload, or executable handle is exposed on failure.

### F-003 — KILL_LOCAL clears verifier state but is a concrete-runtime no-op
**Classification:** GAP / possible contract conflict for confidentiality  
**Severity:** Medium; no direct exploit demonstrated  
**Evidence:** `mx/control_flow_v2.py`, `_transfer`; `mx/runtime_mxbc_v2.py`, `_kill_local_noop`; `docs/architecture/atom-control-flow-mxbc-v2-spec-v1.0.md`, section 6.  
**Observed:** The verifier removes the local slot from its initialized set. The VM's `_kill_local_noop` preserves the concrete local value, and the normative spec calls KILL_LOCAL a deterministic no-op in VM execution.  
**Meaning:** The verifier prevents a later valid LOAD_LOCAL from reading the dead slot, but the old value remains in runtime storage until the frame is discarded. This is not shown to be a language-level read bypass; it is a data-remanence concern if memory can be inspected through debugging, crash dumps, unsafe host extensions, or future slot reuse.  
**Correction:** Before memory reuse or sensitive-data claims, revise the runtime contract to specify best-effort zeroization on lifetime end (with a clear statement about host-language/runtime limitations), add tests that dead slots cannot be observed or reused with stale values, and define how debug/crash facilities handle secrets. Because the current MXBC contract explicitly says no-op, any semantic change requires a reviewed contract revision; do not silently change frozen v2.0 semantics.

### F-004 — Host capability security is not present in the inspected v2 subset
**Classification:** NOT APPLICABLE YET, but a mandatory future gate  
**Severity:** High before introducing I/O or host calls  
**Evidence:** `docs/architecture/mxbc-v2-binary-contract-v1.0.md` and `atom-control-flow-mxbc-v2-spec-v1.0.md` restrict the initial subset and exclude I/O/dynamic host calls. The inspected v2 opcode registry does not include file/network/process host operations.  
**Meaning:** Absence of host capabilities is not itself a current contradiction while the subset cannot perform those operations. It becomes a critical design gap if I/O, plugins, FFI, process execution, or host calls are added without scoped authorization.  
**Correction:** Make capability tokens/handles and deny-by-default authorization a prerequisite for any feature that crosses the VM/host boundary. No ambient filesystem, network, process, or environment access.

### F-005 — Recursion policy differs across versioned contracts
**Classification:** VERSION-SCOPE MISMATCH / clarification required  
**Severity:** Medium  
**Evidence:** `mx/semantic_identity_v08.py` defines `REJECT_DIRECT_AND_INDIRECT_RECURSION_V08`; `docs/architecture/atom-control-flow-mxbc-v2-spec-v1.0.md`, section 5, permits recursive calls bounded by runtime call-depth limits; `mx/runtime_mxbc_v2.py` enforces a maximum call depth.  
**Meaning:** These may be intentional rules for different compiler/version paths, not a same-version contradiction. The repository must not let a v0.8 policy silently override the v2 language contract or vice versa.  
**Correction:** Publish a version/entry-point compatibility matrix that identifies which parser, compiler, verifier and runtime each policy governs. Add tests that prove each version accepts/rejects recursion exactly as its own normative contract states.

### F-006 — CI third-party Actions are tag-pinned, not commit-SHA-pinned
**Classification:** SUPPLY-CHAIN HARDENING GAP  
**Severity:** Medium  
**Evidence:** `.github/workflows/atom-compiler-ci.yml` at PR #36 head references `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4`.  
**Meaning:** Major-version tags are mutable references. This does not prove a compromise, but it weakens reproducibility and supply-chain integrity.  
**Correction:** Pin each third-party Action to a reviewed full commit SHA, add a comment naming the corresponding release, automate safe dependency updates, and keep workflow permissions minimal. Preserve a documented exception process for trusted first-party actions if needed.

### F-007 — Existing provenance and identity controls are substantially aligned
**Classification:** ALIGNED, with F-001/F-002 residual limits  
**Severity:** Positive control  
**Evidence:** `mx/semantic_identity_v08.py`; `tests/test_m5_identity_digest_binding.py`; `tests/test_provenance_chain_v08.py`.  
**Observed:** Canonical records are domain-separated; duplicate JSON keys, noncanonical serialization, invalid Unicode forms and unsupported values are rejected. The verifier reconstructs semantic and source-provenance records, compares stored digests with expected values, requires artifact/source-map digests, and checks the build identity against the emitted core. The M5 tests specifically recompute an outer chain after identity forgery and expect rejection.  
**Meaning:** This is a strong internal consistency control and directly supports the new principle. It does not supply a trusted external signer or pre-emission publication gate.

### F-008 — MXBC structural and CFG checks are aligned with strict integrity
**Classification:** ALIGNED, subject to F-001  
**Severity:** Positive control  
**Evidence:** `mx/bytecode_v2.py`; `mx/control_flow_v2.py`; MXBC v2 normative documents.  
**Observed:** Decoder enforces canonical version/header, bounded sizes, required and ordered sections, rejects duplicate/unknown/reordered sections, validates section lengths, checks the INTEGRITY digest, and reconstructs typed structures. CFG validation checks function identity, block/target structure, instruction operands, typed stack behavior, initialized locals, and exact abstract-state compatibility at joins.  
**Meaning:** These controls implement important parts of Completeness, Uniqueness, Ordering and Type/Control-Flow Integrity. They do not prove authenticity or protect the host boundary.

### F-009 — Runtime has useful containment controls, but not a complete security monitor
**Classification:** ALIGNED + GAP  
**Severity:** Medium  
**Evidence:** `mx/runtime_mxbc_v2.py`; `mx/opcodes_v2.py`.  
**Observed:** Runtime decodes/verifies before execution and bounds instruction count and call depth; it checks argument types, uninitialized reads, stack underflow and integer overflow. A local trace is accumulated during execution.  
**Gap:** The inspected runtime does not establish a durable, tamper-evident security audit record or an incident-containment system. A local in-memory trace is not equivalent to a protected audit trail.  
**Correction:** Define structured security events and a host-owned append-only/tamper-evident audit sink, with bounded buffering, failure policy, privacy controls and explicit behavior when the sink is unavailable. Keep logging outside the untrusted program's authority.

### F-010 — AI reviewer and CI evidence must be treated as untrusted inputs
**Classification:** REQUIRED GOVERNANCE CONTROL; not yet verified as fully enforced  
**Evidence basis:** Existing research/reviewer workflows and the previously reported automation audit indicate generic research prompts and incomplete PR-diff/SHA-bound review gates. This finding is a governance requirement, not a claim that every workflow was re-audited at this commit.  
**Required correction:** Every reviewer report must bind repository, PR number, exact head SHA, base SHA, changed-file set, reviewer provider/model identity, timestamp, schema version, and evidence references. Reject stale/wrong-SHA reports, duplicate model identities, malformed output, missing independent reviewers, and untrusted instructions embedded in PR content. A self-review cannot satisfy an independent-review requirement. AI PASS is not Owner merge authorization.

## 3. Prioritized remediation

**P0 — Before claiming Security Foundation readiness**
1. Write a version-scoped Threat Model and Security Invariants.
2. Define trusted artifact authenticity: signed manifest/envelope, trust anchor, key lifecycle and verification policy.
3. Define two-phase compiler emission and publication gating.
4. Resolve KILL_LOCAL's confidentiality semantics without silently changing frozen MXBC v2.0.
5. Publish a version/entry-point matrix for recursion and other differing semantics.

**P1 — Before adding new host-facing features**
6. Implement capability-based, deny-by-default host access before I/O, FFI, plugins, or process/network operations.
7. Add tamper-evident security events and incident containment.
8. Pin GitHub Actions to full commit SHAs and review workflow trust boundaries.
9. Enforce exact-SHA, independent AI-review evidence validation.

**P2 — Release hardening**
10. Add adversarial fuzzing, mutation testing, differential tests, property-based tests, and formal verification where tractable.
11. Add artifact substitution/re-signing tests, key-rotation tests, stale-evidence tests, crash/restart tests and memory-lifetime tests.
12. Produce a release evidence bundle with residual-risk disclosure.

## 4. Audit limitations

- This is a source-level preliminary audit of the PR #36 head and related specifications, not a complete audit of every historical branch, PR, or every commit in repository history.
- Tests and CI were not executed by this audit session; prior CI/test claims must be independently rechecked against exact run IDs, events, jobs, steps and tested SHA.
- No production exploit was demonstrated.
- The report distinguishes normative/version-scope mismatches from confirmed implementation vulnerabilities.
- Independent reviewer examination and Project Owner approval remain required.

## 5. Current verdict

**LEGACY ALIGNMENT: PARTIAL**  
**SECURITY FOUNDATION: NOT READY FOR IMPLEMENTATION RELEASE**  
**MERGE / PRODUCTION DECISION: NOT ASSESSED BY THIS DOCUMENT**

The correct next step is a deeper, version-by-version audit and independent challenge of this report. Corrective implementation must be assigned as separate, isolated missions after the Owner approves the relevant contract changes.
