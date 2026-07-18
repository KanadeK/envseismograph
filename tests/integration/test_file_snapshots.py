from __future__ import annotations

from pathlib import Path

import pytest

from envseismograph.adapters.files import SnapshotLoadError, json_report, load_snapshots
from envseismograph.domain.rules import compare_snapshots


ROOT = Path(__file__).resolve().parents[2]


def test_examples_have_exactly_twelve_masked_findings() -> None:
    snapshots = load_snapshots(
        [
            ROOT / "examples" / "snapshots" / "local.yml",
            ROOT / "examples" / "snapshots" / "ci.yml",
            ROOT / "examples" / "snapshots" / "prod.yml",
        ]
    )

    report = compare_snapshots(snapshots)
    payload = json_report(report)

    assert report.summary.total_findings == 12
    assert "local-secret-value" not in payload
    assert "ci-secret-value" not in payload
    assert "prod-secret-value" not in payload
    assert "local-pass" not in payload
    assert "prod-pass" not in payload


def test_missing_snapshot_raises_actionable_error() -> None:
    with pytest.raises(SnapshotLoadError, match="does not exist"):
        load_snapshots([ROOT / "examples" / "snapshots" / "missing.yml"])

