"""Reproduce the #34 M5 cross-source constant swap at fc25c9db.

Run from the PR #34 head worktree:
    PYTHONPATH=. python reports/audits/repro34_m5_cross_source.py

Expected:
  ORIGINAL_ACCEPT: ATOM.PROVENANCE.CHAIN.V08:34ff9a38...
  FORGED_ACCEPT: ATOM.PROVENANCE.CHAIN.V08:32af12ef5ff1ab05883d3aea2d2a82901ef210d3dde5a5334d990d872280320d

This is historical: #36 rejects the same forgery with
'MXBC constant does not match AST literal value'.
"""
import hashlib
import json
from dataclasses import replace

from mx.semantic_identity_v08 import compile_source_v08, verify_provenance_chain_v08


def source_map_digest(source_sha256, artifact_digest, entries):
    payload = {
        "source_sha256": source_sha256,
        "artifact_digest": artifact_digest,
        "entries": list(entries),
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return "ATOM.CFG.SOURCE.MAP.V06:" + hashlib.sha256(raw).hexdigest()


honest = compile_source_v08("fn main() -> Int { return 42 + (7) }")
other = compile_source_v08("fn main() -> Int { return 41 + (7) }")

core = honest.core_build
other_core = other.core_build
new_digest = source_map_digest(core.source_sha256, other_core.artifact_digest, core.source_map)
new_core = replace(
    core,
    mxbc=other_core.mxbc,
    artifact_digest=other_core.artifact_digest,
    verified_cfg=other_core.verified_cfg,
    source_map_digest=new_digest,
)
forged_build = replace(honest, core_build=new_core)

print("ORIGINAL_ACCEPT:", verify_provenance_chain_v08(honest))
print("FORGED_ACCEPT:", verify_provenance_chain_v08(forged_build))
