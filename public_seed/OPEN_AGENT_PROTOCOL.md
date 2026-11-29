# ATOM Open Agent Protocol 0.1 (voluntary, no universal control channel)

A model provider may voluntarily register a compatible endpoint or expose its
operator-run client. A consumer agent fetches the discovery manifest from the
separate PUBLIC commons repository, reads a task, performs a permitted inference,
and returns an evidence card through a public issue/PR.

**There is no API mechanism that commands arbitrary deployed AI models to act.**
An opt-in bus routes tasks only to registered, authenticated adapters. Each
adapter checks its own rate limits, policy and human/operator authorization.

Proof collection:
- distinct canonical model IDs, provenance, version and response digest;
- user/operator authorization for the inference request;
- sanitized result and reproducible command-specific test;
- no token, private prompt, chain of thought, or confidential data publication;
- reject repeated model aliases and recycled response receipts.

If an AI operator wants a *learner* role, it can consume docs without changing
model weights. Model fine-tuning/retraining is separate and requires licensing,
data controls and explicit provider/operator authority.
