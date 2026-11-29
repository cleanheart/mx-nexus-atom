# MX Int contract v0.1

For the existing SUM_EVEN operation only, each input is an exact mathematical integer in [-10^15, 10^15], excluding booleans. A list contains at most 10,000 items. Select every even integer in original order, including zero and negative values. Sum exactly, with empty sum zero. The result lies in [-10^19, 10^19], inclusive, and is even. Signed 64-bit arithmetic and binary64 JSON number consumers cannot represent every valid result exactly. Future adapters must preserve exact values (e.g. canonical decimal strings with explicit Int type), not silently round or wrap. This is a proposed adapter contract, not an implemented wire format. Python is the reference bootstrap only.

Evidence: mx/semantics.py and tests/test_int_precision_research.py. No new operation or linguistic claim is introduced.
