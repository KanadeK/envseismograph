from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from envseismograph.domain.models import ComparisonReport, EnvironmentSnapshot
from envseismograph.domain.normalization import normalize_snapshot


class SnapshotLoadError(ValueError):
    pass


def load_snapshot(path: Path) -> EnvironmentSnapshot:
    if not path.exists():
        msg = f"Snapshot file does not exist: {path}"
        raise SnapshotLoadError(msg)
    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        msg = f"Cannot read snapshot file {path}: {exc}"
        raise SnapshotLoadError(msg) from exc
    try:
        payload = (
            json.loads(raw_text)
            if path.suffix.lower() == ".json"
            else yaml.safe_load(raw_text)
        )
    except (json.JSONDecodeError, yaml.YAMLError) as exc:
        msg = f"Cannot parse snapshot file {path}: {exc}"
        raise SnapshotLoadError(msg) from exc
    if not isinstance(payload, dict):
        msg = f"Snapshot file {path} must contain a mapping."
        raise SnapshotLoadError(msg)
    try:
        return normalize_snapshot(payload, source=str(path))
    except (KeyError, TypeError, ValueError) as exc:
        msg = f"Snapshot file {path} is invalid: {exc}"
        raise SnapshotLoadError(msg) from exc


def load_snapshots(paths: list[Path]) -> list[EnvironmentSnapshot]:
    return [load_snapshot(path) for path in paths]


def write_json_report(report: ComparisonReport, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json_report(report), encoding="utf-8")


def json_report(report: ComparisonReport) -> str:
    return json.dumps(report.model_dump(mode="json"), indent=2, sort_keys=True)


def save_baseline(snapshot: EnvironmentSnapshot, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(snapshot.model_dump(mode="json"), indent=2, sort_keys=True)
    path.write_text(payload, encoding="utf-8")


def report_payload(report: ComparisonReport) -> dict[str, Any]:
    return report.model_dump(mode="json")
