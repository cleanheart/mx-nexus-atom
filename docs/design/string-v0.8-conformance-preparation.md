# ATOM Native String — V0.8 Conformance and Ownership Preparation

Status: design/conformance preparation only. The executable subject is the Python reference model in `mx/string_model_v07.py`; this is not a native ATOM VM String implementation.

## Representation and ownership contract under investigation

- Canonical payload: strict UTF-8, NFC-normalized, immutable owned bytes with explicit byte length.
- Borrowed view: read-only byte range that retains a strong reference to its owner; range boundaries must coincide with UTF-8 scalar boundaries.
- Mutable construction: separate builder; freezing creates an immutable snapshot that does not alias subsequent builder mutations.
- Concatenation: normalization applies across the join boundary. A production implementation must use overflow-safe preflight and enforce the canonical byte cap after normalization without permitting transient allocation overflow.
- ABI candidate: pointer plus explicit byte length; ownership/borrow/transfer semantics must be explicit. NUL is data, not a terminator.
- Length terminology: byte length, Unicode scalar count, and grapheme-cluster count are distinct. This contract exposes byte length only; no grapheme API is implied.

## Conformance matrix prepared

1. Valid UTF-8 and strict rejection of overlong encodings, surrogate encodings, out-of-range scalars, and truncated sequences.
2. NFC input normalization and normalization across concatenation boundaries.
3. Explicit byte length, embedded NUL, and the configured 65,536-byte bound.
4. Borrow range bounds and scalar-boundary alignment.
5. Owner retention and immutable borrowed views.
6. Builder append, allocation/bounds failure behavior, and immutable freeze snapshots.
7. ABI lifetime and ownership transfer misuse (specification cases; not executable native ABI tests yet).
8. Unicode data-version pinning and cross-version normalization compatibility (open design decision).

## Compatibility boundary

No String type ID, opcode, binary section, MXBC v2 encoder/decoder change, ABI, v0.1 compiler/VM change, or production runtime change is included. Any such change requires a separate compatibility proposal and explicit Project Owner approval.
