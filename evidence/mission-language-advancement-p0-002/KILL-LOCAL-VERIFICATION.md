# KILL_LOCAL — Runtime and verifier evidence

Owner semantics are taken from frozen MXBC v2.0 §5 and the recorded Owner Decision:
- Runtime instruction is a deterministic concrete-state no-op.
- Concrete local values and operand stack are unchanged.
- Verifier removes the local slot from its abstract initialized set.
- A later STORE_LOCAL reinitializes the abstract slot.

## Runtime implementation

File: `mx/runtime_mxbc_v2.py`

The VM routes KILL_LOCAL to `_kill_local_noop(locals_, slot)`, which performs no mutation. The execution path does not pop or push the operand stack for KILL_LOCAL.

## Regression assertions

| Requirement | Test | Assertion | Result |
|---|---|---|---|
| Concrete local value preservation | `test_kill_local_preserves_concrete_local_value` | Start with `[73]`; call runtime no-op; assert return is None, list still equals `[73]`, and slot 0 remains 73 | Awaiting exact-SHA CI |
| Operand stack preservation | `test_kill_local_preserves_runtime_operand_stack` | Execute verified program with CONST 5 / STORE_LOCAL 0 / CONST 42 / KILL_LOCAL 0 / RETURN; assert result is 42 and trace contains KILL_LOCAL | Awaiting exact-SHA CI |
| Abstract initialized bit cleared | `test_kill_local_ends_initialization` | STORE_LOCAL 0 then KILL_LOCAL 0 then LOAD_LOCAL 0 must raise CFGValidationError matching `uninitialized` | Awaiting exact-SHA CI |
| LOAD_LOCAL rejection after KILL_LOCAL | Same rejection test | Explicit `assertRaisesRegex` around `verify_cfg(program)` | Awaiting exact-SHA CI |
| STORE_LOCAL reinitializes after KILL_LOCAL | `test_kill_local_then_store_reinitializes_local` | STORE_LOCAL 0 / KILL_LOCAL 0 / STORE_LOCAL 0 / LOAD_LOCAL 0 / RETURN; assert `verify_cfg(program)` is True | Awaiting exact-SHA CI |

The concrete-value test calls the same no-op helper used by the VM. The stack test executes the actual MXBC runtime. The verifier tests exercise the CFG verifier directly. These are separate assertions; no single test is used as a proxy for all requirements.
