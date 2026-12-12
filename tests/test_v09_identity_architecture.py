"""Adversarial v0.9 stable-identity, provenance and graph-invariant tests."""
import copy
import hashlib
import itertools
import json
import re
import struct
import unittest
from collections import deque
from dataclasses import replace

from mx.semantic_identity_v09 import (
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.identity_binding_v09 import verify_identity_binding_v09
from mx.bytecode_v2 import decode_mxbc_v2, encode_mxbc_v2
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError


ORDER_SOURCE_A = """
fn alpha(n: Int) -> Int {
  if (n == 0) { return 10 } else { return beta(n - 1) }
}
fn beta(n: Int) -> Int {
  if (n == 0) { return 20 } else { return alpha(n - 1) }
}
fn helper() -> Int { return 5 }
fn main() -> Int { return alpha(3) + helper() }
"""
ORDER_SOURCE_B = """
fn helper() -> Int { return 5 }
fn beta(n: Int) -> Int {
  if (n == 0) { return 20 } else { return alpha(n - 1) }
}
fn main() -> Int { return alpha(3) + helper() }
fn alpha(n: Int) -> Int {
  if (n == 0) { return 10 } else { return beta(n - 1) }
}
"""

EDGE_ORDER_A = """
fn left(n: Int) -> Int { return n + 1 }
fn right(n: Int) -> Int { return n + 2 }
fn main() -> Int { return left(1) + right(2) }
"""
EDGE_ORDER_B = """
fn left(n: Int) -> Int { return n + 1 }
fn right(n: Int) -> Int { return n + 2 }
fn main() -> Int { return right(2) + left(1) }
"""

DUPLICATE_CALL_SOURCE = """
fn helper(n: Int) -> Int { return n + 1 }
fn main() -> Int { return helper(1) + helper(2) }
"""


def independent_identity_oracle(source):
    """Test-only oracle: regex declaration scan + independent canonical hashing."""
    type_ids = {
        name: "ATOM.TYPE.V1:" + hashlib.sha256(name.encode("ascii")).hexdigest()
        for name in ("Int", "Bool")
    }
    found = {}
    pattern = re.compile(r"\bfn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*->\s*(Int|Bool)")
    for name, parameters, _result in pattern.findall(source):
        parameter_types = []
        if parameters.strip():
            for parameter in parameters.split(","):
                parameter_types.append(parameter.split(":")[1].strip())
        key = {
            "schema": "ATOM.FUNCTION.IDENTITY",
            "version": 1,
            "module_id": "ATOM.MODULE.ROOT.V1",
            "qualified_name": name,
            "parameter_type_ids": [type_ids[item] for item in parameter_types],
        }
        payload = json.dumps(key, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":"), allow_nan=False).encode("utf-8")
        found[name] = "ATOM.FN.V1:" + hashlib.sha256(payload).hexdigest()
    return found


def name_map(build):
    return {
        item["stable_function_id"]: item["source_qualified_name"]
        for item in build.identity_manifest["functions"]
    }


def named_edges(build):
    names = name_map(build)
    return {(names[a], names[b]) for a, b in build.identity.call_edges}


def named_components(build, components):
    names = name_map(build)
    return {frozenset(names[node] for node in component) for component in components}


def reachable(graph, start, target):
    queue, seen = deque([start]), {start}
    while queue:
        node = queue.popleft()
        if node == target:
            return True
        for nxt in graph.get(node, ()):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return False


def rehash_manifest(manifest):
    payload = dict(manifest)
    payload.pop("manifest_sha256", None)
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    manifest["manifest_sha256"] = hashlib.sha256(raw).hexdigest()
    return manifest


