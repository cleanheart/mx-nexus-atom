# MXBC v2.0 Canonical Binary Contract v1.0

Status: OWNER-AUTHORIZED CANONICAL CONTRACT CANDIDATE — implementation and acceptance tests under Mirror PR #11; freeze/release remains review-gated.
Authority: Project Owner authorization in the MX-ATOM compatibility work session.
Parent design: `atom-control-flow-mxbc-v2-spec-v1.0.md`.
This document resolves the missing linked contract. It is normative. No implementation may infer unspecified bytes.

## 1. Primitive encoding and canonicality

All integers are unsigned little-endian unless explicitly signed. Signed Int constants use two's-complement i64. UTF-8 strings MUST be valid UTF-8, NFC-normalized, non-empty where used as identifiers, and contain no NUL. All reserved and padding bytes are zero. All count/length arithmetic is checked before slicing or allocation. Duplicate identifiers, duplicate sections, duplicate constants, noncanonical ordering, and unknown values are rejected. No trailing bytes are permitted.

Wire types: u8, u16, u32, u64 and i64 have their usual fixed widths. A byte sequence is exactly its stated length; there is no implicit terminator or alignment padding.

## 2. Header (24 bytes)

Offset / width / field:
- 0 / 4 / ASCII `MXBC`
- 4 / 1 / major = 2
- 5 / 1 / minor = 0
- 6 / 2 / header_size = 24
- 8 / 4 / flags = 0
- 12 / 2 / section_count = 5 or 6
- 14 / 2 / reserved = 0
- 16 / 8 / total_size = exact complete artifact byte length, including final INTEGRITY envelope and payload.

The header is not covered by the integrity digest because the digest covers every byte preceding the INTEGRITY section envelope, and therefore includes the header.

## 3. Section envelope

Each section envelope is exactly: section_id u16, section_flags u16 (=0), payload_length u32, then exactly payload_length bytes. Sections MUST be strictly increasing by ID and appear once:
1 CONSTANTS (required)
2 TYPES (required)
3 FUNCTIONS (required)
4 CODE (required)
5 DEBUG (optional)
6 INTEGRITY (required, final)

Section 5 may be absent. Unknown IDs, duplicate/out-of-order IDs, nonzero flags, missing required sections, incorrect lengths, truncation and trailing data are errors.

## 4. CONSTANTS payload

u32 count, followed by count records of exactly 12 bytes:
- type_id u8 (1=Int, 2=Bool)
- reserved[3] = zero
- value[8]: Int is signed two's-complement i64 LE; Bool is byte 0 or 1 followed by seven zero bytes.

Records are strictly sorted by (type_id, canonical value bytes) and unique. The encoder collects constants from instructions and emits the canonical sorted table. CONST_INT and CONST_BOOL reference this table by u32 index. A reference's type MUST agree with the opcode.

## 5. TYPES payload

u16 count, followed by count one-byte type IDs. v2.0 requires exactly two entries in this exact order: 1=Int, 2=Bool. No aliases, extensions or user-defined types are supported in minor 0.

## 6. FUNCTIONS payload

u32 function_count, u32 program_entry_function_id, then records in function-ID order. Function ID is the zero-based source declaration index and MUST be contiguous. The program entry ID MUST be less than function_count.

Each record:
- function_id u32
- name_length u16
- parameter_count u8
- result_type_id u8
- local_count u16
- reserved u16 = 0
- entry_block_id u32
- block_count u32
- code_start u32 (global instruction index)
- code_count u32
- name[name_length] UTF-8 NFC bytes
- parameter_type_ids[parameter_count] (one byte each)
- local_type_ids[local_count] (one byte each)
- block descriptors[block_count], each exactly 12 bytes: block_id u32, first_instruction u32, instruction_count u32.

Block IDs MUST be contiguous from zero per function. Block descriptors are ordered by block ID, cover the function's code range exactly once, have nonzero instruction_count, and the last instruction in each block MUST be exactly one terminator. The first block descriptor MUST identify entry_block_id. The first descriptor's first_instruction MUST equal code_start; each following descriptor starts immediately after the prior descriptor. Sum of descriptor instruction_count MUST equal code_count. Parameter count <= 255; local count <= 65535; block_count and code_count obey resource limits. The first parameter_count local types MUST exactly equal parameter_type_ids.

