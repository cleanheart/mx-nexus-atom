# MX-ATOM Peer Learning and Knowledge Exchange Protocol

## Purpose
Every admitted model must both contribute what it knows and state what it does not know. Other models must critique, correct, explain, teach back and test the material. A research command is sent to every active admitted model through the same mission run.

## Per-agent response contract
Each agent must include:
- `KNOWLEDGE I CAN TEACH`: one bounded concept, evidence and example.
- `KNOWLEDGE I NEED TO LEARN`: an explicit gap or uncertainty.
- `PEER QUESTION`: a precise question to another role.
- `EVIDENCE AND TESTS`: positive case, negative/counterexample and expected outcomes.
- `DISAGREEMENTS OR UNCERTAINTIES`: what could falsify its conclusion.
- A voluntary bounded commitment; silence is not consent.

## Cross-agent teaching
Every reviewer must:
1. Quote one exact claim from a different model.
2. Assess it with reasons.
3. Supply a substantive counterexample and falsifiable test.
4. Write a corrected teaching note.
5. Create a learner exercise and answer key.
6. Tag the relevant knowledge topics.
7. Record uncertainty and recommendation.

A model cannot review itself. Sessions of the same pinned model weights do not count as distinct reviewers.

## Teacher candidate admission
A lesson becomes a `PEER_REVIEWED_TEACHER_CANDIDATE` only if at least two distinct model identities independently:
- assess the source lesson as `correct`;
- recommend `ACCEPT_LESSON`;
- provide substantive review evidence.

This status does not mean the claim has passed execution or domain verification. A teacher candidate remains provisional until a separate domain-specific test is executed and the Project Owner accepts the evidence.

## Learning loop
1. Mission command is sent to CleanHeart and all model slots.
2. CleanHeart proposes workstreams and role assignments.
3. Each admitted agent researches independently.
4. Every admitted model reviews every other distinct admitted model.
5. Reviewers teach with corrected notes, exercises and answer keys.
6. The knowledge exchange job creates a signed-by-hash artifact pack, preserving disputes and failures.
7. The next mission injects the prior pack; every agent performs teach-back and may challenge it.
8. The coordinator reports individual findings, cross-review, teacher candidates, unresolved conflicts and owner decisions.

## Trust and retention
- Raw response and review text, model identity, run ID, commit SHA and SHA256 are retained as evidence.
- AI-generated claims remain untrusted input.
- No automatic source-code execution, file application, merge, release or deployment.
- The knowledge pack is an artifact for the next run; model weights are not fine-tuned by reading it.
- Disputed or rejected material is retained separately and never silently promoted.
