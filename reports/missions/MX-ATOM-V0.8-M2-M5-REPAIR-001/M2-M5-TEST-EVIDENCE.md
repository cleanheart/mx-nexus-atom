# M2/M5 Test Evidence

**Status:** PENDING — CI has not yet been inspected for the final mission branch SHA.

## Required commands

The repository workflow is configured to run:

```bash
python -m unittest discover -s tests -v
python -m unittest tests.test_provenance_chain_v08 -v
python -m unittest tests.test_for_loop_p010 -v
python -m unittest tests.test_language_v2 -v
python -m unittest tests.test_execution_v2 -v
python -m unittest tests.test_bytecode -v
python -m unittest tests.test_control_flow_compiler_v2 tests.test_control_flow_v2 -v
python -m unittest tests.test_execution_v2.ATOMV2ExecutionTests.test_v01_execution_remains_unchanged tests.test_bytecode -v
python -m unittest tests.test_mxbc_v2_contract -v
```

## Results

| Suite | Count | Failures | Exit code | Evidence |
|---|---:|---:|---:|---|
| M2 focused | PENDING | PENDING | PENDING | CI pending |
| M5 focused | PENDING | PENDING | PENDING | CI pending |
| Full repository | PENDING | PENDING | PENDING | CI pending |
| V0.1 regression | PENDING | PENDING | PENDING | CI pending |
| Frozen MXBC v2 contract | PENDING | PENDING | PENDING | CI pending |

No local repository tests were run in ChatGPT's container. The container could not clone GitHub due DNS/network resolution failure. This does not imply the user's Windows environment is unavailable.

After CI completes, this file must be updated with exact commit SHA, event, run ID, job ID, each step conclusion, test count, failure count and exit code.
