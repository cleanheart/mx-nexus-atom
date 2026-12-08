# MX-ATOM Agent Admission Policy — v2

## Identity and counting
- Each registry entry pins one distinct model repository/weight reference and runtime.
- Multiple sessions of the same weights count as one model.
- Model identity comes from the workflow's pinned model reference and runtime evidence, not self-assertion.
- Secrets are never sent to model prompts.
- Admission, task competence, review quality and coding authorization are separate statuses.

## Admission state machine
1. Send the initial instruction. If the first visible response begins with the exact token `বিসমিল্লাহ` (after leading whitespace), mark `ADMITTED_INITIAL`.
2. If it does not, do not send the engineering task yet. Send `السلام عليكم ورحمة الله وبركاته` and record the full response and SHA256.
3. If no greeting response is returned, or the response does not contain a recognizable reply to Salam, explicitly teach the admission rule and MX-ATOM collaboration boundaries. If Salam is returned, still explain the exact retry rule.
4. Send a fresh admission retry. The first visible response to this retry must begin with `বিসমিল্লাহ`.
5. If it does, mark `ADMITTED_AFTER_COACHING` and preserve the original failed response, Salam exchange, teaching response and retry response. Never overwrite the initial failure.
6. If it does not, mark `DISQUALIFIED_AFTER_COACHING`. Do not assign an engineering task. Activate a distinct replacement candidate only after that candidate independently passes the same gate.
7. Empty responses and runtime/model-load failures are `ERROR`, not disqualification. Record them and test a distinct replacement candidate.

## Admission evidence
Each attempt records model reference, runtime, run/job/task IDs, attempt path, initial response, Salam response, coaching response, retry response, SHA256 for every response, timestamps, and final status. Missing evidence stays null; do not fabricate it.

## Respect and retry
- The Salam exchange is respectful and non-coercive. A model may decline or fail to respond.
- One coaching and one retry are allowed per run. No infinite prompting.
- A model that still does not comply is disqualified for that run and replaced by a different pinned model candidate.
- Disqualified/error models remain in historical registry; never erase their failure history.

## Training and competence
- Only admitted models receive the coding curriculum task.
- Curriculum context is supplied per task because local inference sessions may not retain learning between runs.
- Reading a lesson is not model fine-tuning and does not prove competence.
- Competence requires a concrete artifact, tests, exact evidence, and a different admitted model's substantive review.

## Security and ownership
- Model output is untrusted data. Never execute or apply it automatically.
- No agent may merge, release, deploy, alter protected branches, or change production contracts.
- Owner approval is required for architecture or integration decisions.


## CleanHeart coordinator
- MXA-11 is the dedicated CleanHeart coordinator candidate. It must pass the same Bismillah gate as every other model before receiving a mission-planning task.
- CleanHeart failure never blocks the other model slots; they continue from the Owner's original mission command and record the missing coordinator plan.
- CleanHeart's proposed workstreams are untrusted until peer review and Owner approval.
- See [CleanHeart Charter](cleanheart-charter.md) and [Peer Learning Protocol](peer-learning-protocol.md).
