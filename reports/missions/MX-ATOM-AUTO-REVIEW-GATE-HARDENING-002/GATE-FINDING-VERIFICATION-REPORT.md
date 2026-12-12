# Finding Identity and Verification Report

Each finding receives a deterministic SHA-256 over canonical JSON content, including severity, file/range, reviewed SHA, reproduction, expected/actual behavior, root cause, correction and regression test.

A verification record must bind:
- finding ID;
- canonical content SHA-256;
- reviewer identity;
- reviewed SHA;
- verification SHA;
- verified reproduction and repair statuses;
- test name and associated CI run ID.

A verification record for another reviewer, content hash or SHA does not satisfy the binding. Duplicate verification records are reported. Duplicate Finding IDs, same-content findings and severity disagreements are detected separately. The gate fails closed when the required verification tuple is absent.

The final CI ran the evaluator regression suite successfully. The test fixtures use deterministic test identities; they are not evidence that live provider identities have been verified.
