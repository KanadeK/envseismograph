from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs" / "demo-report.html"
JSON_REPORT = ROOT / "docs" / "demo-report.json"
SVG_REPORT = ROOT / "docs" / "assets" / "demo-seismograph.svg"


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
    _write_svg_preview(JSON_REPORT, SVG_REPORT)
    return 0


def _write_svg_preview(json_report: Path, svg_report: Path) -> None:
    payload = json.loads(json_report.read_text(encoding="utf-8"))
    counts = payload["summary"]["by_severity"]
    rows = [
        ("critical", counts["critical"], "#b91c1c"),
        ("high", counts["high"], "#ea580c"),
        ("medium", counts["medium"], "#ca8a04"),
        ("low", counts["low"], "#2563eb"),
    ]
    bars = []
    for index, (label, count, color) in enumerate(rows):
        y = 140 + index * 54
        width = 58 * int(count)
        bars.append(
            f'<text x="64" y="{y + 24}" class="label">{label}</text>'
            f'<rect x="170" y="{y}" width="{max(width, 10)}" height="34" rx="6" fill="{color}"/>'
            f'<text x="{190 + max(width, 10)}" y="{y + 24}" class="count">{count}</text>'
        )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="960" height="420"
  viewBox="0 0 960 420" role="img"
  aria-label="EnvSeismograph sample report with 12 findings">
  <style>
    .title {{ font: 700 38px system-ui, sans-serif; fill: #17202a; }}
    .sub {{ font: 500 18px system-ui, sans-serif; fill: #475569; }}
    .label {{ font: 700 17px system-ui, sans-serif; fill: #1f2937; text-transform: uppercase; }}
    .count {{ font: 700 20px system-ui, sans-serif; fill: #17202a; }}
    .panel {{ fill: #ffffff; stroke: #d8dee8; }}
  </style>
  <rect width="960" height="420" fill="#f7f8fa"/>
  <rect x="28" y="28" width="904" height="364" rx="8" class="panel"/>
  <text x="64" y="82" class="title">EnvSeismograph sample drift report</text>
  <text x="64" y="114" class="sub">
    local vs ci vs prod &middot; 12 deterministic findings &middot; secret-safe output
  </text>
  {"".join(bars)}
</svg>
"""
    svg_report.parent.mkdir(parents=True, exist_ok=True)
    svg_report.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
