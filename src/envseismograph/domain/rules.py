from __future__ import annotations

import re
from collections import Counter, defaultdict
from collections.abc import Iterable

from envseismograph.domain.models import (
    SEVERITY_ORDER,
    ComparisonReport,
    ComparisonSummary,
    Dependency,
    DriftFinding,
    EnvironmentSnapshot,
    EnvValue,
    Severity,
    VolumeMount,
)


def compare_snapshots(
    snapshots: list[EnvironmentSnapshot],
    gate: Severity | None = None,
) -> ComparisonReport:
    if not 2 <= len(snapshots) <= 4:
        msg = "EnvSeismograph compares between two and four snapshots."
        raise ValueError(msg)

    findings: list[DriftFinding] = []
    findings.extend(_runtime_findings(snapshots))
    findings.extend(_environment_findings(snapshots))
    findings.extend(_port_findings(snapshots))
    findings.extend(_volume_findings(snapshots))
    findings.extend(_locale_findings(snapshots))
    findings.extend(_dependency_findings(snapshots))
    findings.sort(
        key=lambda item: (-SEVERITY_ORDER[item.severity], item.category, item.subject)
    )
    by_severity = {severity: 0 for severity in Severity}
    for finding in findings:
        by_severity[finding.severity] += 1
    gate_failed = False
    if gate is not None:
        gate_failed = any(
            SEVERITY_ORDER[finding.severity] >= SEVERITY_ORDER[gate]
            for finding in findings
        )
    return ComparisonReport(
        snapshots=snapshots,
        findings=findings,
        summary=ComparisonSummary(
            total_findings=len(findings),
            by_severity=by_severity,
            environments=[snapshot.name for snapshot in snapshots],
            gate_failed=gate_failed,
        ),
    )


def _runtime_findings(snapshots: list[EnvironmentSnapshot]) -> Iterable[DriftFinding]:
    runtime_names = sorted({key for snapshot in snapshots for key in snapshot.runtimes.runtimes})
    for runtime in runtime_names:
        values = {snapshot.name: snapshot.runtimes.runtimes.get(runtime) for snapshot in snapshots}
        present_values = {value for value in values.values() if value is not None}
        if len(present_values) <= 1 and all(value is not None for value in values.values()):
            continue
        severity = _version_severity([value for value in values.values() if value])
        yield DriftFinding(
            rule_id="runtime.version-drift",
            severity=severity,
            category="runtime",
            subject=runtime,
            explanation=(
                f"{runtime} runtime versions differ; this can change dependency "
                "resolution or ABI behavior."
            ),
            evidence=values,
        )


def _environment_findings(snapshots: list[EnvironmentSnapshot]) -> Iterable[DriftFinding]:
    keys = sorted({key for snapshot in snapshots for key in snapshot.env})
    for key in keys:
        entries = {snapshot.name: snapshot.env.get(key) for snapshot in snapshots}
        missing = [name for name, value in entries.items() if value is None]
        if missing:
            yield DriftFinding(
                rule_id="env.missing-variable",
                severity=Severity.HIGH,
                category="environment",
                subject=key,
                explanation=(
                    f"{key} is missing in {', '.join(missing)}; startup or "
                    "integration checks may fail."
                ),
                evidence={
                    name: {
                        "present": value is not None,
                        "sensitive": value.sensitive if value else None,
                    }
                    for name, value in entries.items()
                },
            )
            continue
        values = list(entries.values())
        sensitive = any(value.sensitive for value in values if value is not None)
        comparable = {
            name: value.hash if value and value.sensitive else value.display if value else None
            for name, value in entries.items()
        }
        if len(set(comparable.values())) > 1:
            yield DriftFinding(
                rule_id="env.secret-hash-drift" if sensitive else "env.value-drift",
                severity=Severity.HIGH if sensitive else Severity.MEDIUM,
                category="environment",
                subject=key,
                explanation=(
                    f"{key} differs across snapshots. Sensitive values are compared by hash only."
                    if sensitive
                    else f"{key} has different non-secret values across snapshots."
                ),
                evidence={
                    name: {
                        "present": True,
                        "display": _display_value(value),
                        "hash": value.hash if value and value.sensitive else None,
                    }
                    for name, value in entries.items()
                },
            )


