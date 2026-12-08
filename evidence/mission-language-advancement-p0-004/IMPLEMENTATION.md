# P0-004 Implementation

Changed compiler components:
- `mx/ast_v2.py`: immutable SourceSpan and optional span fields across AST node records.
- `mx/parser_v2.py`: captures expression, declaration, block, function and program spans; maps source character positions to UTF-8 byte offsets.
- `mx/typecheck_v2.py`: explicit child lexical environments; structured TypeCheckError with category and source span; source-fragment/caret renderer.
- `mx/bytecode_v2.py`: filename-aware source compilation; attaches formatted semantic diagnostic context without changing MXBC v2.0 encoding.
- `tests/test_source_scope_p0_004.py`: six requested source cases, UTF-8 span assertions, KILL_LOCAL and return-path checks, and end-to-end compile/execute tests.
- `examples/p004_case_*.atom`: six real source fixtures.

No changes were made to the frozen MXBC binary contract. P0-003 CFG must-analysis remains in the parent branch and is inherited by this branch.
