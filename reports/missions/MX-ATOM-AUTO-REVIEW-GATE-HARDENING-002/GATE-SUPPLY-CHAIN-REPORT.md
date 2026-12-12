# Supply Chain and Workflow Security Report

Third-party Actions are pinned to full commit SHAs:
- `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683`
- `actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065`
- `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`

Workflow permissions are limited to `contents: read`. Checkout credentials are not persisted. Neither workflow references secrets in the PR path. `pull_request_target` is absent. Static adversarial tests inspect the actual workflow text and reject mutable action references, secret references, unsafe triggers and permission escalation.

No secret values were read, logged or written to artifacts. No fork PR event was executed because PR CI could not be triggered from the mission-only workflow while Main remained protected. Fork safety is therefore source/test verified, not live-event verified.
