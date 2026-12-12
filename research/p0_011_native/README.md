# P0-011 isolated native language prototype

This research prototype is outside the production compiler. It parses ATOM
source, binds control transfers to lexical loops, validates symbolic flow, and
runs an in-memory symbolic graph. It does not encode, read, or execute MXBC.
The independent test oracle walks source ASTs instead of executing the CFG.

From the repository root, with Python 3.12:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 python3 -m unittest discover -s research/p0_011_native/tests -v
```

The authorized source baseline is
`373275f5153abac907ae693b6709670be1fdae8a`. The research folder is additive.
QA-06 production metering, MXBC 2.0 nonzero-entry conformance, MXBC 3.0
specification/Freeze, production integration, and executable artifacts are
explicitly outside scope. A symbolic test pass is not bytecode conformance.