def _port_findings(snapshots: list[EnvironmentSnapshot]) -> Iterable[DriftFinding]:
    port_sets = {snapshot.name: sorted(snapshot.ports) for snapshot in snapshots}
    if len({tuple(ports) for ports in port_sets.values()}) > 1:
        yield DriftFinding(
            rule_id="network.port-drift",
            severity=Severity.HIGH,
            category="network",
            subject="ports",
            explanation=(
                "Published ports differ; health checks, firewalls, or service "
                "discovery may target the wrong port."
            ),
            evidence=port_sets,
        )


def _volume_findings(snapshots: list[EnvironmentSnapshot]) -> Iterable[DriftFinding]:
    by_target: dict[str, dict[str, VolumeMount | None]] = defaultdict(dict)
    targets = sorted({volume.target for snapshot in snapshots for volume in snapshot.volumes})
    for target in targets:
        for snapshot in snapshots:
            by_target[target][snapshot.name] = next(
                (volume for volume in snapshot.volumes if volume.target == target), None
            )
    for target, mounts in by_target.items():
        missing = [name for name, mount in mounts.items() if mount is None]
        sources = {mount.source for mount in mounts.values() if mount is not None}
        if missing or len(sources) > 1:
            yield DriftFinding(
                rule_id="filesystem.volume-drift",
                severity=Severity.HIGH if missing else Severity.MEDIUM,
                category="filesystem",
                subject=target,
                explanation=(
                    f"Volume target {target} is mounted differently; path drift can "
                    "hide data or permissions issues."
                ),
                evidence={
                    name: {"source": mount.source, "target": mount.target} if mount else None
                    for name, mount in mounts.items()
                },
            )


def _locale_findings(snapshots: list[EnvironmentSnapshot]) -> Iterable[DriftFinding]:
    fields = {
        "timezone": Severity.HIGH,
        "encoding": Severity.MEDIUM,
        "language": Severity.LOW,
    }
    for field, severity in fields.items():
        values = {snapshot.name: getattr(snapshot.locale, field) for snapshot in snapshots}
        if len(set(values.values())) > 1:
            yield DriftFinding(
                rule_id=f"locale.{field}-drift",
                severity=severity,
                category="locale",
                subject=field,
                explanation=(
                    f"Locale {field} differs; parsing, timestamps, or text handling "
                    "may change."
                ),
                evidence=values,
            )


def _dependency_findings(snapshots: list[EnvironmentSnapshot]) -> Iterable[DriftFinding]:
    names = sorted(
        {dependency.name for snapshot in snapshots for dependency in snapshot.dependencies}
    )
    for name in names:
        versions = {
            snapshot.name: _dependency_version(snapshot.dependencies, name)
            for snapshot in snapshots
        }
        present_versions = [value for value in versions.values() if value is not None]
        if len(set(present_versions)) <= 1 and len(present_versions) == len(snapshots):
            continue
        yield DriftFinding(
            rule_id="dependency.lock-drift",
            severity=_version_severity(present_versions),
            category="dependency",
            subject=name,
            explanation=(
                f"Dependency {name} differs across lock files; builds may resolve "
                "incompatible code."
            ),
            evidence=versions,
        )


def _dependency_version(dependencies: list[Dependency], name: str) -> str | None:
    for dependency in dependencies:
        if dependency.name == name:
            return dependency.version
    return None


def _display_value(value: EnvValue | None) -> str | None:
    if value is None:
        return None
    if value.sensitive:
        return "<redacted>"
    return value.display


def _version_severity(versions: list[str]) -> Severity:
    parsed = [_parse_version(version) for version in versions]
    runtime_families = {
        (major, minor) for major, minor, _patch in parsed if major is not None
    }
    if len(runtime_families) > 1:
        return Severity.CRITICAL
    runtime_majors = {major for major, _minor, _patch in parsed if major is not None}
    if len(runtime_majors) > 1:
        return Severity.CRITICAL
    if len(set(versions)) > 1:
        return Severity.MEDIUM
    return Severity.LOW


def _parse_version(value: str) -> tuple[int | None, int | None, int | None]:
    match = re.search(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", value)
    if not match:
        return None, None, None
    major, minor, patch = match.groups()
    return (
        int(major) if major is not None else None,
        int(minor) if minor is not None else None,
        int(patch) if patch is not None else None,
    )


def severity_counts(findings: Iterable[DriftFinding]) -> Counter[Severity]:
    return Counter(finding.severity for finding in findings)
