# Integer Boundary Analysis

The v0.2 reference runtime uses checked signed 64-bit integers:
- INT_MIN = -9,223,372,036,854,775,808
- INT_MAX = 9,223,372,036,854,775,807

Runtime arithmetic is checked; overflow raises a runtime error. MXBC v2.0 execution also enforces checked Int values. No arbitrary-precision integer assumption is made.

The protocol constrains the token to [1,000,000,000,000,000, 2,000,000,000,000,000). Field bounds:
- sequence <= 999,999
- state <= 99
- action in {0,101,202,900}
- authorization in {0,1}
- result in {0,1,2}

The maximum legal token is:
1,000,000,000,000,000 + 999,999,000,000,000 + 990,000,000 + 2,020,000 + 1,000 + 2 = 1,999,999,992,021,002.

This is below the protocol ceiling 2,000,000,000,000,000 and far below INT_MAX. The sequence-exhaustion guard rejects sequence 999,999 before incrementing it. A token whose sequence field is 1,000,000 reaches the next top-level version range and is rejected as invalid. Separate runtime overflow coverage confirms checked signed-64-bit arithmetic remains enforced.
