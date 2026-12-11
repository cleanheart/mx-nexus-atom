"""Reproduce #35 graph-hardening malformed-input TypeError leaks at d0e46a08.

Run from the PR #35 head worktree:
    PYTHONPATH=. python reports/audits/repro35_graph.py

Expected: all three cases RAISED TypeError. This contradicts the module
docstring's 'never raises a built-in TypeError'. Historical merged-#35 gap.
"""
from mx.graph_hardening_v08 import strongly_connected_components, reject_recursive_graph

for fn, args in [
    (strongly_connected_components, (3, None)),
    (strongly_connected_components, (3, 5)),
    (reject_recursive_graph, (3, None)),
]:
    try:
        print(fn.__name__, args, "->", fn(*args))
    except Exception as exc:
        print(fn.__name__, args, "RAISED", type(exc).__name__, str(exc))
