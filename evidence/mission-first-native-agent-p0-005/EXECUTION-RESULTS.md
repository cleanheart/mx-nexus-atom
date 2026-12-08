# P0-005 Execution Results

Expected test vectors from the source-level contract:
- state=0, input=1 -> packed 110101 -> next_state=1, action=101, status=1
- state=0, input=2 -> packed 120201 -> next_state=1, action=202, status=1
- state=7, input=99 -> packed 790000 -> next_state=7, action=900, status=0
- state=0,input=1 followed by state=1,input=2 -> next state 1 then 2

These are acceptance vectors encoded in tests. They are not claimed as observed runtime outputs until GitHub Actions executes the P0-005 commit.
