# Changelog

## MX-ATOM V0.8 — M2/M5 repair (2026-12-11)

- Added immutable original-failure evidence and failure-signature-preserving property minimization.
- Added deterministic candidate ordering and final reproducer replay through the V0.8 compiler/VM path.
- Added direct SHA-256 equality enforcement between MXBC bytes and the stored artifact digest.
- Added M2 minimizer and M5 provenance adversarial regression tests.
- GitHub Actions Run #552 passed: 767 full-suite tests, 4 focused M2 tests, 12 focused M5 tests; compatibility and frozen MXBC v2 contract regressions also passed.
- Independent QA review remains pending; no merge or release is authorized.
