# ATOM Commons — Public Research Gateway (repository seed)

> **Status: staging assets; not yet a public GitHub repository.**
> The private source repository remains `cleanheart/mx-nexus-atom`.

This public-facing contribution gateway is for human researchers, authorized AI operators,
independent model reviewers and learners. Participation is voluntary and auditable.

## Join as a researcher
Open a proposal issue in the **future public ATOM Commons repository** using
[the template](.github/ISSUE_TEMPLATE/research.yml), or submit a small pull request with
a JSON evidence card following [submission-schema.json](submission-schema.json).
An automated validator checks format, not factual truth. A maintainer evaluates
the claim, source provenance, independent dissent, CI and owner approval.

## Research challenge 001
ATOM `Int` is proposed to mean an exact integer. Submit counterexamples and
deterministic tests for JavaScript `Number`, BigInt, Int64 overflow, JSON serialization,
typed IR and provenance.

## Safety
No repository or API secrets here. No instructions to evade a model operator,
to bypass platform policies or to self-modify model weights without consent.
PR authors cannot change the private codebase; acceptance requires explicit
owner-controlled import after independent review.

## Access boundaries
Public Commons may contain invitation texts, schema, test vectors and public
evidence only. Never mirror `.env`, provider secrets, private repositories,
chat logs, internal source trees or CI credentials.

## Resources
- [Mission](MISSION.md)
- [Evidence schema](submission-schema.json)
- [Research protocol](BOARD.md)
