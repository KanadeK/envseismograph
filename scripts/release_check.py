from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.1.0"
EXPECTED_AUTHOR = "KanadeK <121669563+KanadeK@users.noreply.github.com>"
IGNORED_SCAN_PARTS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "build",
    "dist",
}


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)


def require(condition: bool, message: str) -> int:
    if condition:
        print(f"ok - {message}")
        return 0
    print(f"fail - {message}", file=sys.stderr)
    return 1


def main() -> int:
    failures = 0
    status = run(["git", "status", "--short"])
    is_clean = status.returncode == 0 and status.stdout.strip() == ""
    failures += require(is_clean, "working tree is clean")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    failures += require(f"v{VERSION}" in changelog, "CHANGELOG contains v0.1.0")
    init_file = (ROOT / "src" / "envseismograph" / "__init__.py").read_text(encoding="utf-8")
    failures += require(f'__version__ = "{VERSION}"' in init_file, "package version is consistent")
    artifacts = list((ROOT / "dist-release").glob("*")) if (ROOT / "dist-release").exists() else []
    has_checksums = any(path.name == "SHA256SUMS.txt" for path in artifacts)
    failures += require(has_checksums, "release checksums exist")
    author = run(["git", "log", "--format=%an <%ae>", "--all"])
    unique_authors = sorted(set(author.stdout.splitlines()))
    failures += require(
        unique_authors == [EXPECTED_AUTHOR],
        "all commit authors are KanadeK noreply",
    )
    marker_terms = [
        "TO" + "DO",
        "FIX" + "ME",
        "Not" + "Implemented",
        "place" + "holder",
        "coming " + "soon",
        "lorem " + "ipsum",
    ]
    marker_pattern = "|".join(marker_terms)
    grep = run(["git", "grep", "-nE", marker_pattern])
    failures += require(grep.returncode == 1, "no empty-shell markers are tracked")
    secret_terms = [
        "gh" + "p_",
        "gh" + "o_",
        "s" + "k-[A-Za-z0-9]",
        "pass" + r"word\\s*=",
        "tok" + r"en\\s*=",
    ]
    secret_pattern = re.compile("|".join(secret_terms), re.IGNORECASE)
    leaked = [
        str(path)
        for path in ROOT.rglob("*")
        if path.is_file()
        and not IGNORED_SCAN_PARTS.intersection(path.parts)
        and secret_pattern.search(path.read_text(encoding="utf-8", errors="ignore"))
    ]
    failures += require(not leaked, "no obvious secrets are present")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