class StableIdentityAdversarialTests(unittest.TestCase):
    def test_declaration_order_permutation_preserves_identity_graph_and_vm(self):
        first, first_result = execute_source_v09(ORDER_SOURCE_A, entry="main")
        second, second_result = execute_source_v09(ORDER_SOURCE_B, entry="main")
        expected_ids = independent_identity_oracle(ORDER_SOURCE_A)
        self.assertEqual(expected_ids, independent_identity_oracle(ORDER_SOURCE_B))
        ast_ids = []
        for build in (first, second):
            observed = {
                item["source_qualified_name"]: item["stable_function_id"]
                for item in build.identity_manifest["functions"]
            }
            self.assertEqual(observed, expected_ids)
            ast_ids.append({
                item["source_qualified_name"]: item["ast_function_node_id"]
                for item in build.identity_manifest["functions"]
            })
        self.assertEqual(ast_ids[0], ast_ids[1])
        self.assertEqual(named_edges(first), named_edges(second))
        self.assertEqual(named_components(first, first.graph_components),
                         named_components(second, second.graph_components))
        self.assertEqual(named_components(first, first.recursive_components),
                         {frozenset(("alpha", "beta"))})
        self.assertEqual(first_result["value"], 25)
        self.assertEqual(second_result["value"], 25)
        self.assertEqual(
            {fn.name for fn in decode_mxbc_v2(first.core_build.mxbc)[0].functions},
            {fn.name for fn in decode_mxbc_v2(second.core_build.mxbc)[0].functions},
        )
        self.assertNotEqual(
            [fn.name for fn in decode_mxbc_v2(first.core_build.mxbc)[0].functions],
            [fn.name for fn in decode_mxbc_v2(second.core_build.mxbc)[0].functions],
        )

    def test_call_edge_order_permutation_preserves_unique_graph_and_scc(self):
        a, ra = execute_source_v09(EDGE_ORDER_A, entry="main")
        b, rb = execute_source_v09(EDGE_ORDER_B, entry="main")
        self.assertEqual(named_edges(a), {("main", "left"), ("main", "right")})
        self.assertEqual(named_edges(a), named_edges(b))
        self.assertEqual(named_components(a, a.graph_components),
                         named_components(b, b.graph_components))
        self.assertEqual(ra["value"], rb["value"])
        self.assertEqual(ra["value"], 6)

    def test_duplicate_call_occurrences_are_not_duplicate_graph_edges(self):
        build, result = execute_source_v09(DUPLICATE_CALL_SOURCE)
        proof = verify_identity_binding_v09(
            DUPLICATE_CALL_SOURCE, build.core_build.mxbc, build.identity_manifest_bytes
        )
        self.assertEqual(result["value"], 5)
        self.assertEqual(proof["ast_call_occurrence_count"], 2)
        self.assertEqual(proof["decoded_call_occurrence_count"], 2)
        self.assertEqual(proof["unique_graph_edge_count"], 1)
        self.assertEqual(len({x["occurrence_id"] for x in build.identity.call_occurrences}), 2)
        self.assertEqual(named_edges(build), {("main", "helper")})

    def test_self_loop_is_a_single_node_recursive_scc(self):
        source = """
fn spin(n: Int) -> Int {
  if (n == 0) { return 7 } else { return spin(n - 1) }
}
fn main() -> Int { return spin(3) }
"""
        build, result = execute_source_v09(source)
        self.assertEqual(result["value"], 7)
        self.assertEqual(named_components(build, build.recursive_components),
                         {frozenset(("spin",))})

    def test_multi_scc_one_way_cross_component_and_disconnected_node(self):
        from tests.test_v09_multi_scc import SOURCE
        build = compile_source_v09(SOURCE)
        self.assertEqual(named_components(build, build.recursive_components), {
            frozenset(("alpha", "beta")),
            frozenset(("cycle_x", "cycle_y", "cycle_z")),
        })
        self.assertIn(frozenset(("isolated",)), named_components(build, build.graph_components))
        edges = named_edges(build)
        self.assertIn(("beta", "cycle_x"), edges)
        self.assertNotIn(("cycle_x", "beta"), edges)
        self.assertNotIn(("cycle_x", "alpha"), edges)

    def test_scc_membership_satisfies_independent_mutual_reachability_oracle(self):
        from tests.test_v09_multi_scc import SOURCE
        build = compile_source_v09(SOURCE)
        edges = named_edges(build)
        graph = {}
        for caller, callee in edges:
            graph.setdefault(caller, set()).add(callee)
        components = named_components(build, build.graph_components)
        for component in components:
            for a in component:
                for b in component:
                    self.assertTrue(reachable(graph, a, b), (a, b, component))
        for left, right in itertools.combinations(components, 2):
            for a in left:
                for b in right:
                    self.assertFalse(
                        reachable(graph, a, b) and reachable(graph, b, a),
                        (a, b, left, right),
                    )

    def test_identity_manifest_verifies_exact_source_and_decoded_artifact(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        proof = verify_identity_binding_v09(
            ORDER_SOURCE_A, build.core_build.mxbc, build.identity_manifest_bytes
        )
        self.assertTrue(proof["verified"])
        self.assertEqual(proof["source_function_count"], 4)

    def test_unused_constant_pool_injection_is_rejected_as_noncanonical(self):
        source = """
fn worker() -> Int { return 101 }
fn main() -> Int { return worker() }
"""
        build = compile_source_v09(source, entry="main")
        raw = build.core_build.mxbc
        magic, major, minor, hsize, flags, nsections, reserved, _total = struct.unpack_from(
            "<4sBBH I H H Q", raw, 0
        )
        pos = hsize
        sections = []
        for _ in range(nsections):
            sid, sflags, length = struct.unpack_from("<HHI", raw, pos)
            pos += 8
            payload = raw[pos:pos + length]
            pos += length
            if sid == 6:
                continue
            if sid == 1:
                count = struct.unpack_from("<I", payload, 0)[0]
                payload = struct.pack("<I", count + 1) + payload[4:] + struct.pack("<B7xq", 1, 999)
            sections.append((sid, sflags, payload))
        new_total = hsize + sum(8 + len(payload) for _, _, payload in sections) + 8 + 36
        header = struct.pack("<4sBBH I H H Q", magic, major, minor, hsize,
                             flags, nsections, reserved, new_total)
        prefix = header + b"".join(
            struct.pack("<HHI", sid, sflags, len(payload)) + payload
            for sid, sflags, payload in sections
        )
        integrity = struct.pack("<HH32s", 1, 32, hashlib.sha256(prefix).digest())
        forged = prefix + struct.pack("<HHI", 6, 0, len(integrity)) + integrity
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["mxbc_sha256"] = hashlib.sha256(forged).hexdigest()
        rehash_manifest(manifest)
        with self.assertRaisesRegex(SemanticIdentityError, "canonical re-encoding"):
            verify_identity_binding_v09(source, forged, manifest, entry="main")

    def test_entry_point_substitution_is_rejected_against_trusted_build_context(self):
        source = """
fn helper() -> Int { return 5 }
fn main() -> Int { return 101 }
"""
        build = compile_source_v09(source, entry="main")
        decoded, debug = decode_mxbc_v2(build.core_build.mxbc)
        helper_id = next(
            item["stable_function_id"] for item in build.identity_manifest["functions"]
            if item["source_qualified_name"] == "helper"
        )
        helper_symbol = next(
            item["backend_symbol"] for item in build.identity_manifest["functions"]
            if item["source_qualified_name"] == "helper"
        )
        forged = encode_mxbc_v2(replace(decoded, entry=helper_symbol), debug_records=debug)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["entry_function_id"] = helper_id
        manifest["mxbc_sha256"] = hashlib.sha256(forged).hexdigest()
        rehash_manifest(manifest)
        with self.assertRaisesRegex(SemanticIdentityError, "trusted build context"):
            verify_identity_binding_v09(source, forged, manifest, entry="main")

    def test_duplicate_identity_injection_is_rejected(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["functions"][1]["stable_function_id"] = manifest["functions"][0]["stable_function_id"]
        rehash_manifest(manifest)
        with self.assertRaises(SemanticIdentityError):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc, manifest)

    def test_identity_swap_with_source_names_preserved_is_rejected(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["functions"][0]["stable_function_id"], manifest["functions"][1]["stable_function_id"] = (
            manifest["functions"][1]["stable_function_id"],
            manifest["functions"][0]["stable_function_id"],
        )
        rehash_manifest(manifest)
        with self.assertRaises(SemanticIdentityError):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc, manifest)

    def test_missing_provenance_record_is_rejected(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["functions"].pop()
        rehash_manifest(manifest)
        with self.assertRaisesRegex(SemanticIdentityError, "cardinality"):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc, manifest)

    def test_forged_source_provenance_is_rejected(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["functions"][0]["source_qualified_name"] = "forged_name"
        rehash_manifest(manifest)
        with self.assertRaises(SemanticIdentityError):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc, manifest)

    def test_unknown_identity_is_rejected(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["functions"][0]["stable_function_id"] = "ATOM.FN.V1:" + "0" * 64
        rehash_manifest(manifest)
        with self.assertRaises(SemanticIdentityError):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc, manifest)

    def test_backend_function_record_reordering_is_rejected_by_frozen_v2_order(self):
        build = compile_source_v09(ORDER_SOURCE_A, entry="main")
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        reordered = replace(decoded, functions=tuple(reversed(decoded.functions)))
        reordered_bytes = encode_mxbc_v2(reordered)
        manifest = copy.deepcopy(build.identity_manifest)
        index_by_symbol = {fn.name: index for index, fn in enumerate(reordered.functions)}
        for item in manifest["functions"]:
            item["backend_function_id"] = index_by_symbol[item["backend_symbol"]]
        manifest["mxbc_sha256"] = hashlib.sha256(reordered_bytes).hexdigest()
        rehash_manifest(manifest)
        with self.assertRaisesRegex(SemanticIdentityError, "frozen source declaration order"):
            verify_identity_binding_v09(ORDER_SOURCE_A, reordered_bytes, manifest)

    def test_independent_oracle_reconstructs_decoded_calls_without_positions(self):
        build = compile_source_v09(ORDER_SOURCE_A, entry="main")
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        oracle_ids = independent_identity_oracle(ORDER_SOURCE_A)
        source_name_by_id = {identity: name for name, identity in oracle_ids.items()}
        backend_symbol_to_id = {}
        for function in decoded.functions:
            match = re.fullmatch(r"\$atom\$fn\$v1\$([0-9a-f]{64})", function.name)
            self.assertIsNotNone(match, function.name)
            backend_symbol_to_id[function.name] = "ATOM.FN.V1:" + match.group(1)
        oracle_edges = set()
        for function in decoded.functions:
            caller_id = backend_symbol_to_id[function.name]
            for block in function.blocks:
                for instruction in (*block.instructions, block.terminator):
                    if instruction.opcode == "CALL":
                        target_symbol, _argc = instruction.operand
                        target_id = backend_symbol_to_id[target_symbol]
                        oracle_edges.add((source_name_by_id[caller_id],
                                          source_name_by_id[target_id]))
        self.assertEqual(oracle_edges, {
            ("alpha", "beta"), ("beta", "alpha"),
            ("main", "alpha"), ("main", "helper"),
        })

    def test_body_edit_preserves_declaration_identity(self):
        changed = ORDER_SOURCE_A.replace("return 10", "return 11")
        first = {
            item["source_qualified_name"]: item["stable_function_id"]
            for item in compile_source_v09(ORDER_SOURCE_A).identity_manifest["functions"]
        }
        second = {
            item["source_qualified_name"]: item["stable_function_id"]
            for item in compile_source_v09(changed).identity_manifest["functions"]
        }
        self.assertEqual(first, second)

    def test_wrong_decoded_call_target_is_rejected_after_rehash(self):
        source = """
fn left(n: Int) -> Int { return n + 1 }
fn right(n: Int) -> Int { return n + 2 }
fn main() -> Int { return left(3) }
"""
        build = compile_source_v09(source, entry="main")
        decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
        symbols = {item["source_qualified_name"]: item["backend_symbol"]
                   for item in build.identity_manifest["functions"]}
        changed_functions = []
        for fn in decoded.functions:
            if fn.name == symbols["main"]:
                blocks = []
                for block in fn.blocks:
                    instructions = []
                    for ins in block.instructions:
                        if ins.opcode == "CALL":
                            instructions.append(replace(ins, operand=(symbols["right"], ins.operand[1])))
                        else:
                            instructions.append(ins)
                    blocks.append(replace(block, instructions=tuple(instructions)))
                fn = replace(fn, blocks=tuple(blocks))
            changed_functions.append(fn)
        changed_cfg = replace(decoded, functions=tuple(changed_functions))
        changed_bytes = encode_mxbc_v2(changed_cfg)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["mxbc_sha256"] = hashlib.sha256(changed_bytes).hexdigest()
        rehash_manifest(manifest)
        with self.assertRaisesRegex(SemanticIdentityError, "Decoded executable semantics differ from Source"):
            verify_identity_binding_v09(source, changed_bytes, manifest)

    def test_manifest_unknown_version_and_truncation_fail_closed(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["version"] = 99
        rehash_manifest(manifest)
        with self.assertRaisesRegex(SemanticIdentityError, "schema/version"):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc, manifest)
        with self.assertRaises(SemanticIdentityError):
            verify_identity_binding_v09(ORDER_SOURCE_A, build.core_build.mxbc,
                                        build.identity_manifest_bytes[:-1])

    def test_encode_decode_reencode_is_byte_deterministic(self):
        build = compile_source_v09(ORDER_SOURCE_A)
        decoded, debug = decode_mxbc_v2(build.core_build.mxbc)
        self.assertEqual(encode_mxbc_v2(decoded, debug_records=debug), build.core_build.mxbc)

    def test_call_depth_and_instruction_budgets_remain_enforced(self):
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Maximum call depth exceeded"):
            execute_source_v09(ORDER_SOURCE_A, entry="main", max_call_depth=1)
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            execute_source_v09(ORDER_SOURCE_A, entry="main", max_steps=1)


if __name__ == "__main__":
    unittest.main()
