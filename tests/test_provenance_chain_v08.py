"""Adversarial Source→AST→Semantic→Typed-IR→CFG→MXBC chain tests.

The v0.6 backend emits the MXBC before the v0.8 provenance gate runs, so the
gate is post-emission defense-in-depth. These tests assert that a build is
rejected when any dependent field, the build identity, or the stored chain
digest no longer matches the exact emitted artifact.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from mx.bytecode_v2 import decode_mxbc_v2, encode_mxbc_v2
from mx.control_flow_v2 import verify_cfg
from mx.semantic_identity_v08 import (
    SemanticIdentityError,
    analyze_identity_v08,
    canonical_deserialize,
    compile_source_v08,
    verify_provenance_chain_v08,
)


SOURCE = (
    "fn add(x: Int) -> Int { return x + 1 } "
    "fn main() -> Int { return add(41) }"
)

ALTERNATE_SOURCE = (
    "fn add(x: Int) -> Int { return x + 2 } "
    "fn main() -> Int { return add(41) }"
)

BRANCH_SOURCE = (
    "fn main(flag: Bool) -> Int {\n"
    "    if (flag) {\n"
    "        return 1\n"
    "    } else {\n"
    "        return 2\n"
    "    }\n"
    "}\n"
)


def _source_map_digest(core):
    """Recompute the v0.6 source-map digest over the core's current fields."""
    payload = {
        "source_sha256": core.source_sha256,
        "artifact_digest": core.artifact_digest,
        "entries": list(core.source_map),
    }
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return "ATOM.CFG.SOURCE.MAP.V06:" + hashlib.sha256(raw).hexdigest()


def _forge_mxbc_preserving_instruction_sequence(core, mutate):
    """Re-encode a mutated CFG and rebind every dependent core field.

    The mutation must preserve the instruction sequence (opcodes/positions) so
    the original source map still covers every decoded instruction; the forged
    core is otherwise internally consistent. This isolates the identity/chain
    checks from ordinary core self-consistency checks.
    """
    decoded, debug = decode_mxbc_v2(core.mxbc)
    forged_cfg = mutate(decoded)
    if not verify_cfg(forged_cfg):
        raise AssertionError("forged CFG failed verify_cfg")
    data = encode_mxbc_v2(forged_cfg, debug_records=debug)
    if decode_mxbc_v2(data)[0] != forged_cfg:
        raise AssertionError("re-encoded MXBC did not round-trip")
    forged = replace(
        core,
        mxbc=data,
        artifact_digest=hashlib.sha256(data).hexdigest(),
        verified_cfg=forged_cfg,
    )
    return replace(forged, source_map_digest=_source_map_digest(forged))


def _swap_branch_targets(program):
    def swap(block):
        if block.terminator.opcode != "BRANCH":
            return block
        taken, fallback = block.terminator.operand
        return replace(block, terminator=replace(block.terminator,
                                                operand=(fallback, taken)))
    return replace(program, functions=tuple(
        replace(function, blocks=tuple(swap(block) for block in function.blocks))
        for function in program.functions
    ))


def _replace_const_int(program, old, new):
    def rewrite(block):
        instructions = tuple(
            replace(instruction, operand=new)
            if instruction.opcode == "CONST_INT" and instruction.operand == old
            else instruction
            for instruction in block.instructions
        )
        return replace(block, instructions=instructions)
    return replace(program, functions=tuple(
        replace(function, blocks=tuple(rewrite(block) for block in function.blocks))
        for function in program.functions
    ))


