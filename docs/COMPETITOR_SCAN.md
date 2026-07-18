# Competitor Scan

Scan date: 2026-07-18

GitHub account verified with `gh auth status`: `KanadeK`.

Exact GitHub CLI searches completed before development:

- `gh search repos "EnvSeismograph" --sort stars --limit 10`: no results.
- `gh search repos "envseismograph" --sort stars --limit 10`: no results.

Broader `gh search repos` queries for adjacent terms returned GitHub API rate-limit errors during this run. To avoid overstating coverage, adjacent repository sampling below uses public web search results and visible repository metadata.

| Repository | URL | Stars | Updated | Main function | Overlap |
| --- | --- | ---: | --- | --- | --- |
| kubernetes/kompose | https://github.com/kubernetes/kompose | 10.5k | 2026 | Converts Docker Compose to Kubernetes resources | Adjacent Docker/Kubernetes environment concern, but not drift diagnosis |
| github/safe-settings | https://github.com/github/safe-settings | Not sampled | 2026 | Applies and checks repository settings drift | Drift concept overlaps, target domain is GitHub settings |
| sudoviz/driftcop | https://github.com/sudoviz/driftcop | 5 | 2026 | Security drift scanner for MCP servers | Drift and CLI overlap, domain is MCP security |
| hidai25/eval-view | https://github.com/hidai25/eval-view | Not sampled | 2026 | Detects behavior drift in AI-agent evaluations | Drift reporting overlap, domain is agent regression |
| VerifyTests/DiffEngine | https://github.com/VerifyTests/DiffEngine | 235 | 2026 | Launches diff tools for test artifacts | Diff workflow overlap, not environment analysis |
| simolus3/drift | https://github.com/simolus3/drift | 3.2k | 2026 | Dart persistence library | Name adjacency only |
| ryangoree/drift | https://github.com/ryangoree/drift | Not sampled | 2026 | Web3 development library | Name adjacency only |
| rigour-labs/driftbench | https://github.com/rigour-labs/driftbench | Not sampled | 2026 | Benchmark tasks for code/model drift | Drift reporting overlap, not runtime environment comparison |
| compose-spec/compose-spec | https://github.com/compose-spec/compose-spec | Not sampled | 2026 | Docker Compose specification | Input-domain reference, not a comparator |
| kubernetes/kubernetes | https://github.com/kubernetes/kubernetes | Not sampled | 2026 | Container orchestration platform | Deployment target ecosystem, not an environment drift CLI |

Decision: keep `EnvSeismograph` and `envseismograph`. Sampling did not find an active same-name project or a highly identical tool that compares local, CI, Docker Compose, and Kubernetes snapshots with secret-safe explanations and multi-format reports. Differentiation is focused on explainable runtime-failure risk, offline deterministic fixtures, and CI gate exits.

