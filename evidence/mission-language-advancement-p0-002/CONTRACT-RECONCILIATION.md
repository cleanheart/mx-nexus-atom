# Frozen MXBC v2.0 — Field-by-field reconciliation

Reference: `docs/architecture/mxbc-v2-binary-contract-v1.0.md`
Canonical main blob SHA: `c01268d49cda864254cd70cc012f9d88e3df7fac`
Candidate implementation source SHA under test: `90d584b3832942e111bc1d9adf61c3b258e9af16`

| Frozen Contract Reference | Current Source | Mismatch found | Correction | Test Evidence |
|---|---|---|---|---|
| §2 Header: 24 bytes; exact magic/version/flags/count/reserved/total | `mx/bytecode_v2.py` header pack/unpack | No new mismatch found in inspected source | Retained canonical 24-byte little-endian header and strict checks | Full suite PASS on exact SHA; 367 tests |
| §3 Section envelope: u16 ID, u16 zero flags, u32 length; increasing IDs | `_pack_section`, `decode_mxbc_v2` | No new mismatch found | Retained strict order/flags/length/required-section checks | Existing section flags/order/truncation tests; exact CI PASS |
| §4.1 CONSTANTS: u32 count + 16-byte records (u8 type, 7 zero, 8-byte value) | encoder/decoder in `mx/bytecode_v2.py` | Earlier candidate used 12-byte records | Encoder and decoder use 16-byte records; validate seven reserved bytes and Bool payload padding | `test_wire_record_widths_match_frozen_mxbc_v2_contract` |
| §4.1 canonical order: Int signed numeric ascending, Bool false then true | `_const_key`, encoder sort, decoder ordering | Earlier candidate sorted little-endian byte sequences | Encoder sorts Int by decoded signed i64 value; decoder enforces same order | `test_signed_int_constants_are_sorted_numerically` |
| §4.2 TYPES: u16 count then (type_id:u8,reserved:u8) records | `t_payload` and strict `tp` check | Candidate emitted only two type IDs, omitting per-record reserved bytes | Emits exact bytes `02 00 01 00 02 00`; decoder requires exact six-byte table | Exact TYPES bytes assertion in `test_wire_record_widths_match_frozen_mxbc_v2_contract` |
| §4.3 FUNCTIONS: function ID u32, name length u16/name, parameter count u16/types, result u8, local count u16/types, entry block u32, block count u32, then descriptors | function encoder and decoder in `mx/bytecode_v2.py` | Previous candidate used u8 parameter count and serialized function-level code_start/code_count | Uses u16 parameter count; removes function-level code_start/code_count from wire record | Round-trip call/parameter tests and field-order assertions; exact CI PASS |
| §4.3 Block Descriptor: three u32 fields; block ranges contiguous and cover CODE once | encoder/decoder block descriptor handling | No mismatch remained after function record correction | Per-block first instruction/count retained; decoder checks contiguous ordered ranges and exact CODE coverage | Round-trip and malformed/semantic verification tests |
| §4.4 CODE: u32 count + 16-byte instruction records; unused operands/reserved zero | `struct.pack/unpack("<BBHIII")` and opcode validation | No new mismatch found | Retained fixed-width records and strict reserved/unused operand validation | Existing malformed opcode, section and semantic tests; exact CI PASS |
| §4.5 DEBUG: u32 count + 24-byte six-u32 records | DEBUG encoder/decoder | Earlier candidate used 16-byte five-field records | Uses six u32 values including source_end_byte | DEBUG round-trip and record-width tests; exact CI PASS |
| §4.6 INTEGRITY: exactly 36-byte payload, u16 algorithm, u16 digest length, SHA-256 | integrity encoder/decoder | Earlier candidate used u32 algorithm and omitted digest length | Uses `<HH32s`; validates algorithm=1 and length=32 | Integrity tamper and exact payload-size assertions; exact CI PASS |
| §1, §4, §6 Endianness, UTF-8 NFC, no implicit padding, canonical encoding | encoder/decoder | No additional mismatch identified in inspected fields | Little-endian fixed formats; NFC/UTF-8 and reserved checks retained | Existing name and deterministic re-encoding tests |
| §7–§8 bounds, references, verifier gate | decoder + `verify_cfg` + runtime | No comprehensive audit of every configured resource boundary completed in this mission | Existing hard limits and decode→verify→execute gate retained; broader boundary matrix remains future work | Existing resource-limit tests; full CI pending |

## Function descriptor conclusion

Frozen v2.0 has no function-level serialized `code_start` or `code_count`. The candidate encoder no longer emits them. Decoder derives each function's code range from its ordered block descriptors and enforces contiguous coverage of the CODE array. `parameter_count` is serialized as u16; the v2.0 hard maximum remains 255.

## Contract provenance

The branch-local contract document was replaced byte-for-byte with the document fetched from frozen `main`. Its resulting blob SHA is exactly `c01268d49cda864254cd70cc012f9d88e3df7fac`. No canonical main file was changed.


## Executed evidence

Final candidate SHA: `6dea33cc6f1999b0c0020c4a0db2205261e532d7`. GitHub Actions Run [47967456441](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967456441) completed successfully. Full repository suite: 367 tests; dedicated frozen MXBC v2 contract suite: 4 tests; both passed. The CI run validates the exact final PR source SHA.
