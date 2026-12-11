"""Reproduce the V0.7 1500-function acyclic-chain RecursionError.

Run from the repository root (with the PR head checked out):
    PYTHONPATH=. python reports/audits/repro33_chain.py

Expected at 0f8480e...: V07_1500_CHAIN RAISED RecursionError...
This is a robustness gap, not a recursion policy gap: the chain is acyclic.
"""
from mx.semantic_core_v07 import compile_source_v07

lines = [f"fn f{i}(x: Int) -> Int {{ return f{i+1}(x) }}" for i in range(1499)]
lines.append("fn f1499(x: Int) -> Int { return 0 }")
lines.append("fn main() -> Int { return f0(1) }")
source = " ".join(lines)
try:
    build = compile_source_v07(source, "en")
    print("V07_1500_CHAIN ACCEPTED", build.verification)
except Exception as exc:
    print("V07_1500_CHAIN RAISED", type(exc).__name__, str(exc)[:300])
