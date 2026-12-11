# ATOM String v0.7 — UTF-8, Ownership, Lifetime and ABI Proposal

**Status:** Experimental design and executable Python reference model only. No ATOM String runtime type, MXBC opcode, type-table entry, or bytecode contract change.

## Representation

A String value is a bounded sequence of valid UTF-8 bytes with an explicit byte length. The proposed canonical representation is NFC-normalized UTF-8. The reference model uses a 65,536-byte upper bound aligned with the current lexer literal limit; a future runtime must decide whether that is per value, allocation, or module policy.

## Ownership and lifetime

- An owned String is immutable and owns its byte buffer.
- A borrowed StringView is read-only and retains an owner reference; its byte range must be in bounds and align to UTF-8 code-point boundaries.
- A mutable StringBuffer is a separate builder abstraction. Mutation is not permitted through an immutable String handle.
- Freezing a builder creates an immutable owned snapshot. Subsequent builder mutation cannot alter earlier snapshots.
- A future native implementation must specify reference-counting, region, or move semantics. This proposal does not choose a final runtime strategy.

## Equality and concatenation

Equality compares canonical NFC UTF-8 byte sequences. Canonically equivalent Unicode inputs compare equal after normalization. Concatenation is ordered concatenation of canonical values followed by NFC normalization; the reference model checks the byte limit before allocation. Equality is not locale-sensitive or case-folded.

## Allocation and bounds safety

Constructors and concatenation validate UTF-8, explicit lengths, maximum size, and bounds before exposing a value. Allocation failure must become a defined runtime error; no partially initialized value may escape. Borrowed slices must not split a multi-byte code point. Empty String is valid.

## ABI proposal

The minimal read-only ABI pair is (const uint8_t *data, size_t byte_length). The callee must not retain the pointer beyond the documented borrow lifetime. An owning ABI transfer requires an explicit ownership token/allocator contract; raw pointer transfer is insufficient. Mutating APIs should accept a distinct builder handle, never a pointer to immutable String storage.

## Executable conformance status

mx/string_model_v07.py is an executable Python reference model. Its tests cover UTF-8 byte length, NFC equality, immutable ownership, concatenation, borrowed-view bounds/lifetime, mutable builder snapshots, and size/allocation failure policy. These tests validate the proposal's reference semantics only; they do not test an ATOM VM String implementation.

## Prohibited changes in this mission

No String opcode, MXBC v2 type-table change, binary layout change, opcode renumbering, or permanent contract freeze. Python bootstrap and current Int/Bool VM remain authoritative.
