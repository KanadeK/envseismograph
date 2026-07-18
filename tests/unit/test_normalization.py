from __future__ import annotations

from envseismograph.domain.normalization import normalize_env, normalize_snapshot


def test_secret_values_are_redacted_and_hashable() -> None:
    env = normalize_env({"secret_key": "alpha", "APP_ENV": "dev"})

    assert env["SECRET_KEY"].display == "<redacted>"
    assert env["SECRET_KEY"].hash
    assert "alpha" not in env["SECRET_KEY"].model_dump_json()
    assert env["APP_ENV"].display == "dev"


def test_snapshot_normalizes_ports_dependencies_and_runtime_names() -> None:
    snapshot = normalize_snapshot(
        {
            "name": "local",
            "runtime": {"Python": "3.12.5"},
            "env": {"app_env": "dev"},
            "ports": ["8000", 8000],
            "volumes": [{"source": "./data", "target": "/app/data"}],
            "dependencies": [{"name": "PyYAML", "version": "6.0.2"}],
        },
        source="fixture.yml",
    )

    assert snapshot.runtimes.runtimes == {"python": "3.12.5"}
    assert snapshot.env["APP_ENV"].display == "dev"
    assert snapshot.ports == [8000]
    assert snapshot.dependencies[0].name == "pyyaml"
    assert snapshot.source == "fixture.yml"

