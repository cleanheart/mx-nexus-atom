# P0-004 Source Demonstrations

All six inputs are checked-in ATOM source files under `examples/`.

| Case | Source file | Expected | Semantic result |
|---|---|---|---|
| A — Nested Scope | p004_case_a_nested_scope.atom | ACCEPT | Nested local visible inside its block |
| B — Local Scope Escape | p004_case_b_scope_escape_invalid.atom | REJECT | Unknown local 'secret', exact span |
| C — Branch Isolation | p004_case_c_branch_isolation_invalid.atom | REJECT | Left-arm local invisible in right arm |
| D — Independent Branch Locals | p004_case_d_independent_branch_locals.atom | ACCEPT | Separate locals and valid return paths |
| E — Nested Branch Lifetime | p004_case_e_nested_branch_lifetime.atom | ACCEPT | Nested local read before block exit |
| F — Invalid Nested Escape | p004_case_f_nested_escape_invalid.atom | REJECT | Nested local unavailable in parent block |

Valid cases A, D and E are compiled to MXBC v2.0, decoded/strict-verified and executed with Bool inputs. Expected runtime values are asserted in the P0-004 test module.

Additional source-level cleanup demonstration verifies two KILL_LOCAL markers at normal branch exits and no post-RETURN cleanup instruction.
