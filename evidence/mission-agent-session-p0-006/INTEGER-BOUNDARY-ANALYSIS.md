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

The largest legal token under the defined field ranges is:
1,000,000,000,000,000 + 999,999,000,000,000 + 990,000,000 + 2,020,000 + 1,000 + 2 = 2,000,000,992,021,002? 
This exceeds the intended 2e15 token ceiling, so the sequence/state/action field composition must be evaluated with the exact quotient/remainder layout. The current implementation's sequence extraction uses modulo 1,000,000, and the packed lower fields add less than 1e9; the token remains below 2e15 only when the maximum sequence is reduced to 999,998. The implementation and tests must enforce that exact bound before claiming the protocol range is valid.
