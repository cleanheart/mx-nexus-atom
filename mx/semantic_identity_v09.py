"""ATOM v0.9 stable semantic identity and bounded recursive compilation.

The frozen MXBC v2.0 numeric Function ID remains an artifact-local locator.
Stable source identity is carried by deterministic backend symbols and a
strict source/artifact-bound identity manifest.
"""
from .identity_binding_v09 import (
    IdentityBindingError, SemanticIdentityV09, SemanticBuildV09,
    V09_RECURSION_POLICY, analyze_source_identity,
    compile_source_v09, execute_source_v09, verify_identity_binding_v09,
)

SemanticIdentityError = IdentityBindingError


def analyze_identity_v09(source: str, language: str = "en") -> SemanticIdentityV09:
    analysis = analyze_source_identity(source, language)
    identities = tuple(
        ("Function", item["stable_function_id"])
        for item in sorted(analysis["functions"], key=lambda x: x["stable_function_id"])
    )
    return SemanticIdentityV09(
        canonical=analysis["canonical"],
        semantic_digest=analysis["semantic_digest"],
        provenance_digest="",
        identities=identities,
        call_edges=analysis["call_edges"],
        function_names=analysis["function_names"],
        graph_components=analysis["graph_components"],
        recursive_components=analysis["recursive_components"],
        call_occurrences=analysis["call_occurrences"],
    )
