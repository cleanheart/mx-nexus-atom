# P0-003 Test Results

Status: NOT YET EXECUTED ON FINAL SHA.

New focused cases:
- both branches initialize: expected ACCEPT;
- one branch kills: expected REJECT;
- reinitialize after join: expected ACCEPT;
- nested branch joins: expected ACCEPT;
- loop back-edge convergence: expected ACCEPT;
- loop back-edge with unsafe exit: expected REJECT;
- source-to-MXBC-to-runtime: expected result 42;
- invalid source Int condition: expected semantic rejection.

Test counts, pass/fail/skip totals and failure logs will be recorded only from GitHub Actions for the final commit SHA. Previous mission test counts are not reused.
