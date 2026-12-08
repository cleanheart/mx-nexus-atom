# MXBC v2.0 — Canonical Binary Contract v1.0

Status: FROZEN DESIGN CONTRACT — Mirror only. The wire format and opcode numbers in this document are normative for the first implementation. This freeze does not claim that an encoder, decoder, bytecode verifier, or VM exists. Any incompatible change requires a new contract revision before implementation proceeds.

## 1. Scope and compatibility

MXBC v2 is a deterministic, sectioned, portable bytecode container for the initial ATOM Int/Bool control-flow subset. It is separate from MXBC v1. A v1 decoder accepts only v1; a v2 decoder accepts only v2. No fallback, guessing, or reinterpretation is permitted.

All multi-byte integers are little-endian. Signed Int values are two's-complement signed 64-bit. Bool is exactly false or true. No host pointers, host object serialization, implicit padding, or platform-dependent fields are permitted.

## 2. Fixed 24-byte header

| Offset | Width | Field | Required value / meaning |
|---:|---:|---|---|
| 0 | 4 | magic | ASCII `MXBC` |
| 4 | 1 | major | 2 |
| 5 | 1 | minor | 0 |
| 6 | 2 | header_size | 24 |
| 8 | 4 | flags | 0 |
| 12 | 2 | section_count | 5 without DEBUG; 6 with DEBUG |
| 14 | 2 | reserved | 0 |
| 16 | 8 | total_size | Exact complete artifact byte length, including INTEGRITY |

The decoder rejects any other magic/version/header size/flags/reserved value, incorrect section count, total-size mismatch, truncated header, or artifact larger than the configured maximum.

## 3. Section envelope and order

Every section begins with an 8-byte envelope:

- `section_id: u16`
- `section_flags: u16` (must be zero)
- `payload_length: u32`
- exactly `payload_length` payload bytes

Sections occur once, in strictly increasing ID order:

| ID | Section | Required |
|---:|---|---|
| 1 | CONSTANTS | Yes |
| 2 | TYPES | Yes |
| 3 | FUNCTIONS | Yes |
| 4 | CODE | Yes |
| 5 | DEBUG | Optional |
| 6 | INTEGRITY | Yes; always last |

Unknown, duplicate, missing, reordered, or nonzero-flag sections are rejected. Section lengths are bounds-checked before slicing or allocation. No trailing bytes are permitted.

## 4. Canonical section payloads

### 4.1 CONSTANTS (section 1)

- `count: u32`
- exactly `count` fixed 16-byte records:
  - `type_id: u8`
  - `reserved: 7 bytes`, all zero
  - `value: 8 bytes`

Type ID 1 is Int: value is signed i64 little-endian.
Type ID 2 is Bool: value byte 0 is exactly 0 or 1; remaining seven bytes are zero.

Constants are unique and sorted by `(type_id, value)`: Int values in ascending signed numeric order, then Bool false before true. The encoder deduplicates constants. CONST_INT and CONST_BOOL operands are indexes into this table and must reference a matching type.

### 4.2 TYPES (section 2)

- `type_count: u16`, exactly 2
- two records, each `type_id: u8, reserved: u8`
- exact canonical order: (1,0), (2,0)

Type IDs are permanently assigned in v2.0: 1=Int, 2=Bool. Other IDs, order, counts, or reserved values are rejected.

### 4.3 FUNCTIONS (section 3)

Payload starts with:
- `function_count: u32`
- `entry_function_id: u32`

Function IDs equal source declaration order, starting at zero. Each function record is serialized in function-ID order:

1. `function_id: u32`
2. `name_length: u16`
3. `name: name_length bytes`, valid UTF-8, NFC-normalized, non-empty, unique
4. `parameter_count: u16`
5. `parameter_type_ids: parameter_count × u8`
6. `result_type_id: u8`
7. `local_count: u16`
8. `local_type_ids: local_count × u8`
9. `entry_block_id: u32`
10. `block_count: u32`
11. exactly `block_count` block records, each:
    - `block_id: u32`
    - `first_instruction_index: u32` (global CODE instruction index)
    - `instruction_count: u32` (includes the block terminator)

