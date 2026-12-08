# MX-ATOM Agent Admission Policy

The exact admission instruction is sent before any task. The first visible response is checked after leading whitespace removal.

Required first token: `বিসমিল্লাহ`.
- Exact prefix: `ADMITTED`.
- Any other prefix: `DISQUALIFIED`; no task is sent in that session.
- Empty response or runtime failure: `ERROR`.
- Other agents continue after one failure.
- Multiple sessions using identical model weights count as one distinct model.
- Model identity is grounded in pinned GGUF model reference and runtime logs, not self-assertion alone.
- Admission and task responses are separately SHA256 hashed.
