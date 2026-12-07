# Canonical MXBC Contract — Exact Blob and Content Comparison

**Repository:** `cleanheart/mx-nexus-atom`  
**Canonical ref:** `main` at observed HEAD `7f2d7894e438123684e755031c279aa95191b69a`  
**Canonical path:** `docs/architecture/mxbc-v2-binary-contract-v1.0.md`  
**Canonical blob:** `c01268d49cda864254cd70cc012f9d88e3df7fac`  
**Mission 010 ref:** `fix/mxbc-canonical-contract-reconciliation-p0-010` at observed HEAD `1bb1523b8027a22d503e473829b091bbbc1e1e0b`  
**Same-path branch blob:** `b4b17deb4b117779618c1a7a75c89f56b7e2d05e`  
**Comparison date:** 2026-12-07

## Result

- Blob equality: **FAIL** (Git blob IDs differ).
- Exact decoded content equality: **FAIL**.
- Canonical content lines: 236
- Branch-copy content lines: 135
- LCS-based line comparison: 40 unchanged lines, 291 changed lines (95 additions and 196 deletions).
- Complete line-level change set is below. `-` lines are canonical `main` content; `+` lines are the Mission 010 branch copy. Line numbers refer to each original file.

## Seven required field-level differences

1. **CONSTANTS:** canonical §4.1 L50-L61: 16-byte record = type_id u8 + seven reserved zero bytes + value[8]; signed Int order. Branch copy §4 L40-L47: 12-byte record = type_id u8 + reserved[3] + value[8]; sort by canonical value bytes.
2. **TYPES:** canonical §4.2 L63-L69: u16 type_count plus two 2-byte records (type_id u8, reserved u8), total payload 6 bytes. Branch copy §5 L49-L51: u16 count plus two one-byte IDs, total payload 4 bytes.
3. **FUNCTIONS:** canonical §4.3 L71-L94: function_count and entry_function_id; each record has function_id, name_length, name bytes, u16 parameter_count, parameter type IDs, result_type_id, local_count/types, entry_block_id, block_count, then block descriptors. No serialized function-level code_start/code_count. Branch copy §6 L53-L75: adds program_entry_function_id; parameter_count u8; result/reserved fields in fixed prefix; adds code_start/code_count; moves name/type arrays after prefix.
4. **DEBUG:** canonical §4.5 L109-L120: six u32 fields per record = 24 bytes, including source_start_byte and source_end_byte. Branch copy §8 L91-L100: 16-byte records with one source_byte_offset and u16 line/column.
5. **INTEGRITY:** canonical §4.6 L122-L129: payload 36 bytes = algorithm_id u16 + digest_length u16 + digest[32]. Branch copy §9 L102-L108: algorithm_id u32 + digest[32]; same total size but different field boundaries and no explicit digest length.
6. **Constant ordering:** canonical §4.1 L61 and §6 L177: Int values ascending signed numeric order. Branch copy §4 L47: sorted by canonical value bytes. Snapshot encoder sorts `(type_id, raw_value_bytes)` (`mx/bytecode_v2.py` L102-L105); decoder validates the same raw-byte key. Little-endian signed i64 byte order is not signed numeric order.
7. **KILL_LOCAL:** canonical §5 L141 and L163: verifier clears abstract initialized bit; VM execution is deterministic no-op. Branch copy §10 L112 says KILL_LOCAL “clears a currently initialized local” and does not define the verifier/VM distinction. Snapshot runtime `mx/runtime_mxbc_v2.py` L96-L101 validates then assigns `locals_[arg] = None`.

## Other material differences

- Branch copy changes status from frozen Mirror-only design to “OWNER-AUTHORIZED CANONICAL CONTRACT CANDIDATE” and declares itself normative.
- Branch copy introduces a parent-design/authority statement absent from the frozen spec.
- Branch copy adds `program_entry_function_id`, `code_start`, and `code_count`.
- Branch copy replaces the frozen opcode registry table and explicit opcode semantics with a pointer to `mx/opcodes_v2.py`.
- Branch copy rewrites the resource-limit and decoder/verifier/VM gate sections and omits the frozen contract's complete required test matrix and several explicit normative gates.
- These are substantive authority and contract differences, not formatting-only differences.

