"""Configuration validation for the Pytest automation framework."""

from __future__ import annotations

from pathlib import Path

import pytest

from quality_automation.config import ConfigError, load_config


def _base(tmp_path: Path, **overrides):
    values = {
        "base_url": "http://127.0.0.1:8765",
        "request_timeout_seconds": 5,
        "artifact_dir": tmp_path / "out",
        "execution_id": "exec-config-1",
        "editor_token": "training-editor-token",
        "reader_token": "training-reader-token",
    }
    values.update(overrides)
    return values


@pytest.mark.unit
@pytest.mark.smoke
def test_valid_loopback_config(tmp_path: Path) -> None:
    config = load_config(_base(tmp_path))
    assert config.base_url == "http://127.0.0.1:8765"
    assert config.request_timeout_seconds == 5.0
    assert config.execution_id == "exec-config-1"
    redacted = config.redacted()
    assert "editor_token" not in redacted
    assert "reader_token" not in redacted
    assert redacted["editor_token_present"] is True


@pytest.mark.unit
@pytest.mark.parametrize(
    "field,value,match",
    [
        ("base_url", "https://api.example.com/v1", "loopback"),
        ("base_url", "http://192.168.1.10:8765", "loopback"),
        ("base_url", "ftp://127.0.0.1:8765", "http or https"),
        ("base_url", "http://user:secret@127.0.0.1:8765", "embed credentials"),
        ("base_url", "http://127.0.0.1:8765/stories", "API path"),
        ("base_url", "http://127.0.0.1:8765?x=1", "query"),
        ("request_timeout_seconds", 0, "greater than zero"),
        ("request_timeout_seconds", -1, "greater than zero"),
        ("request_timeout_seconds", 121, "120 or less"),
        ("request_timeout_seconds", "five", "positive number"),
        ("request_timeout_seconds", True, "positive number"),
        ("execution_id", "", "Missing required settings"),
        ("execution_id", "   ", "Missing required settings"),
        ("editor_token", "", "tokens must be non-empty"),
        ("reader_token", "", "tokens must be non-empty"),
    ],
    ids=[
        "external-host",
        "lan-host",
        "bad-scheme",
        "embedded-credentials",
        "path-not-root",
        "query-forbidden",
        "timeout-zero",
        "timeout-negative",
        "timeout-too-large",
        "timeout-string",
        "timeout-bool",
        "missing-execution-id",
        "blank-execution-id",
        "empty-editor-token",
        "empty-reader-token",
    ],
)
def test_invalid_configuration_rejected(tmp_path: Path, field, value, match) -> None:
    values = _base(tmp_path)
    if field in {"execution_id"} and value in {"", "   "}:
        values[field] = value
    else:
        values[field] = value
    with pytest.raises(ConfigError, match=match):
        load_config(values)


@pytest.mark.unit
def test_missing_required_artifact_dir() -> None:
    with pytest.raises(ConfigError, match="artifact_dir"):
        load_config({"execution_id": "exec-1"})


@pytest.mark.unit
def test_artifact_dir_cannot_be_existing_file(tmp_path: Path) -> None:
    file_path = tmp_path / "not-a-dir"
    file_path.write_text("x", encoding="utf-8")
    with pytest.raises(ConfigError, match="directory"):
        load_config(_base(tmp_path, artifact_dir=file_path))


@pytest.mark.unit
@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:8765",
        "http://127.0.0.1:0",
        "http://[::1]:8765",
    ],
    ids=["localhost", "ephemeral-port", "ipv6-loopback"],
)
def test_allowed_loopback_hosts(tmp_path: Path, url: str) -> None:
    config = load_config(_base(tmp_path, base_url=url))
    assert config.base_url.startswith("http://")


@pytest.mark.unit
def test_monkeypatch_does_not_read_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("AUTOMATION_BASE_URL", "https://evil.example")
    monkeypatch.setenv("AUTOMATION_EXECUTION_ID", "from-env")
    config = load_config(_base(tmp_path, execution_id="from-mapping"))
    assert config.execution_id == "from-mapping"
    assert "evil" not in config.base_url