Function names are unique. Calls refer to function IDs, not names. Function IDs preserve source declaration order.

## 7. CODE payload

u32 instruction_count, followed by exactly instruction_count fixed-width records of 16 bytes:
- opcode u8
- flags u8 (=0)
- reserved u16 (=0)
- operand_a u32
- operand_b u32
- operand_c u32

Opcode IDs and operand meanings are frozen by `mx/opcodes_v2.py`. All unused operand fields MUST be zero. CONST_* uses operand_a=constant index. LOAD_LOCAL, STORE_LOCAL, KILL_LOCAL use operand_a=local slot. CALL uses operand_a=function ID and operand_b=argument count. BRANCH uses operand_a=true block ID and operand_b=false block ID. JUMP uses operand_a=target block ID. Other zero-operand instructions use all-zero operands. RETURN has no operand; its return value is the sole stack value.

Block targets are local to the containing function. Instructions may not branch across functions. The decoder preserves instruction order and block descriptors exactly.

## 8. DEBUG payload (optional)

u32 record_count, then exactly record_count records of 16 bytes:
- function_id u32
- instruction_index u32 (global CODE index)
- source_byte_offset u32
- line u16 (1-based)
- column u16 (1-based Unicode-scalar column)

Records are strictly sorted by (function_id, instruction_index), unique, in-range, and refer to valid function/instruction pairs. Debug data has no execution semantics. v2.0 encoder may omit DEBUG; if supplied it MUST be canonical. Debug records are bounded by MAX_DEBUG_RECORDS.

## 9. INTEGRITY payload

Exactly 36 bytes:
- algorithm_id u32 = 1 (SHA-256)
- digest[32] = SHA-256 of every artifact byte from offset zero up to, but excluding, the INTEGRITY section envelope.

The INTEGRITY section MUST be final, flags zero, and payload length exactly 36. A digest mismatch is rejected before semantic verification. The digest is not a signature and does not establish provenance or program safety.

## 10. Opcode registry and instruction semantics

Numeric IDs and operand widths in `mx/opcodes_v2.py` are normative. The 16-byte record layout above is invariant throughout major version 2. Unknown IDs are rejected. All arithmetic uses checked signed i64; Bool is not an Int. DIV truncates toward zero; MOD = dividend - trunc_quotient * divisor. CALL arguments are popped in reverse stack order according to the callee signature. BRANCH consumes one Bool. JUMP consumes nothing. RETURN requires exactly one value of declared result type and an otherwise empty stack. KILL_LOCAL clears a currently initialized local and has no runtime value-stack effect.

## 11. Resource limits

The v2.0 defaults are those declared by `mx/opcodes_v2.py`: artifact 16 MiB; 4096 functions; 65535 constants; 65535 blocks/function; 1,000,000 instructions; 65535 locals/function; 255 parameters/function; operand stack depth 1024; call depth 64; executed instruction budget 1,000,000; debug records 1,000,000. Implementations MUST reject at the first value above each limit, before unbounded allocation. API callers may lower limits, never raise them above the hard maxima.

## 12. Version and conversion policy

A v1 decoder accepts only its exact v1 major and legacy layout. A v2 decoder accepts only major=2, minor=0, header_size=24 and this exact section contract. There is no sniffing fallback, reinterpretation, downgrade, or implicit conversion. Unknown minor versions are rejected. Conversion is a separate explicit operation and MUST report unsupported semantics; it MUST NOT silently erase branches, Bool typing, calls, or debug metadata. A conversion that cannot preserve semantics fails.

## 13. Acceptance requirements

A conforming implementation MUST demonstrate:
- byte-for-byte deterministic encoding for identical verified IR and metadata;
- decode(encode(x)) semantic equality for supported CFG programs;
- encode(decode(bytes)) byte equality for every accepted canonical artifact;
- digest validation and rejection of malformed envelopes, lengths, sections, fields, constants, IDs, CFG and opcodes;
- VM execution only after decode and semantic bytecode verification;
- explicit v1/v2 cross-decode rejection;
- differential agreement between verified CFG/IR execution and MXBC v2 execution for values, traps and instruction-budget behavior;
- complete v0.1 and MXBC v1 regression tests.

Tests must record exact source SHA, artifact SHA-256, expected/actual results and CI run. A green authored test suite is not evidence until CI has executed it on the exact commit.
