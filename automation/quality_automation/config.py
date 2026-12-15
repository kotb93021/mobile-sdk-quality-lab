"""Validated configuration for the Python automation framework.

Training values stay on loopback. Tokens are accepted for synthetic auth
setup but are never logged by this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
from urllib.parse import urlsplit

ALLOWED_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
DEFAULT_BASE_URL = "http://127.0.0.1:8765"
DEFAULT_TIMEOUT_SECONDS = 5.0
DEFAULT_EDITOR_TOKEN = "training-editor-token"
DEFAULT_READER_TOKEN = "training-reader-token"


class ConfigError(ValueError):
    """Raised when automation configuration is missing or incompatible."""


@dataclass(frozen=True)
class AutomationConfig:
    """Typed settings used by fixtures and HTTP helpers."""

    base_url: str
    request_timeout_seconds: float
    artifact_dir: Path
    execution_id: str
    editor_token: str
    reader_token: str

    def redacted(self) -> dict[str, object]:
        """Return a log-safe view that never includes tokens."""
        return {
            "base_url": self.base_url,
            "request_timeout_seconds": self.request_timeout_seconds,
            "artifact_dir": str(self.artifact_dir),
            "execution_id": self.execution_id,
            "editor_token_present": bool(self.editor_token),
            "reader_token_present": bool(self.reader_token),
        }


def load_config(values: Mapping[str, object] | None = None) -> AutomationConfig:
    """Validate and return configuration from an explicit mapping.

    Environment variables are not read here. Callers that want env isolation
    use monkeypatch and pass a mapping. Missing keys use training defaults
    except for execution_id and artifact_dir, which remain required.
    """
    raw = dict(values or {})
    missing = [key for key in ("execution_id", "artifact_dir") if key not in raw or _is_blank(raw.get(key))]
    if missing:
        raise ConfigError(f"Missing required settings: {', '.join(missing)}")

    base_url = str(raw.get("base_url", DEFAULT_BASE_URL)).strip()
    _validate_loopback_url(base_url)

    timeout = _as_timeout(raw.get("request_timeout_seconds", DEFAULT_TIMEOUT_SECONDS))
    artifact_dir = Path(str(raw["artifact_dir"]))
    if artifact_dir.exists() and not artifact_dir.is_dir():
        raise ConfigError("artifact_dir must be a directory path.")

    execution_id = str(raw["execution_id"]).strip()
    if not execution_id:
        raise ConfigError("execution_id must be a non-empty string.")

    editor_token = str(raw.get("editor_token", DEFAULT_EDITOR_TOKEN))
    reader_token = str(raw.get("reader_token", DEFAULT_READER_TOKEN))
    if not editor_token or not reader_token:
        raise ConfigError("Synthetic authentication tokens must be non-empty.")

    return AutomationConfig(
        base_url=base_url.rstrip("/"),
        request_timeout_seconds=timeout,
        artifact_dir=artifact_dir,
        execution_id=execution_id,
        editor_token=editor_token,
        reader_token=reader_token,
    )


def _is_blank(value: object) -> bool:
    return value is None or (isinstance(value, str) and value.strip() == "")


def _as_timeout(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigError("request_timeout_seconds must be a positive number.")
    timeout = float(value)
    if timeout <= 0:
        raise ConfigError("request_timeout_seconds must be greater than zero.")
    if timeout > 120:
        raise ConfigError("request_timeout_seconds must be 120 or less for training runs.")
    return timeout


def _validate_loopback_url(url: str) -> None:
    if not url:
        raise ConfigError("base_url is required.")
    parts = urlsplit(url)
    if parts.scheme not in {"http", "https"}:
        raise ConfigError("base_url must use http or https.")
    if parts.username or parts.password:
        raise ConfigError("base_url must not embed credentials.")
    host = (parts.hostname or "").lower()
    if host not in ALLOWED_HOSTS:
        raise ConfigError(
            "base_url host must be a local training loopback address "
            "(127.0.0.1, localhost, or ::1)."
        )
    if parts.path not in {"", "/"}:
        raise ConfigError("base_url must not include an API path; use the root only.")
    if parts.query or parts.fragment:
        raise ConfigError("base_url must not include query parameters or fragments.")
