# F-006 Independent Oracle Coverage and Limits

Mission: MX-ATOM-V09-EXECUTABLE-SEMANTIC-INTEGRITY-REPAIR-001

## Oracle layers

| Layer | Current oracle | Independence | Status |
|---|---|---|---|
| Stable Function Identity | Test-side canonical JSON + SHA-256 recomputation | Independent from production identity helper | Implemented for fixtures |
| Call graph / SCC | Test-side decoded CALL scan + BFS reachability | Independent of production SCC implementation | Implemented for graph fixtures |
| Executable body integrity | Source AST lowering to expected CFG vs separately decoded MXBC CFG | Independent of encoder/decoder representation; shares production CFG lowerer | Implemented, common-mode limitation |
| Six F-002 fixture semantics | Explicit expected original and forged VM values | Hand-specified expected values | Implemented for six cases |
| General language semantics | No second full AST interpreter yet | Not independent | WEAK ORACLE |
| Trusted artifact author | No signature verifier or trusted builder identity | Not implemented | NOT VERIFIED |

## Test separation

The six F-002 regression tests mutate the decoded binary representation, recompute the complete MXBC digest and unkeyed manifest digest, and call the verifier. They do not use the verifier's own canonicalizer to construct the mutation. After the verifier rejects the artifact, the test does not pass that forged artifact to the VM.

Pre-repair VM values were recorded in the initial reproduction CI. The repaired tests compare against the known original values and assert rejection before forged execution.

## Remaining work

- Build a separately specified AST interpreter for the current language subset.
- Add differential tests comparing AST interpreter, compiler-generated CFG and decoded MXBC VM.
- Add generated metamorphic programs with bounded expression/CFG size.
- Add opcode-by-opcode and operand-by-operand mutation coverage for all executable fields.
- Test constant-pool canonicality, malformed offsets/lengths and resource limits independently of the compiler encoder.
- Review the independent oracle implementation with Gemini or another external AI. Until that review occurs, external review status remains NOT VERIFIED.
