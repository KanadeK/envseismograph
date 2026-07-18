from __future__ import annotations

import pytest

from envseismograph.domain.models import Severity
from envseismograph.domain.normalization import normalize_snapshot
from envseismograph.domain.rules import compare_snapshots


def test_compare_requires_two_to_four_snapshots() -> None:
    snapshot = normalize_snapshot({"name": "local"})

    with pytest.raises(ValueError, match="two and four"):
        compare_snapshots([snapshot])


def test_runtime_minor_version_drift_is_critical() -> None:
    report = compare_snapshots(
        [
            normalize_snapshot({"name": "local", "runtime": {"python": "3.12.5"}}),
            normalize_snapshot({"name": "prod", "runtime": {"python": "3.11.9"}}),
        ]
    )

    assert report.findings[0].severity == Severity.CRITICAL
    assert report.findings[0].rule_id == "runtime.version-drift"


def test_gate_fails_at_configured_severity() -> None:
    report = compare_snapshots(
        [
            normalize_snapshot({"name": "local", "env": {"SECRET_KEY": "local-sensitive"}}),
            normalize_snapshot({"name": "prod", "env": {"SECRET_KEY": "prod-sensitive"}}),
        ],
        gate=Severity.HIGH,
    )

    assert report.summary.gate_failed is True
    assert report.summary.total_findings == 1
    assert "local-sensitive" not in report.model_dump_json()
    assert "prod-sensitive" not in report.model_dump_json()
