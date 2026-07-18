# Benchmark

Benchmark date: 2026-07-18

Dataset: bundled `examples/snapshots/local.yml`, `ci.yml`, and `prod.yml`.

Command:

```bash
envseismograph compare examples/snapshots/local.yml examples/snapshots/ci.yml examples/snapshots/prod.yml --format json
```

Result target for v0.1.0: complete the sample comparison in under one second on a typical developer laptop. The final measured result is recorded during release validation.

