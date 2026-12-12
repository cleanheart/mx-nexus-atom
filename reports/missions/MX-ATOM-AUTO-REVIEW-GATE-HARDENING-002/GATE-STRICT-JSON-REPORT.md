# Strict JSON Report

The hardened parser enforces:
- maximum UTF-8 response size: 256 KiB;
- maximum JSON nesting depth: 32;
- strict UTF-8 decoding;
- duplicate object-key rejection;
- rejection of NaN, Infinity and -Infinity;
- malformed JSON and recursion failures returned as validation errors;
- reviewer response top-level fields limited to `findings` and optional `summary`;
- finding objects restricted to the exact finding schema.

Reviewer output is treated as untrusted data. Commands, tool calls and unknown fields are rejected by schema validation and never executed. The adversarial suite covers duplicate keys, non-finite numbers, invalid UTF-8, oversized payloads, excessive nesting and malicious output.
