"""Reproduce the #35 guard-not-wired issue at d0e46a08.

Run from the PR #35 head worktree:
    PYTHONPATH=. python reports/audits/repro35_guard_not_wired.py

Expected: BUILD_VERIFICATION: MXBC_V2_VERIFIED
          GUARD_INVOCATIONS: 0
This is historical: #36 wires/uses the guard path differently and adds
identity-digest binding, but the #35 enforcement gap remains documented.
"""
import mx.graph_hardening_v08 as g
import mx.semantic_identity_v08 as m

calls = []
original = g.validate_instruction_provenance


def guarded(*args, **kwargs):
    calls.append((args, kwargs))
    return original(*args, **kwargs)


g.validate_instruction_provenance = guarded

build = m.compile_source_v08("fn main() -> Int { return 6 * 7 }")
print("BUILD_VERIFICATION:", build.core_build.verification)
print("GUARD_INVOCATIONS:", len(calls))
