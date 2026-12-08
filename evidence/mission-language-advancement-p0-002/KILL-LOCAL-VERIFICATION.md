# KILL_LOCAL — Runtime and verifier evidence

Owner semantics: frozen MXBC v2.0 §5:
- Runtime instruction is a deterministic concrete-state no-op.
- Concrete local values and operand stack are unchanged.
- Verifier removes the local slot from its abstract initialized set.
- A later STORE_LOCAL reinitializes the abstract slot.

## Runtime implementation

File: `mx/runtime_mxbc_v2.py`, final commit `6dea33cc6f1999b0c0020c4a0db2205261e532d7`.

The VM routes KILL_LOCAL to `_kill_local_noop(locals_, slot)`, which performs no mutation. The execution path does not pop or push the operand stack for KILL_LOCAL.

## Regression assertions and exact-SHA results

| Requirement | Test | Assertion | Result |
|---|---|---|---|
| Concrete local value preservation | `test_kill_local_preserves_concrete_local_value` | Start with `[73]`; call runtime no-op; assert return is None, list remains `[73]`, and slot 0 remains 73 | PASS |
| Operand stack preservation | `test_kill_local_preserves_runtime_operand_stack` | Execute CONST 5 / STORE_LOCAL 0 / CONST 42 / KILL_LOCAL 0 / RETURN; assert result is 42 and trace contains KILL_LOCAL | PASS |
| Abstract initialized bit cleared | `test_kill_local_ends_initialization` | STORE_LOCAL 0 then KILL_LOCAL 0 then LOAD_LOCAL 0 must raise CFGValidationError matching `uninitialized` | PASS |
| LOAD_LOCAL rejection after KILL_LOCAL | Same rejection test | Explicit `assertRaisesRegex` around `verify_cfg(program)` | PASS |
| STORE_LOCAL reinitializes after KILL_LOCAL | `test_kill_local_then_store_reinitializes_local` | STORE_LOCAL 0 / KILL_LOCAL 0 / STORE_LOCAL 0 / LOAD_LOCAL 0 / RETURN; assert `verify_cfg(program)` is True | PASS |

All five assertions were observed in successful exact-SHA CI run [47967456441](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967456441). The log explicitly reports both verifier tests and both runtime tests as `ok`.
