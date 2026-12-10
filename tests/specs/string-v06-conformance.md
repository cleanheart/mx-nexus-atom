# String v0.6 — Design Conformance Test Specification (Not Runtime Support)

Status: RESEARCH / PROPOSAL ONLY. No String type is implemented or added to MXBC v2.

| ID | Area | Proposed invariant | Conformance test before implementation |
|---|---|---|---|
| STR-001 | Source encoding | Source text is valid Unicode NFC and UTF-8 encoded | Reject malformed UTF-8 at file ingress; reject non-NFC source with exact byte span |
| STR-002 | Runtime representation | Candidate representation is immutable UTF-8 byte sequence plus byte length | Round-trip every Unicode scalar sequence; byte length must be explicit |
| STR-003 | Ownership | Every runtime string has one documented owner or an immutable borrowed view with bounded lifetime | Detect use-after-owner-scope in debug runtime; reject escaping borrowed views |
| STR-004 | Lifetime | Borrowed string lifetime cannot exceed source owner lifetime | Positive nested-borrow tests and negative return/closure escape tests |
| STR-005 | Mutability | Initial proposal: strings are immutable values; concatenation returns a new owned value | Verify source operands remain unchanged after concatenation |
| STR-006 | Allocation | Allocation is checked, bounded, and failure is explicit; no silent truncation | Test size overflow, allocation failure injection, and maximum-size boundary |
| STR-007 | Bounds | Index/slice APIs use checked UTF-8 byte boundaries or explicitly scalar-indexed operations | Reject continuation-byte slicing and out-of-range indexes |
| STR-008 | Equality | Equality compares canonical runtime content under a documented normalization policy | Test ASCII, Bengali, Arabic, combining marks, and NFC/NFD behavior |
| STR-009 | Concatenation | Concatenation validates total length and preserves valid UTF-8 | Test empty, large, mixed-script, and overflow cases |
| STR-010 | ABI | Public ABI passes an opaque handle or pointer+length with explicit ownership convention | Cross-module call/return tests; no implicit borrowed-to-owned conversion |
| STR-011 | GC/allocator | Allocation strategy and reclamation model are specified before runtime implementation | Stress allocation/reclamation and leak/use-after-free tests |
| STR-012 | Bytecode | Any future String type ID/opcode requires a separately reviewed contract revision | Assert Frozen MXBC v2 bytes and type table remain unchanged |

## Open design decisions

1. UTF-8 as runtime storage is the leading candidate; UTF-16/UTF-32 are not selected.
2. Immutable owned strings plus explicit borrowed views are proposed; lifetime syntax/analysis is not yet specified.
3. Equality normalization policy (byte equality vs NFC scalar equality) requires a language-level decision.
4. Concatenation allocation and failure semantics require an allocator contract.
5. ABI representation must be coordinated with a future native backend.

No item in this proposal authorizes String runtime support or changes the frozen MXBC v2 contract.
