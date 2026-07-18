from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SNAPSHOTS = [
    "examples/snapshots/local.yml",
    "examples/snapshots/ci.yml",
    "examples/snapshots/prod.yml",
]


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "envseismograph.cli", *args],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_cli_json_reports_twelve_findings_without_secret_leaks() -> None:
    result = run_cli("compare", *SNAPSHOTS, "--format", "json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["summary"]["total_findings"] == 12
    assert "prod-secret-value" not in result.stdout
    assert "local-pass" not in result.stdout


def test_cli_html_output_file_and_baseline_are_real(tmp_path: Path) -> None:
    html_path = tmp_path / "report.html"
    baseline_path = tmp_path / "baseline.json"

    result = run_cli(
        "compare",
        *SNAPSHOTS,
        "--format",
        "html",
        "--output",
        str(html_path),
        "--save-baseline",
        str(baseline_path),
    )

    assert result.returncode == 0
    assert "EnvSeismograph Report" in html_path.read_text(encoding="utf-8")
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    assert baseline["name"] == "local"
    assert "local-secret-value" not in html_path.read_text(encoding="utf-8")


def test_cli_gate_returns_nonzero_for_high_drift() -> None:
    result = run_cli("compare", *SNAPSHOTS, "--gate", "high")

    assert result.returncode == 2
    assert "drift findings" in result.stdout

