"""Reject an unreachable executable basic block in an otherwise valid MXBC artifact."""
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


class UnreachableBlockMutationTests(unittest.TestCase):
    def test_unreachable_block_is_rejected(self):
        source = "fn main() -> Int { return 7 }\n"
        build = compile_source_v09(source, entry="main")
        program, debug = decode_mxbc_v2(build.core_build.mxbc)
        fn = program.functions[0]
        new_id = max(block.block_id for block in fn.blocks) + 1
        forged_fn = replace(
            fn,
            blocks=fn.blocks + (
                BasicBlock(new_id, (), Instruction("RETURN", None)),
            ),
        )
        try:
            forged = encode_mxbc_v2(
                replace(program, functions=(forged_fn,)), debug_records=debug
            )
        except Exception:
            # The strict CFG encoder itself may reject unreachable blocks.
            return
        manifest = copy.deepcopy(build.identity_manifest)
        manifest["mxbc_sha256"] = hashlib.sha256(forged).hexdigest()
        payload = dict(manifest)
        payload.pop("manifest_sha256", None)
        manifest["manifest_sha256"] = hashlib.sha256(json.dumps(
            payload, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")).hexdigest()
        with self.assertRaises(IdentityBindingError):
            verify_identity_binding_v09(source, forged, manifest, entry="main")


if __name__ == "__main__":
    unittest.main()
