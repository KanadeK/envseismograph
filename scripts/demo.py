from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "demo-report.html"
JSON_REPORT = ROOT / "docs" / "demo-report.json"


def main() -> int:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    commands = [
        [
            sys.executable,
            "-m",
            "envseismograph.cli",
            "compare",
            "examples/snapshots/local.yml",
            "examples/snapshots/ci.yml",
            "examples/snapshots/prod.yml",
            "--format",
            "html",
            "--output",
            str(REPORT),
        ],
        [
            sys.executable,
            "-m",
            "envseismograph.cli",
            "compare",
            "examples/snapshots/local.yml",
            "examples/snapshots/ci.yml",
            "examples/snapshots/prod.yml",
            "--format",
            "json",
            "--output",
            str(JSON_REPORT),
        ],
    ]
    for command in commands:
        print(f"$ {' '.join(command)}", flush=True)
        completed = subprocess.run(command, cwd=ROOT, check=False)
        if completed.returncode != 0:
            return completed.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

