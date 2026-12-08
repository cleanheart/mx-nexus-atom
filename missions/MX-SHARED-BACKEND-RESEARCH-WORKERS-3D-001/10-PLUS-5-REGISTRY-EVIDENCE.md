# 10+5 Agent Registry — Evidence Reconciliation

**Mission:** MX-SHARED-BACKEND-RESEARCH-WORKERS-3D-001  
**Historical source branch:** `architecture/mx-agent-execution-infrastructure-p0-001`  
**Source commit:** `ab912b585c71a40c1a8196f3075fc57e6fe4f4e1`  
**Source document:** `docs/architecture/MX-AGENT-EXECUTION-INFRASTRUCTURE-P0-001.md`  
**Source blob:** `0f14deabed326a35fef42f2cb0c209e568cf04d4`

## Recovered 10+5 composition

### Ten AI model seats

The ten local GGUF model slots and their assigned research roles are preserved exactly from `.github/workflows/atom-ten-distinct-models.yml`:

1. Qwen 2.5 0.5B — Syntax
2. Qwen 2.5 Coder 0.5B — Types
3. Qwen 3 0.6B — Logic
4. SmolLM2 360M — Evidence
5. TinyLlama 1.1B — Runtime
6. LFM2 350M — Security
7. LFM2.5 1.2B — Interoperability
8. Gemma 3 270M — Counterexamples
9. DeepSeek R1 Distill Qwen 1.5B — Semantics
10. Granite 3.3 2B — Verification

The existing `mx-local-ten-agents.yml` is a separate ten-role-session experiment using one Qwen2.5-Coder model. It must not be misrepresented as ten distinct model providers.

### Five engineering/review seats recovered from the infrastructure architecture

1. **Coordinator Agent** — mission decomposition, pinned starting commit, task assignment, result collection and gate enforcement.
2. **Contract / Architecture Agent** — independent specification and traceability review.
3. **Implementation Agent** — bounded patch preparation in an isolated workspace; no merge/deploy authority.
4. **Adversarial Verification Agent** — independent patch review, test writing/running, and falsification attempts.
5. **ChatGPT External Reviewer** — external review and gate assessment. The source architecture explicitly says this external reviewer is additional to the four platform worker seats; it is not to be fabricated as a GitHub runner.

## Execution status distinction

The five role identities are recovered and represented in the 3D registry. This does not prove that five live agent processes exist. Four actual independent engineering executions, overlapping concurrency, platform execution IDs, distinct outputs and verifier evidence remain required by the architecture's acceptance gates.

The 3D model therefore displays these five role seats as **ROLE KNOWN · EXECUTION UNVERIFIED** until actual runtime evidence is available.

## Source-grounded implementation rule

Do not replace these five roles with generic placeholder names. Do not count the ChatGPT external reviewer as an autonomous GitHub worker. Preserve the ten model identities and distinguish model research sessions from software-engineering agent workers.
