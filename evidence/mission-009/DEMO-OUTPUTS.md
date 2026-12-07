# Mission 009 — Five Executable Demo Outputs

Full console output is stored in the CI artifact under `five-demos.txt`.

1. **Demo A — Local Access Defense**
   - Negative index: `MXBCV2RuntimeError: Invalid local slot`
   - Boolean index: `MXBCV2RuntimeError: Invalid local slot`
   - Actual Bool / declared Int: `MXBCV2RuntimeError: Local value has wrong declared type`
   - Uninitialized read: `MXBCV2RuntimeError: Read of uninitialized local`

2. **Demo B — Runtime Consistency**
   - CFG Runtime and MXBC Runtime both rejected a forged negative local slot.
   - Both produced `Invalid local slot`.
   - Console: `Contract comparison: MATCH — Invalid local slot`.

3. **Demo C — Forged Bytecode**
   - Unsupported version: `MXBCV2Error: Unsupported MXBC version or magic`
   - Digest mutation: `MXBCV2Error: Integrity verification failed`
   - Runtime refused the damaged artifact with the same integrity error.

4. **Demo D — Call and Return Safety**
   - Wrong arity: `MXBCV2RuntimeError: Wrong argument count for 'callee'`
   - Wrong argument type: `MXBCV2RuntimeError: Argument 0 of 'callee' has wrong type`
   - Wrong return type: `MXBCV2RuntimeError: Return value has wrong type`

5. **Demo E — Stack and CFG Safety**
   - Stack depth 1024: ACCEPTED; result 1.
   - Stack depth 1025: `MXBCV2RuntimeError: Maximum operand stack depth 1024 exceeded`
   - Invalid branch target: `CFGValidationError: Missing target block 99 in main`
   - Stack join mismatch: `CFGValidationError: Incompatible stack/local state at join main:3`

All five demonstrations completed successfully in the exact-SHA CI run.
