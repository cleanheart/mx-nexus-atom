# F-006 Semantic Decision Register

Status: OPEN — NO FREEZE AUTHORIZED
Baseline: mission/atom-v0-9-adversarial-graph-invariants-001 @ 460425f47aa12450b7ba7a7dd9260e55ff5b26b2
Frozen MXBC v2.0 blob: c01268d49cda864254cd70cc012f9d88e3df7fac

| ID | Topic | Existing evidence | Proposal | Owner decision / unresolved | Risk |
|---|---|---|---|---|---|
| D-001 | Int width | reference checks i64; MIN/MAX parity NOT VERIFIED | signed i64 checked | approve width and MIN spelling | backend/reference divergence |
| D-002 | Overflow | _checked_int; VM parity absent | runtime trap; no wrap/saturate | exact categories; constant overflow compile error or trap? | trap mismatch |
| D-003 | Division | truncates toward zero; zero traps | truncating division | MIN/-1 and MIN%-1 behavior | target mismatch |
| D-004 | Precedence | Pratt map comparison=1, add=2, mul=3, unary=4; left associative | adopt map | approve comparison shared precedence | parser common-mode |
| D-005 | Scope | lexical environments; shadowing rejected | lexical scopes, no shadowing, for binding loop-local | confirm branch/loop visibility | binding drift |
| D-006 | Typing | Int/Bool; exact signature | no casts; same-type equality | approve equality scope | coercion ambiguity |
| D-007 | Recursion | v0.9 interpreter/fixtures support mutual recursion with limits | bounded recursion | normative budgets or profile limits? | host exhaustion |
| D-008 | Branch/loops | if/else, while, counted for present | retain | confirm definite-return/loop nonexecution | CFG/VM mismatch |
| D-009 | break/continue | absent from supported grammar | reject M0 | approve deferral or extension | silent unsupported acceptance |
| D-010 | String | lexer recognizes literals; checker partial String branch; v0.9 reference rejects unsupported; v0.7 says design-only | no executable String M0 | token-only rejection or future literal-only profile? | false support claim |
| D-011 | multilingual keywords | multilingual frontend exists; exact aliases not audited | explicit versioned aliases | approve exact Bengali/Arabic aliases/collisions | AST divergence |
| D-012 | numerals | lexer scans ASCII digits | ASCII only M0 | approve Bengali/Arabic-Indic and mixed forms | parser divergence |
| D-013 | Unicode | lexer rejects non-NFC; reference requires NFC | reject non-NFC; preserve bytes | join controls, Unicode version, confusables | spoofing/identity |
| D-014 | function identity | NFC name + parameter Type IDs; rename-sensitive | preserve schema v1 | logical stable IDs for translated names? | multilingual identity mismatch |
| D-015 | alpha-normalization | v0.6 excludes local spelling; v0.9 structural model | local rename invariant; function rename sensitive | approve provenance/semantic digest separation | false equivalence |
| D-016 | ordering | stable identity excludes ordinal; MXBC IDs source order | semantic canonical sort; artifact source order | approve domain separation | frozen contract violation |
| D-017 | independent parser | audit PARTIAL; shared lexer/parser/AST | independent grammar parser/validator | approve approach/resources | common-mode defect |
| D-018 | oracle architecture | tree walker independent of CFG/VM, shared front-end; separate graph model | retain 3 paths, add parser independence | accept parser independence as M0 gate? | false independence |
| D-019 | thresholds | discovery targets >=10,000 cases; zero mismatches; 100% trap/fixture/graph parity; >=90% mutation; 3 exact-SHA green CI | retain as targets | approve denominator, mutant/trap corpus and graph bounds | vanity metrics |
| D-020 | freeze governance | Owner approval required | proposal only | Owner signs version, decisions and exclusions | accidental de facto contract |

## Evidence quality
- F-006 coverage report called general language semantics a WEAK ORACLE.
- v0.9 mission evidence verdict PARTIAL and does not claim parser independence.
- Parser independence report documents shared production lexer, parser and AST classes.
- Differential closure marks i64 boundary parity, overflow/underflow, division/modulo edges, nested flow and malformed-source parser parity NOT VERIFIED.
- Historical test counts/CI IDs apply only to their recorded SHA, not automatically to current HEAD.

## Owner decision record
Record each decision with ID, selected option/rationale, approver/date, spec version, compatibility impact and required fixtures. No approval is inferred from silence. Until mandatory decisions are recorded, status remains OPEN / NOT FROZEN.
