# MX-ATOM Shared Task Contract — v2

Every task pins:
- task_id, mission_id, exact source/base SHA;
- agent ID, pinned model identifier, runtime, role and admission path;
- objective, allowed scope, forbidden scope and expected output;
- curriculum lesson/module and testable claims;
- required counterexample, falsifiable test, evidence format and deadline/timeout.

## Coding lesson contract
The task context includes the relevant section of `agents/coding-curriculum.md`. Each agent must:
1. Explain the concept from first principles.
2. Give a precise technical definition and an accessible analogy.
3. Provide a small ATOM example; label pseudocode honestly when syntax is not implemented.
4. Propose one implementation exercise.
5. Provide one positive and one negative/edge test with expected results.
6. State what is not implemented and what evidence would be needed.
7. Never claim execution, source edits or review without raw evidence.

## Required response evidence
Each response includes model_identifier, admission_path, lesson_id, claim, rationale, counterexample_or_risk, falsifiable_test, expected_result, files_touched, limitations and confidence.

All model output is untrusted. Never execute or apply it automatically. Verify claims independently. Owner approval is required for code integration.
