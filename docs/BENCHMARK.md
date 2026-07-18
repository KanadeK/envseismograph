# Benchmark

Benchmark date: 2026-07-18

Dataset: bundled `examples/snapshots/local.yml`, `ci.yml`, and `prod.yml`.

Command:

```bash
envseismograph compare examples/snapshots/local.yml examples/snapshots/ci.yml examples/snapshots/prod.yml --format json
```

Measured local result during development on Windows with CPython 3.14.6:

- JSON comparison command: under one second for three snapshots and 12 findings.
- Full test suite: 10 tests in roughly four seconds with coverage enabled.

CI repeats the same deterministic sample comparison on Linux, Windows, and macOS.
