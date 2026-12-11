# Changelog

## MX-ATOM V0.8 — M2/M5 corrective repair (2026-12-11, local commit `744a201`)

- M2: independent oracle expected recomputation, original signature
  recomputation from expected/actual, opcode/construct identity beyond integer
  delta, forged/wrong-expected/no-failure rejection, ADD-selective
  `41+(7)` regression with minimized source/expected/actual assertions, real
  campaign failure branch, and controlled runtime/parse/semantic error handling.
- M5: fully consistent alternate MXBC with stale `artifact_digest` rejection,
  `build.identity`/source binding, CFG/source-map reconstruction and binding,
  forged self-consistent core rejection, error/docstring/CLI consistency, and
  explicit post-emission defense-in-depth documentation for the v0.6 emission
  path.
- Tests: 25 M2, 26 M5, 16 adversarial C1/C2/C3, 14 V0.1+bytecode, 4 frozen
  MXBC v2; full suite 806/806 OK locally.
- CI workflow focused jobs updated and a dedicated M2/M5 adversarial job added.
- The implementation is committed locally at `744a201d5cb45f5a9827bd88c5a705d9e1d97e74`.
  Push, corrective PR and new Actions runs are BLOCKED by HTTP 403 write access
  from the available GitHub credential. No merge/release/deploy is authorized.

## MX-ATOM V0.8 — M2/M5 repair (2026-12-11)

- Added immutable original-failure evidence and failure-signature-preserving property minimization.
- Added deterministic candidate ordering and final reproducer replay through the V0.8 compiler/VM path.
- Added direct SHA-256 equality enforcement between MXBC bytes and the stored artifact digest.
- Added M2 minimizer and M5 provenance adversarial regression tests.
- GitHub Actions Run #552 passed: 767 full-suite tests, 4 focused M2 tests, 12 focused M5 tests; compatibility and frozen MXBC v2 contract regressions also passed.
- Independent QA review remains pending; no merge or release is authorized.
