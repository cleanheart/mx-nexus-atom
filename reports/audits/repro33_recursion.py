"""Reproduce PR #33 recursion behavior at the audited head.

Run from the repository root (with the PR head checked out):
    PYTHONPATH=. python reports/audits/repro33_recursion.py

Expected at 0f8480e...:
  v07 REJECTED <SemanticIdentityError...>
  v06 ACCEPTED_RECURSION MXBC_V2_VERIFIED
  V07_1500_CHAIN RAISED RecursionError...
This demonstrates that V0.7 recursion rejection is wrapper-only and that the
V0.7 recursive DFS crashes on a valid 1500-function acyclic chain.
"""
from mx.semantic_core_v07 import compile_source_v07
from mx.semantic_core_v06 import compile_source_v06

recursive = "fn recur(x: Int) -> Int { return recur(x) }"
for name, fn in [("v07", compile_source_v07), ("v06", compile_source_v06)]:
    try:
        build = fn(recursive, "en")
        print(name, "ACCEPTED_RECURSION", build.verification)
    except Exception as exc:
        print(name, "REJECTED", type(exc).__name__, str(exc)[:200])

lines = [f"fn f{i}(x: Int) -> Int {{ return f{i+1}(x) }}" for i in range(1500)]
lines.append("fn main() -> Int { return f0(1) }")
source = " ".join(lines)
try:
    build = compile_source_v07(source, "en")
    print("V07_1500_CHAIN ACCEPTED", build.verification)
except Exception as exc:
    print("V07_1500_CHAIN RAISED", type(exc).__name__, str(exc)[:300])