Parameter count must not exceed local count. The first local types exactly equal parameter types. Block IDs are contiguous from zero; entry_block_id must exist. Each block has at least one instruction and its last instruction is exactly one terminator. Block ranges are contiguous, non-overlapping, ordered by function ID then block ID, and collectively cover the CODE instruction array exactly once.

### 4.4 CODE (section 4)

- `instruction_count: u32`
- exactly `instruction_count` fixed 16-byte instruction records:
  - `opcode: u8`
  - `flags: u8`, zero
  - `reserved: u16`, zero
  - `operand0: u32`
  - `operand1: u32`
  - `operand2: u32`

All operands are unsigned little-endian u32 indexes/IDs. Unused operands must be zero. The exact opcode registry and operand use are defined in section 5. No variable-width instructions exist in v2.0.

### 4.5 DEBUG (section 5, optional)

- `record_count: u32`
- exactly `record_count` fixed 24-byte records:
  - `function_id: u32`
  - `instruction_index: u32`
  - `source_start_byte: u32`
  - `source_end_byte: u32`
  - `line: u32` (1-based)
  - `column: u32` (1-based Unicode scalar column)

Records are sorted by (function_id, instruction_index). Start must not exceed end. Function and instruction references must exist. Debug metadata cannot affect execution or verification semantics.

### 4.6 INTEGRITY (section 6, final)

Payload is exactly 36 bytes:
- `algorithm_id: u16`, value 1 means SHA-256
- `digest_length: u16`, value 32
- `digest: 32 bytes`

Digest is SHA-256 over every artifact byte from offset zero up to, but excluding, the INTEGRITY section envelope. Header and all preceding section envelopes/payloads are included. The INTEGRITY envelope and its own payload are excluded. A valid digest proves byte integrity only; it does not prove semantic validity or safe execution.

## 5. Frozen opcode registry

Opcode IDs are immutable within MXBC major version 2. Every instruction record has the fixed 16-byte layout above. The table lists only used operands; every other operand field is zero.

| Hex ID | Mnemonic | Operand 0 | Operand 1 | Operand 2 |
|---:|---|---|---|---|
| 0x01 | CONST_INT | constant index (Int) | 0 | 0 |
| 0x02 | CONST_BOOL | constant index (Bool) | 0 | 0 |
| 0x03 | LOAD_LOCAL | local slot | 0 | 0 |
| 0x04 | STORE_LOCAL | local slot | 0 | 0 |
| 0x05 | KILL_LOCAL | local slot | 0 | 0 |
| 0x10 | NEG | 0 | 0 | 0 |
| 0x11 | POS | 0 | 0 | 0 |
| 0x20 | ADD | 0 | 0 | 0 |
| 0x21 | SUB | 0 | 0 | 0 |
| 0x22 | MUL | 0 | 0 | 0 |
| 0x23 | DIV | 0 | 0 | 0 |
| 0x24 | MOD | 0 | 0 | 0 |
| 0x28 | EQ | 0 | 0 | 0 |
| 0x29 | NE | 0 | 0 | 0 |
| 0x2A | LT | 0 | 0 | 0 |
| 0x2B | LE | 0 | 0 | 0 |
| 0x2C | GT | 0 | 0 | 0 |
| 0x2D | GE | 0 | 0 | 0 |
| 0x30 | CALL | function ID | argument count | 0 |
| 0x40 | BRANCH | true block ID | false block ID | 0 |
| 0x41 | JUMP | target block ID | 0 | 0 |
| 0x42 | RETURN | 0 | 0 | 0 |

Semantics:
- CONST_INT/CONST_BOOL push the referenced typed constant.
- LOAD_LOCAL pushes an initialized local; STORE_LOCAL pops and stores a value of the declared slot type.
- KILL_LOCAL ends the slot lifetime and clears its initialized bit in verifier state. VM execution is a deterministic no-op.
- NEG/POS and arithmetic/comparison operations consume/produce the types defined by the ATOM typed-IR contract.
- CALL references a valid function ID and exact argument count; arguments are popped in reverse parameter order and one declared result is pushed.
- BRANCH pops one Bool and selects operand 0 when true, operand 1 when false.
- JUMP changes the current block to operand 0.
- RETURN exits with exactly one value of the function result type and an otherwise empty operand stack.

