# Safe Action Authorization Boundary

The ATOM program separates:
1. Input received — command integer 1 or 2.
2. Decision — classifier chooses Inspect or Advance.
3. Proposed action — code 101 or 202 is stored in the token.
4. Authorization — caller passes 0 (deny) or 1 (authorize).
5. Action result received — caller supplies result 1 (reported success) or 2 (reported failure) to `record_action_result`.
6. Session update — only a reported success advances logical state.

Authorization is not execution. An authorized action remains pending. No filesystem, network, GitHub, operating-system, or other external adapter is called by this source. The test suite supplies a result code as a protocol input; that is a synthetic adapter receipt for testing, not evidence that a real-world action occurred.

Denied actions do not advance logical state. Unsupported input returns the prior token exactly. No destructive action exists.
