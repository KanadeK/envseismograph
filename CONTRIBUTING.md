# Contributing

Thank you for improving EnvSeismograph. Please keep the domain core deterministic and testable without network access.

## Development

```bash
python -m pip install -e ".[dev]"
make verify
```

Pull requests should include tests for new rules, adapters, and CLI behavior. Do not include secrets or environment dumps from real systems.

