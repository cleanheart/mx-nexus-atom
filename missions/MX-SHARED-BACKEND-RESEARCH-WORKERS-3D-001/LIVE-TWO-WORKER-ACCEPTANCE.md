# Live Two-Worker Acceptance Report

**Mission:** MX-SHARED-BACKEND-RESEARCH-WORKERS-3D-001  
**Workflow:** MX NEXUS — Two Live Autonomous Research Workers  
**GitHub Actions run:** https://github.com/cleanheart/mx-nexus-atom/actions/runs/48171225738  
**Run ID:** 48171225738  
**Run number:** 9  
**Run conclusion:** success  
**Executed head/source commit:** 155966573e6496cb23ca148791995bc061692665  
**Job ID:** 147849436901  
**Artifact ID:** 16220988645  
**Artifact name:** mx-two-live-research-workers-9  
**Artifact ZIP SHA-256:** 575ec4b1fd49a558ddf643fdb28c62a67afa8fc902db570dc15aef06771a275b

## Actual execution evidence

The workflow:
1. Created fresh owner and worker credentials for this ephemeral runner; credentials were masked and not stored in the repository.
2. Downloaded the pinned llama.cpp CPU runtime.
3. Downloaded the open-weight Qwen model and recorded its digest.
4. Started the SQLite-backed control-plane API.
5. Started a real local llama.cpp model server.
6. Created one mission pinned to source commit 155966573e6496cb23ca148791995bc061692665.
7. Started Worker 2 as a separate verifier process.
8. Started Worker 1 as a separate research-executor process.
9. Worker 1 received a non-empty response from the configured local model endpoint and submitted task/source/model metadata and response digest.
10. Worker 2 claimed the pending verification record, independently recomputed the response digest, checked task identity, pinned source SHA, model identity and timestamp, and recorded the verdict.
11. The workflow retrieved the final persisted mission record and uploaded logs/evidence.

## Verified mission receipt

- Mission ID: 4c8ae54f-371c-4536-a153-6b67de541a29
- Final mission status: verified
- Research worker identity: research-worker-1
- Verification worker identity: verification-worker-2
- Model reference: Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF:Q4_K_M
- Model server served alias: mx-current
- Paid AI API calls: 0
- Model GGUF SHA-256: cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046
- Model response SHA-256: cdbc344a277e5adcc881561bf2df9ff488eae673dda15b95c309092e1723216c
- Stored result JSON SHA-256: 69654ed46978c2f27a984505f21cee8b768ca8518cca27614afdf1c4920d24bd

Worker 1 log:
```json
{"worker":"research-worker-1","mission":"4c8ae54f-371c-4536-a153-6b67de541a29","status":"awaiting_verification"}
```

Worker 2 log:
```json
{"worker":"verification-worker-2","mission":"4c8ae54f-371c-4536-a153-6b67de541a29","status":"verified","checks":["response_nonempty","task_id_match","source_sha_match","model_identity_present","response_digest_match","timestamp_present"]}
```

## Acceptance interpretation

**PASS — two distinct worker processes completed one live local-model research receipt and evidence-verification lifecycle.**

The verified status means machine-checkable provenance and integrity checks passed. It does not certify the research response as scientifically, semantically, or linguistically correct. The response is an untrusted research hypothesis. For example, it contains a claim about a fixed-point representation that this worker pipeline did not independently prove. Any such claim must be checked against ATOM source, formal specification and deterministic tests before acceptance.

## Remaining limitations

- This run used one underlying Qwen model, not two independent AI models. Worker 2 is a deterministic evidence-verification process, not a second LLM.
- The API and database ran inside one ephemeral GitHub Actions job. This is not a persistent always-on hosted backend.
- No Android or Windows client was connected to this API in this run.
- GitHub automation endpoints are implemented behind owner auth and a server-side MX_GITHUB_TOKEN; no real repository write token was configured or exercised in this run.
- Worker lease expiry/recovery, durable production hosting, external backup/restore, TLS deployment, rate limiting and Research/Business isolation remain release gates.
- Four independent concurrent engineering agents remain unproven. The four role architecture and ChatGPT external reviewer are not counted as live agents from this two-worker run.

## Repeat acceptance — run 13 on the latest 3D/history implementation

- Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48211752092
- Run ID: `48211752092`, run number 13, conclusion: `success`
- Executed commit: `f84a80a35b94d4eb051db7db592249e45671ddee`
- Artifact: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48211752092/artifacts/16241081426
- Artifact ZIP SHA-256: `9ef0893cee7f4ec48f0b2c9755efb4644f12c4ed9e682915f525f26ebbf2b38e`
- Mission ID: `dfa027df-ebe7-4a34-92bc-17e9ba37e87e`
- Mission status: `verified`
- Task: Review MX ATOM exact integer semantics; propose one falsifiable test and one counterexample; do not claim execution.
- Research worker: `research-worker-1`
- Verification worker: `verification-worker-2`
- Model reference: `Qwen/Qwen2.5-Coder-1.5B-Instruct-GGUF:Q4_K_M`
- Model GGUF SHA-256: `cc324af070c2ecbfd324a30884d2f951a7ff756aba85cb811a6ec436933bb046`
- Model response SHA-256: `0c7e3ebcb6eaa580db2ea234451ffb7aff7bcbd057b523c5538720d83bfff3f8`
- Stored result JSON SHA-256: `8e8021891e3c5ef2f217ede91a5238125027b63f816dd42876a2255b65141eb1`
- Verifier checks: response nonempty, task ID match, source SHA match, model identity present, response digest match, timestamp present.

**Interpretation:** The research worker completed a real local-model inference and the verifier independently accepted the receipt's provenance/integrity checks. The research text itself is not accepted as technically correct. In this run, the model response contains an internally weak counterexample and broad claims about floating-point behavior; ATOM semantics require separate review against the actual language specification and deterministic tests.

This run confirms the two-process pipeline again on the same commit that passed the shared-control-plane tests and 3D static build. It remains an ephemeral CI execution, not an always-on hosted research service.