class ProvenanceChainV08Tests(unittest.TestCase):
    def setUp(self):
        self.build = compile_source_v08(SOURCE, "en")

    def test_complete_chain_is_deterministic_and_vm_ready(self):
        first = verify_provenance_chain_v08(self.build)
        second = verify_provenance_chain_v08(self.build)
        self.assertTrue(first.startswith("ATOM.PROVENANCE.CHAIN.V08:"))
        self.assertEqual(first, second)
        self.assertEqual(self.build.core_build.verification, "MXBC_V2_VERIFIED")
        self.assertEqual(self.build.provenance_chain_digest, first)

    def test_build_identity_binds_semantic_model_artifact_and_source_map(self):
        build = self.build
        record = canonical_deserialize(build.identity.canonical, domain="Program")
        self.assertEqual(record["semantic_model"], build.core_build.semantic_model)
        identity = analyze_identity_v08(SOURCE, "en")
        self.assertEqual(build.identity.semantic_digest, identity.semantic_digest)
        self.assertEqual(build.identity.provenance_digest, identity.provenance_digest)
        self.assertEqual(build.identity.function_count,
                         len(build.core_build.semantic_model["functions"]))
        self.assertEqual(build.identity.artifact_digest, build.core_build.artifact_digest)
        self.assertEqual(build.identity.source_map_digest, build.core_build.source_map_digest)
        self.assertEqual(build.identity.artifact_digest,
                         hashlib.sha256(build.core_build.mxbc).hexdigest())

    def test_provenance_chain_digest_is_stored_and_deterministic(self):
        build = self.build
        self.assertTrue(build.provenance_chain_digest.startswith("ATOM.PROVENANCE.CHAIN.V08:"))
        self.assertEqual(build.provenance_chain_digest, verify_provenance_chain_v08(build))
        again = compile_source_v08(SOURCE, "en")
        self.assertEqual(again.provenance_chain_digest, build.provenance_chain_digest)
        self.assertEqual(again.core_build.artifact_digest, build.core_build.artifact_digest)
        self.assertEqual(again.identity.artifact_digest, build.identity.artifact_digest)

    def test_rejects_source_map_node_not_in_ast(self):
        core = self.build.core_build
        entries = list(core.source_map)
        entries[0] = dict(entries[0], node_id="AST.NODE.NOT.PRESENT")
        bad_core = replace(core, source_map=tuple(entries))
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_source_span_tampering(self):
        core = self.build.core_build
        entries = list(core.source_map)
        changed = dict(entries[0], source_span=dict(entries[0]["source_span"]))
        changed["source_span"]["start_utf8"] += 1
        entries[0] = changed
        bad_core = replace(core, source_map=tuple(entries))
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_typed_ir_entity_or_digest_mismatch(self):
        core = self.build.core_build
        typed = dict(core.typed_ir)
        typed["semantic_digest"] = "tampered"
        bad_core = replace(core, typed_ir=typed)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_missing_ast_provenance(self):
        core = self.build.core_build
        bad_core = replace(core, provenance=core.provenance[:-1])
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_accepts_exact_artifact_digest(self):
        import hashlib
        core = self.build.core_build
        self.assertEqual(core.artifact_digest, hashlib.sha256(core.mxbc).hexdigest())
        self.assertTrue(verify_provenance_chain_v08(self.build).startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"
        ))

    def test_rejects_modified_artifact_digest(self):
        core = self.build.core_build
        bad_core = replace(core, artifact_digest="0" * 64)
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_missing_artifact_digest(self):
        core = self.build.core_build
        bad_core = replace(core, artifact_digest=None)
        with self.assertRaisesRegex(SemanticIdentityError, "malformed artifact digest"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_malformed_artifact_digest_values(self):
        core = self.build.core_build
        for digest in ("", "a" * 63, "g" * 64, "A" * 64, 123):
            with self.subTest(digest=digest):
                bad_core = replace(core, artifact_digest=digest)
                with self.assertRaisesRegex(SemanticIdentityError, "malformed artifact digest"):
                    verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_valid_alternate_build_with_stale_artifact_digest(self):
        alternate = compile_source_v08(ALTERNATE_SOURCE, "en")
        original = self.build
        # Control: the alternate build is fully valid and verifies.
        self.assertTrue(verify_provenance_chain_v08(alternate).startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"
        ))
        # Every dependent field is consistent with the alternate MXBC: semantic
        # model, typed IR, provenance, verified CFG, source map, and the
        # source-map digest all belong to the alternate emission.
        stale = replace(alternate.core_build,
                        artifact_digest=original.core_build.artifact_digest)
        # artifact_digest is left stale from the original build. Recompute the
        # source-map digest over the stale digest it now carries, so the source
        # map remains internally consistent and the only remaining fault is
        # that the alternate MXBC bytes no longer hash to artifact_digest.
        stale = replace(stale, source_map_digest=_source_map_digest(stale))
        self.assertEqual(stale.artifact_digest, original.core_build.artifact_digest)
        self.assertNotEqual(stale.artifact_digest, hashlib.sha256(stale.mxbc).hexdigest())
        self.assertEqual(_source_map_digest(stale), stale.source_map_digest)
        self.assertEqual(decode_mxbc_v2(stale.mxbc)[0], stale.verified_cfg)
        self.assertEqual(len(stale.source_map), len(alternate.core_build.source_map))
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(alternate, core_build=stale))

    def test_rejects_forged_self_consistent_core_with_rebound_mxbc(self):
        branch_build = compile_source_v08(BRANCH_SOURCE, "en")
        forged = _forge_mxbc_preserving_instruction_sequence(
            branch_build.core_build, _swap_branch_targets
        )
        # The forged core is mutually consistent: artifact digest matches the
        # forged MXBC, decoded CFG equals verified_cfg, the source map still
        # covers every instruction, and the source-map digest is recomputed.
        self.assertEqual(forged.artifact_digest, hashlib.sha256(forged.mxbc).hexdigest())
        self.assertEqual(decode_mxbc_v2(forged.mxbc)[0], forged.verified_cfg)
        self.assertEqual(_source_map_digest(forged), forged.source_map_digest)
        self.assertEqual(len(forged.source_map), len(branch_build.core_build.source_map))
        self.assertEqual(forged.semantic_model, branch_build.core_build.semantic_model)
        # But it is not tied to the original build identity/source, so the
        # identity chain must reject it even though the core is self-consistent.
        with self.assertRaisesRegex(SemanticIdentityError,
                                    "build identity artifact digest does not match core MXBC"):
            verify_provenance_chain_v08(replace(branch_build, core_build=forged))

    def test_rejects_forged_constant_with_rebound_artifact(self):
        forged = _forge_mxbc_preserving_instruction_sequence(
            self.build.core_build,
            lambda program: _replace_const_int(program, 1, 2),
        )
        self.assertEqual(forged.artifact_digest, hashlib.sha256(forged.mxbc).hexdigest())
        self.assertEqual(decode_mxbc_v2(forged.mxbc)[0], forged.verified_cfg)
        self.assertEqual(_source_map_digest(forged), forged.source_map_digest)
        # The source map still points at the original IntLiteral(1) node, so
        # the semantic-model-to-CFG constant binding must reject the forged
        # MXBC even though every core digest is internally consistent.
        with self.assertRaisesRegex(SemanticIdentityError,
                                    "MXBC constant does not match AST literal value"):
            verify_provenance_chain_v08(replace(self.build, core_build=forged))

    def test_rejects_alternate_core_under_original_identity(self):
        alternate = compile_source_v08(ALTERNATE_SOURCE, "en")
        self.assertTrue(verify_provenance_chain_v08(alternate).startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"
        ))
        with self.assertRaisesRegex(SemanticIdentityError, "build identity"):
            verify_provenance_chain_v08(replace(self.build, core_build=alternate.core_build))

    def test_rejects_missing_or_malformed_dependent_digests(self):
        core = self.build.core_build
        for field in ("semantic_digest", "typed_ir_digest",
                      "provenance_digest", "source_map_digest"):
            for value in (None, 123, "not-a-digest"):
                with self.subTest(field=field, value=value):
                    bad_core = replace(core, **{field: value})
                    with self.assertRaises(SemanticIdentityError):
                        verify_provenance_chain_v08(replace(self.build, core_build=bad_core))
        with self.assertRaisesRegex(SemanticIdentityError, "missing or malformed MXBC bytes"):
            verify_provenance_chain_v08(replace(self.build, core_build=replace(core, mxbc=None)))

    def test_analyze_identity_wraps_backend_errors_in_declared_type(self):
        for source in ("fn main() -> Int { return true }",
                       "fn recur(x: Int) -> Int { return recur(x) }"):
            with self.subTest(source=source), self.assertRaises(SemanticIdentityError):
                analyze_identity_v08(source, "en")

    def test_compile_source_wraps_backend_errors_in_declared_type(self):
        with self.assertRaises(SemanticIdentityError) as ctx:
            compile_source_v08("fn main() -> Int { return true }", "en")
        self.assertIn("expected Int", str(ctx.exception))

    def test_rejects_build_missing_identity(self):
        with self.assertRaisesRegex(SemanticIdentityError, "missing its semantic identity"):
            verify_provenance_chain_v08(replace(self.build, identity=None))

    def test_rejects_malformed_identity_canonical(self):
        bad_identity = replace(self.build.identity, canonical=b"not canonical json")
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, identity=bad_identity))

    def test_malformed_provenance_shapes_use_declared_error(self):
        core = self.build.core_build
        for changes in ({"provenance": None}, {"source_map": None}):
            with self.subTest(changes=changes):
                bad_core = replace(core, **changes)
                with self.assertRaises(SemanticIdentityError):
                    verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_mxbc_integrity_tampering(self):
        core = self.build.core_build
        damaged = bytearray(core.mxbc)
        damaged[-1] ^= 0x01
        bad_core = replace(core, mxbc=bytes(damaged))
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))


