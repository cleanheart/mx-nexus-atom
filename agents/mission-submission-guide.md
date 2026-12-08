# Owner Research Command Dispatch

The canonical active command is `missions/active-mission.json` on the MX-ATOM collaboration mission branch.

## Required fields
- `mission_id`: unique mission identifier.
- `research_question`: the exact question or engineering order to send to every admitted model.
- `owner_context`: bounded constraints, relevant prior evidence and safety limits.

## Dispatch behavior
1. A change to `missions/active-mission.json` on this branch triggers the collaboration workflow.
2. CleanHeart receives the exact mission first, runs the Bismillah admission gate, then creates a structured workstream plan.
3. Every other model receives the same mission ID and research question, plus CleanHeart's plan and the previous peer-learning pack when available.
4. Research and cross-review remain capped at `max-parallel: 2`.
5. Every agent records its own evidence; reviewers teach with corrected notes and exercises.
6. The knowledge exchange artifact is carried into the next run when available.

Workflow-dispatch inputs override the active mission file when the workflow is available for dispatch. No mission command grants repository write, merge, release, deployment or production authority.

## Failure behavior
If CleanHeart fails admission, cannot load, or produces an invalid plan, the remaining agents continue using the Owner's original command. If any peer fails, its failure is retained and other peers continue. No model is silently counted as admitted or competent.
