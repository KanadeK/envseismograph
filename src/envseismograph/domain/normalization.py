from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from typing import Any

from envseismograph.domain.models import (
    Dependency,
    EnvironmentSnapshot,
    EnvValue,
    LocaleSettings,
    RuntimeVersions,
    VolumeMount,
)

SENSITIVE_KEY_PATTERN = re.compile(
    r"(secret|token|password|passwd|pwd|key|credential|database_url|redis_url|dsn)",
    re.IGNORECASE,
)


def is_sensitive_key(key: str) -> bool:
    return bool(SENSITIVE_KEY_PATTERN.search(key))


def hash_value(value: object) -> str:
    encoded = str(value).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()[:16]


def normalize_env(raw_env: Mapping[str, Any]) -> dict[str, EnvValue]:
    normalized: dict[str, EnvValue] = {}
    for raw_key, raw_value in raw_env.items():
        key = raw_key.strip().upper()
        sensitive = is_sensitive_key(key)
        normalized[key] = EnvValue(
            key=key,
            sensitive=sensitive,
            display="<redacted>" if sensitive else str(raw_value),
            hash=hash_value(raw_value) if sensitive else None,
        )
    return dict(sorted(normalized.items()))


def normalize_snapshot(
    payload: Mapping[str, Any],
    source: str | None = None,
) -> EnvironmentSnapshot:
    runtime_payload = payload.get("runtime", payload.get("runtimes", {}))
    env_payload = payload.get("env", {})
    locale_payload = payload.get("locale", {})
    volumes_payload = payload.get("volumes", [])
    dependency_payload = payload.get("dependencies", [])
    ports_payload = payload.get("ports", [])

    return EnvironmentSnapshot(
        name=str(payload["name"]),
        runtimes=RuntimeVersions(
            runtimes={str(k).lower(): str(v) for k, v in runtime_payload.items()}
        ),
        env=normalize_env(env_payload),
        ports=sorted({int(port) for port in ports_payload}),
        volumes=sorted(
            [
                VolumeMount(source=str(item["source"]), target=str(item["target"]))
                for item in volumes_payload
            ],
            key=lambda item: item.target,
        ),
        locale=LocaleSettings(**locale_payload),
        dependencies=sorted(
            [Dependency(**item) for item in dependency_payload],
            key=lambda item: (item.name, item.source),
        ),
        source=source,
    )