class AtomCClITests(unittest.TestCase):
    CLI = Path(__file__).resolve().parents[1] / "tools" / "atomc_v08.py"

    def _run(self, source, *args):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.atom"
            path.write_text(source, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(self.CLI), str(path), *args],
                capture_output=True, text=True,
            )

    def test_cli_accepts_valid_source_and_reports_chain_digest(self):
        proc = self._run(SOURCE, "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        report = json.loads(proc.stdout)
        self.assertTrue(report["provenance_chain_digest"].startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"
        ))
        self.assertEqual(report["verification"], "MXBC_V2_VERIFIED")
        self.assertEqual(report["identity_artifact_digest"], report["mxbc_sha256"])

    def test_cli_rejects_recursion_with_exit_1_and_no_traceback(self):
        proc = self._run("fn recur(x: Int) -> Int { return recur(x) }\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("rejected by the v0.8 entry point", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr + proc.stdout)

    def test_cli_rejects_semantic_error_with_exit_1_and_no_traceback(self):
        proc = self._run("fn main() -> Int { return true }\n")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("rejected by the v0.8 entry point", proc.stderr)
        self.assertNotIn("Traceback", proc.stderr + proc.stdout)

    def test_cli_missing_file_returns_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.atom"
            proc = subprocess.run(
                [sys.executable, str(self.CLI), str(missing)],
                capture_output=True, text=True,
            )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("source file not found", proc.stderr)


if __name__ == "__main__":
    unittest.main()
