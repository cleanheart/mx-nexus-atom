# P0-011 | Prototype design
**Mission:** MX-ATOM-P0-011-LANGUAGE-PROTOTYPE-001 · **Base:** `373275f5153abac907ae693b6709670be1fdae8a` · **Tested prototype commit:** `d23f5eb3d23894bb1a45165dbf78ae6acb0f2d9b` · **Branch:** `research/atom-p0-011-language-prototype-001`.

Research only: source → immutable AST → typed binding → outcomes → verified symbolic CFG → in-memory interpreter. The independent source-tree oracle does not reuse the binder, CFG, dataflow, or interpreter; it shares the prototype syntax parser. No binary encoding/decoding or MXBC execution path is imported. Neither baseline `mx/` nor accepted production files are touched.

Run from repository root, Python 3.12:
```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 QA_EVIDENCE=1 python3 -m unittest discover -s research/p0_011_native/tests -v
```
`QA_EVIDENCE=1` writes structured text to stdout and unittest results to stderr. Symbolic trace/fuel is for research and not QA-06 evidence. Language grammar and cleanup do not add late-init declarations or slot reuse.