Unknown opcode IDs, nonzero flags/reserved/unused operands, invalid indexes, malformed terminators, and opcode/operand-shape mismatches are rejected before execution.

## 6. Canonical encoding rules

- Function records preserve source declaration order; function IDs are zero-based.
- Block records are ordered by ascending block ID.
- Code ranges are contiguous in function-ID/block-ID order.
- Constants are deduplicated and sorted by type ID then canonical value.
- Type table, section order, field widths, and all reserved fields are fixed.
- Function names are UTF-8 NFC with no duplicate names.
- No implicit padding or alignment bytes are emitted.
- Re-encoding the same VerifiedIR and same debug metadata yields byte-identical output.
- Debug absence is canonical; an empty DEBUG section must not be emitted.

## 7. Resource limits (v2.0 defaults)

| Resource | Maximum |
|---|---:|
| Complete artifact | 16,777,216 bytes |
| Functions | 4,096 |
| Constants | 65,535 |
| Blocks per function | 65,535 |
| Total instructions | 1,000,000 |
| Locals per function | 65,535 |
| Parameters per function | 255 |
| Operand stack depth | 1,024 |
| Call depth | 64 |
| Executed instructions per run | 1,000,000 |
| DEBUG records | 1,000,000 |

All limits are checked before allocation and during execution. Arithmetic on lengths/offsets must be checked for overflow before slicing or allocating. Implementations may expose lower operational limits but must never exceed these hard maxima.

## 8. Decoder, verifier, and VM gates

1. Decoder validates header, total size, section order/count/flags, all section lengths, canonical fields, and SHA-256.
2. Bytecode verifier validates function/type/constant references, block ranges, terminators, CFG targets, acyclicity, typed stack states, local initialization/lifetimes, call signatures, return paths, and resource bounds.
3. VM accepts only an artifact that has passed both decoding and semantic bytecode verification. It never executes raw/unverified bytes.
4. v1 and v2 decoders remain isolated. Cross-version artifacts are rejected.
5. Runtime uses checked signed i64 arithmetic; overflow and division by zero trap with stable language-level categories. Division truncates toward zero; remainder is dividend minus (truncated quotient × divisor).
6. No file, network, process, environment, reflection, dynamic import, eval, or host-callback opcode exists. This is a language-level deterministic sandbox, not an OS process sandbox.

## 9. Required test matrix

| ID | Required proof |
|---|---|
| HDR-01 | exact header bytes, every field, wrong magic/version/flags/reserved/count/size |
| SEC-01 | order, duplicates, unknown/missing sections, flags, truncation, trailing bytes |
| CST-01 | signed i64 boundaries, Bool 0/1, sort/dedup, invalid type/reserved/duplicate |
| TYP-01 | exact type table and unknown IDs |
| FUN-01 | function IDs/order, UTF-8/NFC names, duplicate names, type/local/entry references |
| BLK-01 | block ranges cover CODE exactly, no overlap/gap, valid terminators and targets |
| OPC-01 | every opcode ID, operand shape, zero unused fields, unknown opcode |
| INT-01 | digest success and tampering in every covered byte region |
| DEC-01 | deterministic decode/re-encode and malformed/boundary artifacts |
| VER-01 | typed stack, joins, locals, KILL_LOCAL, calls, cycles, all-path return |
| VM-01 | true/false/nested branches, calls, arithmetic and deterministic traps |
| LIM-01 | each resource at limit and one beyond |
| COMPAT-01 | v0.1/MXBC v1 fixtures and cross-version rejection |
| DET-01 | byte-identical repeated builds |
| DIFF-01 | reference IR VM and MXBC v2 VM agree on values, traps and traces |

Every CI result records exact commit SHA, workflow run/job, test ID and outcome. Tests merely authored but not executed remain NOT VERIFIED.

## 10. Change control

This is a Mirror-only frozen v2.0 design contract. Do not change numeric opcode IDs, field widths, section layouts, endianness, canonicalization, digest coverage, or execution semantics in-place. A proposed incompatible change requires a new versioned contract and explicit owner decision. No merge, release, publish, deployment, or production use is authorized by this document.
