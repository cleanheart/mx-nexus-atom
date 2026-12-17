"""Adversarial artifact mutation and differential tests for ATOM v0.9."""
import copy
import hashlib
import json
import unittest
from dataclasses import replace

from mx.semantic_identity_v09 import compile_source_v09
from mx.identity_binding_v09 import IdentityBindingError, verify_identity_binding_v09
from mx.bytecode_v2 import decode_mxbc_v2, encode_mxbc_v2
from mx.control_flow_v2 import BasicBlock
from mx.ir_v2 import Instruction
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError, run_mxbc_v2
from mx.reference_interpreter_v09 import ReferenceTrap, interpret_source_v09


def _rehash(manifest, artifact):
    manifest = copy.deepcopy(manifest)
    manifest["mxbc_sha256"] = hashlib.sha256(artifact).hexdigest()
    payload = dict(manifest)
    payload.pop("manifest_sha256", None)
    manifest["manifest_sha256"] = hashlib.sha256(json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")).hexdigest()
    return manifest


class AdversarialArtifactDifferentialTests(unittest.TestCase):
    def _reject_mutation(self, source, mutate, entry="main"):
        build = compile_source_v09(source, entry=entry)
        decoded, debug = decode_mxbc_v2(build.core_build.mxbc)
        changed = mutate(decoded, build)
        try:
            artifact = encode_mxbc_v2(changed, debug_records=debug)
        except Exception:
            return "REJECTED_BY_ENCODER"
        manifest = _rehash(build.identity_manifest, artifact)
        with self.assertRaises(IdentityBindingError):
            verify_identity_binding_v09(source, artifact, manifest, entry=entry)
        return "REJECTED_BY_SEMANTIC_VERIFIER"

    def _map_function(self, program, build, source_name, edit):
        symbols = {item["source_qualified_name"]: item["backend_symbol"]
                   for item in build.identity_manifest["functions"]}
        target = symbols[source_name]
        functions = tuple(edit(fn) if fn.name == target else fn
                          for fn in program.functions)
        return replace(program, functions=functions)

    def test_call_target_substitution(self):
        source = """
fn left() -> Int { return 11 }
fn right() -> Int { return 22 }
fn main() -> Int { return left() }
"""
        def mutate(program, build):
            symbols = {x["source_qualified_name"]: x["backend_symbol"]
                       for x in build.identity_manifest["functions"]}
            def edit(fn):
                blocks = []
                for block in fn.blocks:
                    ins = tuple(Instruction(i.opcode, (symbols["right"], 0))
                                if i.opcode == "CALL" else i
                                for i in block.instructions)
                    blocks.append(replace(block, instructions=ins))
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_opcode_and_constant_operand_substitution(self):
        source = "fn main() -> Int { return 9 + 4 }\n"
        def mutate(program, _build):
            def edit(fn):
                blocks = []
                for block in fn.blocks:
                    ins = tuple(
                        Instruction("SUB", None) if i.opcode == "ADD"
                        else Instruction("CONST_INT", i.operand + 1)
                        if i.opcode == "CONST_INT" and i.operand == 4 else i
                        for i in block.instructions
                    )
                    blocks.append(replace(block, instructions=ins))
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, _build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_parameter_local_slot_substitution(self):
        source = "fn main(x: Int, y: Int) -> Int { return x + y }\n"
        def mutate(program, build):
            def edit(fn):
                blocks = tuple(replace(b, instructions=tuple(
                    Instruction(i.opcode, 1) if i.opcode == "LOAD_LOCAL" and i.operand == 0 else i
                    for i in b.instructions)) for b in fn.blocks)
                return replace(fn, blocks=blocks)
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_branch_target_substitution(self):
        source = """
fn main(flag: Bool) -> Int {
  if (flag) { return 1 } else { return 2 }
}
"""
        def mutate(program, build):
            def edit(fn):
                blocks = list(fn.blocks)
                for index, block in enumerate(blocks):
                    if block.terminator.opcode == "BRANCH":
                        a, b = block.terminator.operand
                        blocks[index] = replace(block, terminator=Instruction("BRANCH", (a, a)))
                        break
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_jump_target_substitution(self):
        source = """
fn main(n: Int) -> Int {
  let i: Int = 0
  while (i < n) { i = i + 1 }
  return i
}
"""
        def mutate(program, build):
            def edit(fn):
                blocks = list(fn.blocks)
                for index, block in enumerate(blocks):
                    if block.terminator.opcode == "JUMP":
                        blocks[index] = replace(block, terminator=Instruction("JUMP", 0))
                        break
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_terminator_mutation(self):
        source = "fn main() -> Int { return 5 }\n"
        def mutate(program, build):
            def edit(fn):
                blocks = list(fn.blocks)
                last = blocks[-1]
                blocks[-1] = replace(last, terminator=Instruction("JUMP", last.block_id))
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_basic_block_removal_and_duplication(self):
        source = """
fn main(flag: Bool) -> Int {
  if (flag) { return 1 } else { return 2 }
}
"""
        def remove(program, build):
            return self._map_function(program, build, "main",
                lambda fn: replace(fn, blocks=fn.blocks[:-1]))
        def duplicate(program, build):
            return self._map_function(program, build, "main",
                lambda fn: replace(fn, blocks=fn.blocks + (fn.blocks[-1],)))
        self.assertIn("REJECTED", self._reject_mutation(source, remove))
        self.assertIn("REJECTED", self._reject_mutation(source, duplicate))

    def test_entry_function_substitution(self):
        source = """
fn helper() -> Int { return 3 }
fn main() -> Int { return 7 }
"""
        build = compile_source_v09(source, entry="main")
        decoded, debug = decode_mxbc_v2(build.core_build.mxbc)
        symbols = {x["source_qualified_name"]: x["backend_symbol"]
                   for x in build.identity_manifest["functions"]}
        artifact = encode_mxbc_v2(replace(decoded, entry=symbols["helper"]), debug_records=debug)
        manifest = _rehash(build.identity_manifest, artifact)
        with self.assertRaises(IdentityBindingError):
            verify_identity_binding_v09(source, artifact, manifest, entry="main")

    def test_duplicate_call_occurrence_removal(self):
        source = """
fn helper(n: Int) -> Int { return n + 1 }
fn main() -> Int { return helper(1) + helper(2) }
"""
        def mutate(program, build):
            def edit(fn):
                blocks = []
                removed = False
                for block in fn.blocks:
                    ins = []
                    for item in block.instructions:
                        if item.opcode == "CALL" and not removed:
                            removed = True
                            continue
                        ins.append(item)
                    blocks.append(replace(block, instructions=tuple(ins)))
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_recursive_scc_and_cross_scc_call_mutations(self):
        source = """
fn a(n: Int) -> Int { if (n == 0) { return 1 } else { return b(n - 1) } }
fn b(n: Int) -> Int { if (n == 0) { return 2 } else { return a(n - 1) } }
fn c(n: Int) -> Int { if (n == 0) { return 3 } else { return d(n - 1) } }
fn d(n: Int) -> Int { if (n == 0) { return 4 } else { return c(n - 1) } }
fn main() -> Int { return a(1) }
"""
        def mutate(program, build):
            symbols = {x["source_qualified_name"]: x["backend_symbol"]
                       for x in build.identity_manifest["functions"]}
            def edit(fn):
                blocks = []
                for block in fn.blocks:
                    ins = tuple(Instruction(i.opcode, (symbols["c"], 1))
                                if i.opcode == "CALL" else i
                                for i in block.instructions)
                    blocks.append(replace(block, instructions=ins))
                return replace(fn, blocks=tuple(blocks))
            return self._map_function(program, build, "b", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_disconnected_function_body_mutation(self):
        source = """
fn isolated() -> Int { return 90 }
fn main() -> Int { return 1 }
"""
        def mutate(program, build):
            def edit(fn):
                blocks = tuple(replace(b, instructions=tuple(
                    Instruction(i.opcode, 91) if i.opcode == "CONST_INT" else i
                    for i in b.instructions)) for b in fn.blocks)
                return replace(fn, blocks=blocks)
            return self._map_function(program, build, "isolated", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, mutate))

    def test_malformed_operand_and_missing_instruction(self):
        source = "fn main() -> Int { return 1 + 2 }\n"
        def malformed(program, build):
            def edit(fn):
                blocks = tuple(replace(b, instructions=tuple(
                    Instruction("LOAD_LOCAL", "not-a-slot") if i.opcode == "CONST_INT" else i
                    for i in b.instructions)) for b in fn.blocks)
                return replace(fn, blocks=blocks)
            return self._map_function(program, build, "main", edit)
        def missing(program, build):
            def edit(fn):
                blocks = tuple(replace(b, instructions=b.instructions[1:])
                               for b in fn.blocks)
                return replace(fn, blocks=blocks)
            return self._map_function(program, build, "main", edit)
        self.assertIn("REJECTED", self._reject_mutation(source, malformed))
        self.assertIn("REJECTED", self._reject_mutation(source, missing))

    def test_runtime_resource_exhaustion_is_fail_closed(self):
        source = """
fn down(n: Int) -> Int {
  if (n == 0) { return 0 } else { return down(n - 1) }
}
fn main() -> Int { return down(30) }
"""
        with self.assertRaises(ReferenceTrap):
            interpret_source_v09(source, entry="main", max_call_depth=4)
        build = compile_source_v09(source, entry="main")
        with self.assertRaises(MXBCV2RuntimeError):
            run_mxbc_v2(build.core_build.mxbc, max_call_depth=4)

    def test_malformed_ast_and_unsupported_feature_rejected(self):
        with self.assertRaises(Exception):
            interpret_source_v09("fn main() -> Int { return ( }\n")
        with self.assertRaises(Exception):
            interpret_source_v09('fn main() -> Int { let s: String = "x" return 1 }\n')


if __name__ == "__main__":
    unittest.main()
