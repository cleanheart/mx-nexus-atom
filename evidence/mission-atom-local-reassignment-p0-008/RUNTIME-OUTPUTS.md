# P0-008 Runtime Outputs

Example: examples/local_assignment_p008.atom

The automated integration helper performs:
ATOM source -> Parser -> Semantic Analysis -> CFG lowering and verification -> MXBC v2.0 encode -> MXBC v2.0 decode/verification -> run_mxbc_v2 VM.

Observed values are asserted in tests/test_local_assignment_p008.py:
- main(start=5): let total = start; total = total + 7; return total -> 12.
- if(flag=true): local value changes from 1 to 20 -> 20.
- if(flag=false): local value changes from 1 to 30 -> 30.
- Bool local false -> true -> true.

The CI log confirms the relevant end-to-end test methods passed. The test suite does not print a separate CLI transcript of these values; the values above are the test assertions against actual VM return values, not a manually invented console transcript.
