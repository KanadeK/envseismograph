# Architecture

EnvSeismograph uses a small layered architecture:

- Domain models define normalized snapshots and drift findings.
- Domain rules compare snapshots without filesystem, network, or CLI dependencies.
- Adapters load snapshot files and write rendered reports.
- Services compose adapters and rules into user-facing workflows.
- The CLI translates command options into service calls and exit codes.

The comparison engine accepts two to four snapshots and returns a `ComparisonReport`. This keeps tests fast and deterministic while leaving room for future Docker Compose, Kubernetes, and CI adapters.

