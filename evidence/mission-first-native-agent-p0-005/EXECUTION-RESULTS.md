# P0-005 Execution Results

GitHub Actions executed the ATOM source through the production test pipeline: `compile_source_mxbc_v2` -> `decode_mxbc_v2` (strict decode and verifier) -> `run_mxbc_v2`.

The P0-005 tests passed with these asserted runtime return values:
- state=0, input=1 -> 110101 (next_state=1, action=101, status=1)
- state=0, input=2 -> 120201 (next_state=1, action=202, status=1)
- state=7, input=99 -> 790000 (next_state=7, action=900, status=0)
- state=0,input=1 followed by state=1,input=2 -> next_state 1 then 2

The runtime also returned a non-empty instruction trace and positive executed-instruction count. These values were observed by passing test assertions in the P0-005 GitHub Actions run, not inferred from a design-only simulation.
