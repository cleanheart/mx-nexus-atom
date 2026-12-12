"""F-002 forensic reproduction against the pre-repair verifier.

This is deliberately a one-time red-team characterization test: each artifact
is changed, the unkeyed manifest digest and artifact digest are recomputed, and
the current verifier/VM response is recorded. Replace acceptance assertions
with rejection assertions when the semantic-verification repair lands.
"""
import copy
import hashlib
import json
import unittest
from dataclasses import replace

from mx.identity_binding_v09 import IdentityBindingError, verify_identity_binding_v09
from mx.semantic_identity_v09 import compile_source_v09
from mx.bytecode_v2 import decode_mxbc_v2, encode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2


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


def _build(source):
    build = compile_source_v09(source, entry="main")
    decoded, debug = decode_mxbc_v2(build.core_build.mxbc)
    return build, decoded, debug


def _mutate(build, decoded, debug, function_name, transform):
    symbol = next(x["backend_symbol"] for x in build.identity_manifest["functions"]
                  if x["source_qualified_name"] == function_name)
    functions = []
    for fn in decoded.functions:
        if fn.name == symbol:
            fn = transform(fn)
        functions.append(fn)
    artifact = encode_mxbc_v2(replace(decoded, functions=tuple(functions)), debug_records=debug)
    manifest = _rehash(build.identity_manifest, artifact)
    proof = verify_identity_binding_v09(SOURCES_BY_CASE[_CASE[0]], artifact, manifest)
    result = run_mxbc_v2(artifact)
    return proof, result


def _map_function(fn, edit):
    blocks = []
    for block in fn.blocks:
        blocks.append(edit(block))
    return replace(fn, blocks=tuple(blocks))


def _replace_const(fn, old, new):
    changed = False
    def edit(block):
        nonlocal changed
        instructions = []
        for ins in block.instructions:
            if not changed and ins.opcode == "CONST_INT" and ins.operand == old:
                instructions.append(replace(ins, operand=new))
                changed = True
            else:
                instructions.append(ins)
        term = block.terminator
        if not changed and term.opcode == "CONST_INT" and term.operand == old:
            term = replace(term, operand=new)
            changed = True
        return replace(block, instructions=tuple(instructions), terminator=term)
    result = _map_function(fn, edit)
    if not changed:
        raise AssertionError(f"constant {old} not found in {fn.name}")
    return result


def _replace_call_argument(fn, old, new):
    changed = False
    def edit(block):
        nonlocal changed
        instructions = []
        for ins in block.instructions:
            if not changed and ins.opcode == "CONST_INT" and ins.operand == old:
                instructions.append(replace(ins, operand=new))
                changed = True
            else:
                instructions.append(ins)
        return replace(block, instructions=tuple(instructions))
    result = _map_function(fn, edit)
    if not changed:
        raise AssertionError(f"CALL argument constant {old} not found")
    return result


def _lengthen_body(fn):
    changed = False
    def edit(block):
        nonlocal changed
        instructions = []
        for ins in block.instructions:
            if not changed and ins.opcode == "CONST_INT" and ins.operand == 1:
                instructions.extend((
                    replace(ins, operand=200),
                    replace(ins, operand=1),
                    type(ins)("ADD"),
                ))
                changed = True
            else:
                instructions.append(ins)
        return replace(block, instructions=tuple(instructions))
    result = _map_function(fn, edit)
    if not changed:
        raise AssertionError("body constant 1 not found")
    return result


def _add_unused_local(fn):
    return replace(fn, local_types=fn.local_types + ("Int",))


SOURCES_BY_CASE = {
    "body_constant": "fn worker() -> Int { return 101 }\nfn main() -> Int { return worker() }\n",
    "call_argument": "fn target(n: Int) -> Int { return n + 1 }\nfn main() -> Int { return target(101) }\n",
    "different_length": "fn worker() -> Int { return 1 }\nfn main() -> Int { return worker() }\n",
    "entry_body": "fn main() -> Int { return 101 }\n",
    "extra_local": "fn worker() -> Int { return 101 }\nfn main() -> Int { return worker() }\n",
    "control_flow": "fn branch(n: Int) -> Int { if (n == -4) { return 1 } else { return 2 } }\nfn main() -> Int { return branch(-4) }\n",
}


class F002ForgeryReproduction(unittest.TestCase):
    def _case(self, case, function, transform, expected_original, expected_forged):
        source = SOURCES_BY_CASE[case]
        build, decoded, debug = _build(source)
        symbol = next(x["backend_symbol"] for x in build.identity_manifest["functions"]
                      if x["source_qualified_name"] == function)
        forged_functions = tuple(
            replace(fn, local_types=fn.local_types + ("Int",))
            if fn.name == symbol and case == "extra_local"
            else (transform(fn) if fn.name == symbol else fn)
            for fn in decoded.functions
        )
        artifact = encode_mxbc_v2(replace(decoded, functions=forged_functions), debug_records=debug)
        manifest = _rehash(build.identity_manifest, artifact)
        original_vm = run_mxbc_v2(build.core_build.mxbc)
        self.assertEqual(original_vm["value"], expected_original)
        with self.assertRaisesRegex(
            IdentityBindingError, "Decoded executable semantics differ from Source"
        ):
            verify_identity_binding_v09(source, artifact, manifest)
        # Fail-closed requirement: the forged artifact is not passed to the VM
        # after verification rejects it.
        print("F002_REPAIR_REJECTED=" + json.dumps({
            "case": case, "verifier": "REJECTED_BEFORE_VM",
            "manifest_rehashed": True,
            "original_vm": original_vm["value"],
            "forged_vm_expected_from_pre_repair_reproduction": expected_forged,
            "forged_artifact_sha256": hashlib.sha256(artifact).hexdigest(),
        }, sort_keys=True))

    def test_1_function_body_constant_101_to_102(self):
        self._case("body_constant", "worker", lambda fn: _replace_const(fn, 101, 102), 101, 102)

    def test_2_call_argument_101_to_102(self):
        self._case("call_argument", "main", lambda fn: _replace_call_argument(fn, 101, 102), 102, 103)

    def test_3_different_length_function_body_200(self):
        self._case("different_length", "worker", _lengthen_body, 1, 201)

    def test_4_entry_function_body_101_to_102(self):
        self._case("entry_body", "main", lambda fn: _replace_const(fn, 101, 102), 101, 102)

    def test_5_extra_unused_local(self):
        self._case("extra_local", "worker", None, 101, 101)

    def test_6_control_flow_constant_minus4_to_zero(self):
        self._case("control_flow", "branch", lambda fn: _replace_const(fn, 4, 0), 1, 2)


if __name__ == "__main__":
    unittest.main()
