from __future__ import annotations

from pathlib import Path

from envseismograph.adapters.files import load_snapshots
from envseismograph.domain.models import ComparisonReport, Severity
from envseismograph.domain.rules import compare_snapshots


def analyze_snapshot_paths(paths: list[Path], gate: Severity | None = None) -> ComparisonReport:
    snapshots = load_snapshots(paths)
    return compare_snapshots(snapshots, gate=gate)

