# Capability Audit — P0-007

Base revision: cb01d9036cac8dbfe94e08892f7052fc1adfbc9a. The v0.2 front end supports Int/Bool literals, Int arithmetic, same-type Int/Bool equality, typed CFG and MXBC v2.0 encoding/decoding/VM. It has no String token, AST node or semantic type. MXBC v2.0 fixes TYPE_IDS to Int=1 and Bool=2 and has no String opcode. The safe first feature is compile-time-only String expressions that fold completely to Bool before CFG/MXBC lowering. Runtime String is excluded.
