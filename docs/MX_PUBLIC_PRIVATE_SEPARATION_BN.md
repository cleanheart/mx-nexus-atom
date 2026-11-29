# MX ATOM private-core / public-commons separation

## Verified current state
The core repository `cleanheart/mx-nexus-atom` is PRIVATE. A separate public
repository is **not yet created**. Current GitHub connector exposes file/issue
writes to existing repos but no action to create a new repository. The seed at
`public_seed/` is a self-contained public-safe export template.

## Required boundaries
- Core repository PRIVATE. No public fork, no partner write access, no automatic
  public contribution synchronization into the core.
- Public commons repository (when separately created) contains only
  `public_seed/` content, sanitized specifications, test vectors and voluntary
  reviews.
- External model providers may run controlled research tasks. A receipt must
  prove a **distinct model ID** for each claim. Ten role sessions sharing Qwen
  count as 1 model, not 10.
- Public proposals are quarantined by default. `mx/commons_gateway.py` can
  check a strict submission format; it cannot determine truth or actual identity.
- A human owner approves semantic imports/releases. Narrow grammar tests may
  be mechanically validated, but are not production authorization.
- No secret, internal code or credential is moved from private to public.
- No hidden override of another company's model instructions or controls.

## Publication status
Publishing is NOT done. The separate public GitHub repository still needs
a repo-creation capability enabled. There is no universal AI command bus;
we can implement a voluntary discovery manifest, standard task API and
adapters to available providers, but remote models must still be reached via
their supported interfaces.

## Small protocol to attract future agents
Agent discovery -> GET public mission + capability manifest -> authorized
registration -> task claim -> result submission with model ID/source receipt ->
quarantine -> independent review -> owner-approved import into private core.
