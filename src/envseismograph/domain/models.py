from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


SEVERITY_ORDER: dict[Severity, int] = {
    Severity.LOW: 1,
    Severity.MEDIUM: 2,
    Severity.HIGH: 3,
    Severity.CRITICAL: 4,
}


class RuntimeVersions(BaseModel):
    runtimes: dict[str, str] = Field(default_factory=dict)


class EnvValue(BaseModel):
    key: str
    present: bool = True
    sensitive: bool = False
    display: str
    hash: str | None = None


class VolumeMount(BaseModel):
    source: str
    target: str


class LocaleSettings(BaseModel):
    timezone: str = "UTC"
    encoding: str = "UTF-8"
    language: str = "en_US"


class Dependency(BaseModel):
    name: str
    version: str
    source: str = "lockfile"

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return value.strip().lower().replace("_", "-")


class EnvironmentSnapshot(BaseModel):
    name: str
    runtimes: RuntimeVersions = Field(default_factory=RuntimeVersions)
    env: dict[str, EnvValue] = Field(default_factory=dict)
    ports: list[int] = Field(default_factory=list)
    volumes: list[VolumeMount] = Field(default_factory=list)
    locale: LocaleSettings = Field(default_factory=LocaleSettings)
    dependencies: list[Dependency] = Field(default_factory=list)
    source: str | None = None


class DriftFinding(BaseModel):
    rule_id: str
    severity: Severity
    category: str
    subject: str
    explanation: str
    evidence: dict[str, Any]


class ComparisonSummary(BaseModel):
    total_findings: int
    by_severity: dict[Severity, int]
    environments: list[str]
    gate_failed: bool = False


class ComparisonReport(BaseModel):
    snapshots: list[EnvironmentSnapshot]
    findings: list[DriftFinding]
    summary: ComparisonSummary

