# P0-011 | Test results
**Mission:** MX-ATOM-P0-011-LANGUAGE-PROTOTYPE-001 · **Base:** `373275f5153abac907ae693b6709670be1fdae8a` · **Tested prototype commit:** `d23f5eb3d23894bb1a45165dbf78ae6acb0f2d9b` · **Branch:** `research/atom-p0-011-language-prototype-001`.

CPython 3.12.16, Linux x86_64. [Command](P0-011-PROTOTYPE-DESIGN.md). Independent suite and executed exact GitHub blob readback each passed **17/17** methods, including all 15 requested scenarios plus deterministic CFG/function boundary and convergence rejection. 25 JSONL evidence rows; seeds 0 and 983 and remote-readback outputs were byte-identical. Raw JSONL SHA-256 `0344949af3eaba3c8e416a0d0d2d0588750e1118d1e5d575d12a9f7e4fd6986f`.

| Cases | Expected and observed |
|---|---|
| 01–03 for continue, first break, while continue | 3; 0; 3. For update 3/0; while guard 4. |
| 04–06 inner break, inner continue, outer continuation | 22; 26; 22. Own-loop targets and oracle visit counts match. |
| 07–08 nested return, zero trip | 7 (no update); 11 (no body visit; synthetic unsafe LOAD rejects). |
| 09–10 mixed join, transfer cleanup | Shared LOAD/KILL reject, edge-only cleanup passes; result 6 with init/body killed 1/2 times. |
| 11–12 dead valid/malformed | `SRC_UNREACHABLE` vs parse `syntax`. |
| 13–15 quoted, Unicode, lifetime | String comparison returns 2; contextual assignment 7; LF/CRLF bytes correct; loop results 3/6 and escaped local rejects. |
| 16–17 independent additions | Identical symbolic CFG, cross-function transfer rejects; latch invalidates optimistic header LOAD. |

[Raw stdout](../evidence/qa-evidence.jsonl) · [unittest stderr](../evidence/unittest.txt). Full repository regression and GitHub Actions are not claimed; executed the isolated suite.
