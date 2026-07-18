# Privacy and Security

EnvSeismograph defaults to value masking. Sensitive keys are detected by name and represented as:

- `present`: whether the key exists in a snapshot.
- `hash`: a short SHA-256 prefix of the value for equality checks.
- `display`: always redacted for sensitive values.

The tool does not send snapshot data to external services. The bundled examples are synthetic and safe to publish.

