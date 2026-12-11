from dataclasses import replace
from mx.semantic_identity_v08 import (
    compile_source_v08,
    verify_provenance_chain_v08,
    _compute_provenance_chain_digest_v08,
)

SOURCE = (
    "fn add(x: Int) -> Int { return x + 1 } "
    "fn main() -> Int { return add(41) }"
)

build = compile_source_v08(SOURCE, "en")
original_chain = build.provenance_chain_digest
print("ORIGINAL_ACCEPT:", verify_provenance_chain_v08(build))

forged_identity = replace(
    build.identity,
    semantic_digest="ATOM.SEMANTIC.V1:" + "0" * 64,
    provenance_digest="ATOM.PROVENANCE.V1:" + "1" * 64,
)
forged_build = replace(build, identity=forged_identity)
forged_build = replace(
    forged_build,
    provenance_chain_digest=_compute_provenance_chain_digest_v08(forged_build),
)
print("FORGED_CHAIN:", forged_build.provenance_chain_digest)
print("FORGED_ACCEPT:", verify_provenance_chain_v08(forged_build))
