# EnvSeismograph

[![CI](https://github.com/KanadeK/envseismograph/actions/workflows/ci.yml/badge.svg)](https://github.com/KanadeK/envseismograph/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/KanadeK/envseismograph)](https://github.com/KanadeK/envseismograph/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

EnvSeismograph compares local, CI, Docker Compose, and Kubernetes environment snapshots, then explains which drift is most likely to break runtime behavior.

![HTML seismograph report](docs/assets/demo-seismograph.svg)

- Finds version, variable, port, volume, locale, and dependency drift.
- Masks secret values while comparing presence and hashes.
- Produces terminal tables, JSON reports, HTML reports, and CI-friendly gate exits.

## Quick Start

```bash
python -m pip install -e ".[dev]"
envseismograph compare examples/snapshots/local.yml examples/snapshots/ci.yml examples/snapshots/prod.yml
envseismograph compare examples/snapshots/local.yml examples/snapshots/prod.yml --format html --output docs/demo-report.html
```

The bundled example snapshots contain 12 intentional differences. A drift gate can fail builds when high-risk differences appear:

```bash
envseismograph compare examples/snapshots/local.yml examples/snapshots/prod.yml --gate high
```

## Privacy Boundary

Secret-looking keys such as `SECRET_KEY`, `TOKEN`, `PASSWORD`, `DATABASE_URL`, and `REDIS_URL` are never printed with raw values. EnvSeismograph stores only whether the key exists plus a SHA-256 hash prefix for equality checks.

## Project Status

Current release: `v0.1.0`.

Public repository sampling did not find an active project with the same name and highly identical MVP scope. See [docs/COMPETITOR_SCAN.md](docs/COMPETITOR_SCAN.md).

## Commands

```bash
make verify
make demo
make package
make release-check
```

Equivalent Python entry points are available in `scripts/` for Windows systems without `make`.

## Features

EnvSeismograph accepts deterministic YAML or JSON snapshots, normalizes their contents, and compares two to four environments. It classifies drift as low, medium, high, or critical and attaches a human-readable explanation to every finding.

Supported dimensions:

- Runtime versions
- Environment variable keys and masked values
- Ports
- Volumes
- Timezone, encoding, and language
- Dependency lock entries

## Non Goals

EnvSeismograph does not collect telemetry, connect to production systems by default, or infer business correctness from configuration alone. Online adapters can be added later, but the domain core remains offline-testable.

## Architecture

The package separates pure logic from adapters:

- `src/envseismograph/domain/` contains Pydantic models, normalization, and comparison rules.
- `src/envseismograph/adapters/` reads snapshot files and emits reports.
- `src/envseismograph/services/` orchestrates analysis use cases.
- `src/envseismograph/cli.py` exposes the user entry point.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Example

```bash
envseismograph compare examples/snapshots/local.yml examples/snapshots/ci.yml examples/snapshots/prod.yml --format json
```

The JSON output includes `summary.total_findings: 12` for the bundled sample and never includes raw secret values.

## Testing

```bash
python -m ruff check .
python -m mypy src
python -m pytest -q --cov=src --cov-report=term-missing --cov-fail-under=80
python -m build
```

## Roadmap

- Add first-class Docker Compose and Kubernetes live adapters.
- Add SARIF export for CI annotations.
- Add richer dependency lock parsers.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

MIT.

