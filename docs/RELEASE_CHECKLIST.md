# Release Checklist

- Verify GitHub login is `KanadeK`.
- Set local Git author to `KanadeK <121669563+KanadeK@users.noreply.github.com>`.
- Run `python -m pip install -e ".[dev]"`.
- Run `make verify`.
- Run `make demo`.
- Run `make package`.
- Commit with clean authorship.
- Push `main`.
- Wait for CI, security, and Pages workflows to complete.
- Confirm Pages HTTP 200.
- Create annotated tag `v0.1.0`.
- Create GitHub Release with `dist-release/*`.
- Audit remote commits and contributors.