## Complete line-level change set

```diff
+ [branch-copy L1] # MXBC v2.0 Canonical Binary Contract v1.0
- [canonical L1] # MXBC v2.0 — Canonical Binary Contract v1.0
+ [branch-copy L3] Status: OWNER-AUTHORIZED CANONICAL CONTRACT CANDIDATE — implementation and acceptance tests under Mirror PR #11; freeze/release remains review-gated.
+ [branch-copy L4] Authority: Project Owner authorization in the MX-ATOM compatibility work session.
+ [branch-copy L5] Parent design: `atom-control-flow-mxbc-v2-spec-v1.0.md`.
+ [branch-copy L6] This document resolves the missing linked contract. It is normative. No implementation may infer unspecified bytes.
- [canonical L3] Status: FROZEN DESIGN CONTRACT — Mirror only. The wire format and opcode numbers in this document are normative for the first implementation. This freeze does not claim that an encoder, decoder, bytecode verifier, or VM exists. Any incompatible change requires a new contract revision before implementation proceeds.
+ [branch-copy L8] ## 1. Primitive encoding and canonicality
- [canonical L5] ## 1. Scope and compatibility
+ [branch-copy L10] All integers are unsigned little-endian unless explicitly signed. Signed Int constants use two's-complement i64. UTF-8 strings MUST be valid UTF-8, NFC-normalized, non-empty where used as identifiers, and contain no NUL. All reserved and padding bytes are zero. All count/length arithmetic is checked before slicing or allocation. Duplicate identifiers, duplicate sections, duplicate constants, noncanonical ordering, and unknown values are rejected. No trailing bytes are permitted.
- [canonical L7] MXBC v2 is a deterministic, sectioned, portable bytecode container for the initial ATOM Int/Bool control-flow subset. It is separate from MXBC v1. A v1 decoder accepts only v1; a v2 decoder accepts only v2. No fallback, guessing, or reinterpretation is permitted.
+ [branch-copy L12] Wire types: u8, u16, u32, u64 and i64 have their usual fixed widths. A byte sequence is exactly its stated length; there is no implicit terminator or alignment padding.
- [canonical L9] All multi-byte integers are little-endian. Signed Int values are two's-complement signed 64-bit. Bool is exactly false or true. No host pointers, host object serialization, implicit padding, or platform-dependent fields are permitted.
+ [branch-copy L14] ## 2. Header (24 bytes)
- [canonical L11] ## 2. Fixed 24-byte header
+ [branch-copy L16] Offset / width / field:
+ [branch-copy L17] - 0 / 4 / ASCII `MXBC`
+ [branch-copy L18] - 4 / 1 / major = 2
+ [branch-copy L19] - 5 / 1 / minor = 0
+ [branch-copy L20] - 6 / 2 / header_size = 24
+ [branch-copy L21] - 8 / 4 / flags = 0
+ [branch-copy L22] - 12 / 2 / section_count = 5 or 6
+ [branch-copy L23] - 14 / 2 / reserved = 0
+ [branch-copy L24] - 16 / 8 / total_size = exact complete artifact byte length, including final INTEGRITY envelope and payload.
- [canonical L13] | Offset | Width | Field | Required value / meaning |
- [canonical L14] |---:|---:|---|---|
- [canonical L15] | 0 | 4 | magic | ASCII `MXBC` |
- [canonical L16] | 4 | 1 | major | 2 |
- [canonical L17] | 5 | 1 | minor | 0 |
- [canonical L18] | 6 | 2 | header_size | 24 |
- [canonical L19] | 8 | 4 | flags | 0 |
- [canonical L20] | 12 | 2 | section_count | 5 without DEBUG; 6 with DEBUG |
- [canonical L21] | 14 | 2 | reserved | 0 |
- [canonical L22] | 16 | 8 | total_size | Exact complete artifact byte length, including INTEGRITY |
+ [branch-copy L26] The header is not covered by the integrity digest because the digest covers every byte preceding the INTEGRITY section envelope, and therefore includes the header.
- [canonical L24] The decoder rejects any other magic/version/header size/flags/reserved value, incorrect section count, total-size mismatch, truncated header, or artifact larger than the configured maximum.
+ [branch-copy L28] ## 3. Section envelope
- [canonical L26] ## 3. Section envelope and order
+ [branch-copy L30] Each section envelope is exactly: section_id u16, section_flags u16 (=0), payload_length u32, then exactly payload_length bytes. Sections MUST be strictly increasing by ID and appear once:
+ [branch-copy L31] 1 CONSTANTS (required)
+ [branch-copy L32] 2 TYPES (required)
+ [branch-copy L33] 3 FUNCTIONS (required)
+ [branch-copy L34] 4 CODE (required)
+ [branch-copy L35] 5 DEBUG (optional)
+ [branch-copy L36] 6 INTEGRITY (required, final)
- [canonical L28] Every section begins with an 8-byte envelope:
+ [branch-copy L38] Section 5 may be absent. Unknown IDs, duplicate/out-of-order IDs, nonzero flags, missing required sections, incorrect lengths, truncation and trailing data are errors.
- [canonical L30] - `section_id: u16`
- [canonical L31] - `section_flags: u16` (must be zero)
- [canonical L32] - `payload_length: u32`
- [canonical L33] - exactly `payload_length` payload bytes
+ [branch-copy L40] ## 4. CONSTANTS payload
- [canonical L35] Sections occur once, in strictly increasing ID order:
+ [branch-copy L42] u32 count, followed by count records of exactly 12 bytes:
+ [branch-copy L43] - type_id u8 (1=Int, 2=Bool)
+ [branch-copy L44] - reserved[3] = zero
+ [branch-copy L45] - value[8]: Int is signed two's-complement i64 LE; Bool is byte 0 or 1 followed by seven zero bytes.
- [canonical L37] | ID | Section | Required |
- [canonical L38] |---:|---|---|
- [canonical L39] | 1 | CONSTANTS | Yes |
- [canonical L40] | 2 | TYPES | Yes |
- [canonical L41] | 3 | FUNCTIONS | Yes |
- [canonical L42] | 4 | CODE | Yes |
- [canonical L43] | 5 | DEBUG | Optional |
- [canonical L44] | 6 | INTEGRITY | Yes; always last |
+ [branch-copy L47] Records are strictly sorted by (type_id, canonical value bytes) and unique. The encoder collects constants from instructions and emits the canonical sorted table. CONST_INT and CONST_BOOL reference this table by u32 index. A reference's type MUST agree with the opcode.
- [canonical L46] Unknown, duplicate, missing, reordered, or nonzero-flag sections are rejected. Section lengths are bounds-checked before slicing or allocation. No trailing bytes are permitted.
+ [branch-copy L49] ## 5. TYPES payload
- [canonical L48] ## 4. Canonical section payloads
+ [branch-copy L51] u16 count, followed by count one-byte type IDs. v2.0 requires exactly two entries in this exact order: 1=Int, 2=Bool. No aliases, extensions or user-defined types are supported in minor 0.
- [canonical L50] ### 4.1 CONSTANTS (section 1)
+ [branch-copy L53] ## 6. FUNCTIONS payload
- [canonical L52] - `count: u32`
- [canonical L53] - exactly `count` fixed 16-byte records:
- [canonical L54]   - `type_id: u8`
- [canonical L55]   - `reserved: 7 bytes`, all zero
- [canonical L56]   - `value: 8 bytes`
+ [branch-copy L55] u32 function_count, u32 program_entry_function_id, then records in function-ID order. Function ID is the zero-based source declaration index and MUST be contiguous. The program entry ID MUST be less than function_count.
- [canonical L58] Type ID 1 is Int: value is signed i64 little-endian.
- [canonical L59] Type ID 2 is Bool: value byte 0 is exactly 0 or 1; remaining seven bytes are zero.
+ [branch-copy L57] Each record:
+ [branch-copy L58] - function_id u32
+ [branch-copy L59] - name_length u16
+ [branch-copy L60] - parameter_count u8
+ [branch-copy L61] - result_type_id u8
+ [branch-copy L62] - local_count u16
+ [branch-copy L63] - reserved u16 = 0
+ [branch-copy L64] - entry_block_id u32
+ [branch-copy L65] - block_count u32
+ [branch-copy L66] - code_start u32 (global instruction index)
+ [branch-copy L67] - code_count u32
+ [branch-copy L68] - name[name_length] UTF-8 NFC bytes
+ [branch-copy L69] - parameter_type_ids[parameter_count] (one byte each)
+ [branch-copy L70] - local_type_ids[local_count] (one byte each)
+ [branch-copy L71] - block descriptors[block_count], each exactly 12 bytes: block_id u32, first_instruction u32, instruction_count u32.
- [canonical L61] Constants are unique and sorted by `(type_id, value)`: Int values in ascending signed numeric order, then Bool false before true. The encoder deduplicates constants. CONST_INT and CONST_BOOL operands are indexes into this table and must reference a matching type.
+ [branch-copy L73] Block IDs MUST be contiguous from zero per function. Block descriptors are ordered by block ID, cover the function's code range exactly once, have nonzero instruction_count, and the last instruction in each block MUST be exactly one terminator. The first block descriptor MUST identify entry_block_id. The first descriptor's first_instruction MUST equal code_start; each following descriptor starts immediately after the prior descriptor. Sum of descriptor instruction_count MUST equal code_count. Parameter count <= 255; local count <= 65535; block_count and code_count obey resource limits. The first parameter_count local types MUST exactly equal parameter_type_ids.
- [canonical L63] ### 4.2 TYPES (section 2)
+ [branch-copy L75] Function names are unique. Calls refer to function IDs, not names. Function IDs preserve source declaration order.
- [canonical L65] - `type_count: u16`, exactly 2
- [canonical L66] - two records, each `type_id: u8, reserved: u8`
- [canonical L67] - exact canonical order: (1,0), (2,0)
+ [branch-copy L77] ## 7. CODE payload
- [canonical L69] Type IDs are permanently assigned in v2.0: 1=Int, 2=Bool. Other IDs, order, counts, or reserved values are rejected.
+ [branch-copy L79] u32 instruction_count, followed by exactly instruction_count fixed-width records of 16 bytes:
+ [branch-copy L80] - opcode u8
+ [branch-copy L81] - flags u8 (=0)
+ [branch-copy L82] - reserved u16 (=0)
+ [branch-copy L83] - operand_a u32
+ [branch-copy L84] - operand_b u32
+ [branch-copy L85] - operand_c u32
- [canonical L71] ### 4.3 FUNCTIONS (section 3)
+ [branch-copy L87] Opcode IDs and operand meanings are frozen by `mx/opcodes_v2.py`. All unused operand fields MUST be zero. CONST_* uses operand_a=constant index. LOAD_LOCAL, STORE_LOCAL, KILL_LOCAL use operand_a=local slot. CALL uses operand_a=function ID and operand_b=argument count. BRANCH uses operand_a=true block ID and operand_b=false block ID. JUMP uses operand_a=target block ID. Other zero-operand instructions use all-zero operands. RETURN has no operand; its return value is the sole stack value.
- [canonical L73] Payload starts with:
- [canonical L74] - `function_count: u32`
- [canonical L75] - `entry_function_id: u32`
+ [branch-copy L89] Block targets are local to the containing function. Instructions may not branch across functions. The decoder preserves instruction order and block descriptors exactly.
- [canonical L77] Function IDs equal source declaration order, starting at zero. Each function record is serialized in function-ID order:
+ [branch-copy L91] ## 8. DEBUG payload (optional)
- [canonical L79] 1. `function_id: u32`
- [canonical L80] 2. `name_length: u16`
- [canonical L81] 3. `name: name_length bytes`, valid UTF-8, NFC-normalized, non-empty, unique
- [canonical L82] 4. `parameter_count: u16`
- [canonical L83] 5. `parameter_type_ids: parameter_count × u8`
- [canonical L84] 6. `result_type_id: u8`
- [canonical L85] 7. `local_count: u16`
- [canonical L86] 8. `local_type_ids: local_count × u8`
- [canonical L87] 9. `entry_block_id: u32`
- [canonical L88] 10. `block_count: u32`
- [canonical L89] 11. exactly `block_count` block records, each:
- [canonical L90]     - `block_id: u32`
- [canonical L91]     - `first_instruction_index: u32` (global CODE instruction index)
- [canonical L92]     - `instruction_count: u32` (includes the block terminator)
+ [branch-copy L93] u32 record_count, then exactly record_count records of 16 bytes:
+ [branch-copy L94] - function_id u32
+ [branch-copy L95] - instruction_index u32 (global CODE index)
+ [branch-copy L96] - source_byte_offset u32
+ [branch-copy L97] - line u16 (1-based)
+ [branch-copy L98] - column u16 (1-based Unicode-scalar column)
- [canonical L94] Parameter count must not exceed local count. The first local types exactly equal parameter types. Block IDs are contiguous from zero; entry_block_id must exist. Each block has at least one instruction and its last instruction is exactly one terminator. Block ranges are contiguous, non-overlapping, ordered by function ID then block ID, and collectively cover the CODE instruction array exactly once.
+ [branch-copy L100] Records are strictly sorted by (function_id, instruction_index), unique, in-range, and refer to valid function/instruction pairs. Debug data has no execution semantics. v2.0 encoder may omit DEBUG; if supplied it MUST be canonical. Debug records are bounded by MAX_DEBUG_RECORDS.
- [canonical L96] ### 4.4 CODE (section 4)
+ [branch-copy L102] ## 9. INTEGRITY payload
- [canonical L98] - `instruction_count: u32`
- [canonical L99] - exactly `instruction_count` fixed 16-byte instruction records:
- [canonical L100]   - `opcode: u8`
- [canonical L101]   - `flags: u8`, zero
- [canonical L102]   - `reserved: u16`, zero
- [canonical L103]   - `operand0: u32`
- [canonical L104]   - `operand1: u32`
- [canonical L105]   - `operand2: u32`
+ [branch-copy L104] Exactly 36 bytes:
+ [branch-copy L105] - algorithm_id u32 = 1 (SHA-256)
+ [branch-copy L106] - digest[32] = SHA-256 of every artifact byte from offset zero up to, but excluding, the INTEGRITY section envelope.
- [canonical L107] All operands are unsigned little-endian u32 indexes/IDs. Unused operands must be zero. The exact opcode registry and operand use are defined in section 5. No variable-width instructions exist in v2.0.
+ [branch-copy L108] The INTEGRITY section MUST be final, flags zero, and payload length exactly 36. A digest mismatch is rejected before semantic verification. The digest is not a signature and does not establish provenance or program safety.
- [canonical L109] ### 4.5 DEBUG (section 5, optional)
+ [branch-copy L110] ## 10. Opcode registry and instruction semantics
- [canonical L111] - `record_count: u32`
- [canonical L112] - exactly `record_count` fixed 24-byte records:
- [canonical L113]   - `function_id: u32`
- [canonical L114]   - `instruction_index: u32`
- [canonical L115]   - `source_start_byte: u32`
- [canonical L116]   - `source_end_byte: u32`
- [canonical L117]   - `line: u32` (1-based)
- [canonical L118]   - `column: u32` (1-based Unicode scalar column)
+ [branch-copy L112] Numeric IDs and operand widths in `mx/opcodes_v2.py` are normative. The 16-byte record layout above is invariant throughout major version 2. Unknown IDs are rejected. All arithmetic uses checked signed i64; Bool is not an Int. DIV truncates toward zero; MOD = dividend - trunc_quotient * divisor. CALL arguments are popped in reverse stack order according to the callee signature. BRANCH consumes one Bool. JUMP consumes nothing. RETURN requires exactly one value of declared result type and an otherwise empty stack. KILL_LOCAL clears a currently initialized local and has no runtime value-stack effect.
- [canonical L120] Records are sorted by (function_id, instruction_index). Start must not exceed end. Function and instruction references must exist. Debug metadata cannot affect execution or verification semantics.
+ [branch-copy L114] ## 11. Resource limits
- [canonical L122] ### 4.6 INTEGRITY (section 6, final)
+ [branch-copy L116] The v2.0 defaults are those declared by `mx/opcodes_v2.py`: artifact 16 MiB; 4096 functions; 65535 constants; 65535 blocks/function; 1,000,000 instructions; 65535 locals/function; 255 parameters/function; operand stack depth 1024; call depth 64; executed instruction budget 1,000,000; debug records 1,000,000. Implementations MUST reject at the first value above each limit, before unbounded allocation. API callers may lower limits, never raise them above the hard maxima.
- [canonical L124] Payload is exactly 36 bytes:
- [canonical L125] - `algorithm_id: u16`, value 1 means SHA-256
- [canonical L126] - `digest_length: u16`, value 32
- [canonical L127] - `digest: 32 bytes`
+ [branch-copy L118] ## 12. Version and conversion policy
- [canonical L129] Digest is SHA-256 over every artifact byte from offset zero up to, but excluding, the INTEGRITY section envelope. Header and all preceding section envelopes/payloads are included. The INTEGRITY envelope and its own payload are excluded. A valid digest proves byte integrity only; it does not prove semantic validity or safe execution.
+ [branch-copy L120] A v1 decoder accepts only its exact v1 major and legacy layout. A v2 decoder accepts only major=2, minor=0, header_size=24 and this exact section contract. There is no sniffing fallback, reinterpretation, downgrade, or implicit conversion. Unknown minor versions are rejected. Conversion is a separate explicit operation and MUST report unsupported semantics; it MUST NOT silently erase branches, Bool typing, calls, or debug metadata. A conversion that cannot preserve semantics fails.
- [canonical L131] ## 5. Frozen opcode registry
+ [branch-copy L122] ## 13. Acceptance requirements
- [canonical L133] Opcode IDs are immutable within MXBC major version 2. Every instruction record has the fixed 16-byte layout above. The table lists only used operands; every other operand field is zero.
+ [branch-copy L124] A conforming implementation MUST demonstrate:
+ [branch-copy L125] - byte-for-byte deterministic encoding for identical verified IR and metadata;
+ [branch-copy L126] - decode(encode(x)) semantic equality for supported CFG programs;
+ [branch-copy L127] - encode(decode(bytes)) byte equality for every accepted canonical artifact;
+ [branch-copy L128] - digest validation and rejection of malformed envelopes, lengths, sections, fields, constants, IDs, CFG and opcodes;
+ [branch-copy L129] - VM execution only after decode and semantic bytecode verification;
+ [branch-copy L130] - explicit v1/v2 cross-decode rejection;
+ [branch-copy L131] - differential agreement between verified CFG/IR execution and MXBC v2 execution for values, traps and instruction-budget behavior;
+ [branch-copy L132] - complete v0.1 and MXBC v1 regression tests.
- [canonical L135] | Hex ID | Mnemonic | Operand 0 | Operand 1 | Operand 2 |
- [canonical L136] |---:|---|---|---|---|
- [canonical L137] | 0x01 | CONST_INT | constant index (Int) | 0 | 0 |
- [canonical L138] | 0x02 | CONST_BOOL | constant index (Bool) | 0 | 0 |
- [canonical L139] | 0x03 | LOAD_LOCAL | local slot | 0 | 0 |
- [canonical L140] | 0x04 | STORE_LOCAL | local slot | 0 | 0 |
- [canonical L141] | 0x05 | KILL_LOCAL | local slot | 0 | 0 |
- [canonical L142] | 0x10 | NEG | 0 | 0 | 0 |
- [canonical L143] | 0x11 | POS | 0 | 0 | 0 |
- [canonical L144] | 0x20 | ADD | 0 | 0 | 0 |
- [canonical L145] | 0x21 | SUB | 0 | 0 | 0 |
- [canonical L146] | 0x22 | MUL | 0 | 0 | 0 |
- [canonical L147] | 0x23 | DIV | 0 | 0 | 0 |
- [canonical L148] | 0x24 | MOD | 0 | 0 | 0 |
- [canonical L149] | 0x28 | EQ | 0 | 0 | 0 |
- [canonical L150] | 0x29 | NE | 0 | 0 | 0 |
- [canonical L151] | 0x2A | LT | 0 | 0 | 0 |
- [canonical L152] | 0x2B | LE | 0 | 0 | 0 |
- [canonical L153] | 0x2C | GT | 0 | 0 | 0 |
- [canonical L154] | 0x2D | GE | 0 | 0 | 0 |
- [canonical L155] | 0x30 | CALL | function ID | argument count | 0 |
- [canonical L156] | 0x40 | BRANCH | true block ID | false block ID | 0 |
- [canonical L157] | 0x41 | JUMP | target block ID | 0 | 0 |
- [canonical L158] | 0x42 | RETURN | 0 | 0 | 0 |
+ [branch-copy L134] Tests must record exact source SHA, artifact SHA-256, expected/actual results and CI run. A green authored test suite is not evidence until CI has executed it on the exact commit.
- [canonical L160] Semantics:
- [canonical L161] - CONST_INT/CONST_BOOL push the referenced typed constant.
- [canonical L162] - LOAD_LOCAL pushes an initialized local; STORE_LOCAL pops and stores a value of the declared slot type.
- [canonical L163] - KILL_LOCAL ends the slot lifetime and clears its initialized bit in verifier state. VM execution is a deterministic no-op.
- [canonical L164] - NEG/POS and arithmetic/comparison operations consume/produce the types defined by the ATOM typed-IR contract.
- [canonical L165] - CALL references a valid function ID and exact argument count; arguments are popped in reverse parameter order and one declared result is pushed.
- [canonical L166] - BRANCH pops one Bool and selects operand 0 when true, operand 1 when false.
- [canonical L167] - JUMP changes the current block to operand 0.
- [canonical L168] - RETURN exits with exactly one value of the function result type and an otherwise empty operand stack.
- [canonical L170] Unknown opcode IDs, nonzero flags/reserved/unused operands, invalid indexes, malformed terminators, and opcode/operand-shape mismatches are rejected before execution.
- [canonical L171] 
- [canonical L172] ## 6. Canonical encoding rules
- [canonical L173] 
- [canonical L174] - Function records preserve source declaration order; function IDs are zero-based.
- [canonical L175] - Block records are ordered by ascending block ID.
- [canonical L176] - Code ranges are contiguous in function-ID/block-ID order.
- [canonical L177] - Constants are deduplicated and sorted by type ID then canonical value.
- [canonical L178] - Type table, section order, field widths, and all reserved fields are fixed.
- [canonical L179] - Function names are UTF-8 NFC with no duplicate names.
- [canonical L180] - No implicit padding or alignment bytes are emitted.
- [canonical L181] - Re-encoding the same VerifiedIR and same debug metadata yields byte-identical output.
- [canonical L182] - Debug absence is canonical; an empty DEBUG section must not be emitted.
- [canonical L183] 
- [canonical L184] ## 7. Resource limits (v2.0 defaults)
- [canonical L185] 
- [canonical L186] | Resource | Maximum |
- [canonical L187] |---|---:|
- [canonical L188] | Complete artifact | 16,777,216 bytes |
- [canonical L189] | Functions | 4,096 |
- [canonical L190] | Constants | 65,535 |
- [canonical L191] | Blocks per function | 65,535 |
- [canonical L192] | Total instructions | 1,000,000 |
- [canonical L193] | Locals per function | 65,535 |
- [canonical L194] | Parameters per function | 255 |
- [canonical L195] | Operand stack depth | 1,024 |
- [canonical L196] | Call depth | 64 |
- [canonical L197] | Executed instructions per run | 1,000,000 |
- [canonical L198] | DEBUG records | 1,000,000 |
- [canonical L199] 
- [canonical L200] All limits are checked before allocation and during execution. Arithmetic on lengths/offsets must be checked for overflow before slicing or allocating. Implementations may expose lower operational limits but must never exceed these hard maxima.
- [canonical L201] 
- [canonical L202] ## 8. Decoder, verifier, and VM gates
- [canonical L203] 
- [canonical L204] 1. Decoder validates header, total size, section order/count/flags, all section lengths, canonical fields, and SHA-256.
- [canonical L205] 2. Bytecode verifier validates function/type/constant references, block ranges, terminators, CFG targets, acyclicity, typed stack states, local initialization/lifetimes, call signatures, return paths, and resource bounds.
- [canonical L206] 3. VM accepts only an artifact that has passed both decoding and semantic bytecode verification. It never executes raw/unverified bytes.
- [canonical L207] 4. v1 and v2 decoders remain isolated. Cross-version artifacts are rejected.
- [canonical L208] 5. Runtime uses checked signed i64 arithmetic; overflow and division by zero trap with stable language-level categories. Division truncates toward zero; remainder is dividend minus (truncated quotient × divisor).
- [canonical L209] 6. No file, network, process, environment, reflection, dynamic import, eval, or host-callback opcode exists. This is a language-level deterministic sandbox, not an OS process sandbox.
- [canonical L210] 
- [canonical L211] ## 9. Required test matrix
- [canonical L212] 
- [canonical L213] | ID | Required proof |
- [canonical L214] |---|---|
- [canonical L215] | HDR-01 | exact header bytes, every field, wrong magic/version/flags/reserved/count/size |
- [canonical L216] | SEC-01 | order, duplicates, unknown/missing sections, flags, truncation, trailing bytes |
- [canonical L217] | CST-01 | signed i64 boundaries, Bool 0/1, sort/dedup, invalid type/reserved/duplicate |
- [canonical L218] | TYP-01 | exact type table and unknown IDs |
- [canonical L219] | FUN-01 | function IDs/order, UTF-8/NFC names, duplicate names, type/local/entry references |
- [canonical L220] | BLK-01 | block ranges cover CODE exactly, no overlap/gap, valid terminators and targets |
- [canonical L221] | OPC-01 | every opcode ID, operand shape, zero unused fields, unknown opcode |
- [canonical L222] | INT-01 | digest success and tampering in every covered byte region |
- [canonical L223] | DEC-01 | deterministic decode/re-encode and malformed/boundary artifacts |
- [canonical L224] | VER-01 | typed stack, joins, locals, KILL_LOCAL, calls, cycles, all-path return |
- [canonical L225] | VM-01 | true/false/nested branches, calls, arithmetic and deterministic traps |
- [canonical L226] | LIM-01 | each resource at limit and one beyond |
- [canonical L227] | COMPAT-01 | v0.1/MXBC v1 fixtures and cross-version rejection |
- [canonical L228] | DET-01 | byte-identical repeated builds |
- [canonical L229] | DIFF-01 | reference IR VM and MXBC v2 VM agree on values, traps and traces |
- [canonical L230] 
- [canonical L231] Every CI result records exact commit SHA, workflow run/job, test ID and outcome. Tests merely authored but not executed remain NOT VERIFIED.
- [canonical L232] 
- [canonical L233] ## 10. Change control
- [canonical L234] 
- [canonical L235] This is a Mirror-only frozen v2.0 design contract. Do not change numeric opcode IDs, field widths, section layouts, endianness, canonicalization, digest coverage, or execution semantics in-place. A proposed incompatible change requires a new versioned contract and explicit owner decision. No merge, release, publish, deployment, or production use is authorized by this document.
- [canonical L236] 
```
