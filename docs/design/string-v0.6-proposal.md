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


## Candidate representation and alternatives

The leading candidate is an immutable UTF-8 payload with an explicit byte length. A future runtime object may use an opaque handle referring to a heap allocation; the ABI must not expose an unstable Python object or assume NUL termination. UTF-16 and UTF-32 remain alternatives for backend-specific evaluation, but are not selected.

| Design area | Candidate | Alternative / unresolved risk |
|---|---|---|
| Source ingress | Unicode text validated as NFC, then UTF-8 bytes | Raw byte source requires an explicit decoder and error-span model |
| Runtime payload | Immutable UTF-8 bytes + byte length | UTF-16/UTF-32 simplify some indexing but complicate interoperability |
| Ownership | Owned immutable object; explicit borrowed view for bounded lifetime | Reference counting, tracing GC, and arena ownership all need a runtime-wide policy |
| Lifetime | Borrowed view cannot escape owner scope | Static lifetime checking is not yet available |
| Mutation | No in-place mutation; concatenation allocates a new owned object | Mutable string buffers need aliasing and copy-on-write rules |
| Allocation | Checked allocator with explicit out-of-memory failure | Arena-only allocation may retain memory too long |
| Indexing | Byte indexing is internal only; public operations must specify scalar or grapheme semantics | Unicode grapheme segmentation is substantially more complex |
| Equality | Candidate NFC-normalized scalar equality | Byte equality is faster but makes canonically equivalent sequences unequal |
| Concatenation | Validate total byte length and normalize boundary result to NFC | Boundary normalization can require copying and extra allocation |
| ABI | Opaque handle with explicit owned/borrowed transfer rules | Pointer+length is insufficient without owner/lifetime contract |

## Proposed semantic rules (not frozen)

- String values are immutable.
- Runtime representation stores valid UTF-8 and an explicit byte length; it is not implicitly NUL-terminated.
- Construction validates UTF-8 and applies the selected normalization policy.
- Equality compares normalized Unicode scalar sequences, not locale-sensitive collation.
- Concatenation creates a new owned value, checks overflow and maximum allocation, and preserves the selected normalization invariant.
- Indexing/slicing semantics are deferred; byte offsets must never be silently treated as character indexes.
- Native ABI must specify who allocates, who releases, whether a value is borrowed, and how long it remains valid.

These are design candidates only. The language owner must approve the semantic contract and ABI before implementation. No MXBC v2 type ID or opcode is added by this proposal.
