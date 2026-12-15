"""Shared Pytest fixtures for the quality_automation framework.

Fixtures own temporary resources and tear them down with yield. They do not
touch the learner's manual api-quality-lab/data catalog database.
"""

from __future__ import annotations

import os
import sys
import threading
from pathlib import Path

import pytest

AUTOMATION_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = AUTOMATION_ROOT.parent
if str(AUTOMATION_ROOT) not in sys.path:
    sys.path.insert(0, str(AUTOMATION_ROOT))

# Keep Chromium binaries inside the ignored project-local browser cache.
os.environ.setdefault(
    "PLAYWRIGHT_BROWSERS_PATH",
    str(REPO_ROOT / ".playwright-browsers"),
)

from quality_automation.catalog_api import CatalogApi
from quality_automation.config import load_config
from quality_automation.paths import ensure_api_lab_on_path


@pytest.fixture
def report_dir(tmp_path: Path) -> Path:
    """Function-scoped directory for owned test artifacts."""
    owned = tmp_path / "artifacts"
    owned.mkdir(parents=True, exist_ok=True)
    return owned


@pytest.fixture
def automation_config(report_dir: Path, request: pytest.FixtureRequest):
    """Validated training configuration bound to an owned artifact directory."""
    execution_id = f"pytest-{request.node.name}-{id(request)}"
    return load_config(
        {
            "base_url": "http://127.0.0.1:8765",
            "request_timeout_seconds": 5,
            "artifact_dir": report_dir,
            "execution_id": execution_id,
            "editor_token": "training-editor-token",
            "reader_token": "training-reader-token",
        }
    )


@pytest.fixture
def temp_catalog_db(tmp_path: Path):
    """Fresh StoryRepository on an isolated SQLite file."""
    ensure_api_lab_on_path()
    from repository import StoryRepository

    path = tmp_path / "owned-catalog.sqlite"
    repository = StoryRepository(path)
    yield repository, path
    # Repository opens short-lived connections; nothing to close beyond the file.
    assert path.exists()


@pytest.fixture
def synthetic_stories() -> list[dict[str, object]]:
    """Deterministic story rows used by parametrized expectations."""
    return [
        {"id": "auto-story-a", "expiresAtMillis": 10_000},
        {"id": "auto-story-b", "expiresAtMillis": None},
    ]


@pytest.fixture
def owned_catalog_service(tmp_path: Path, automation_config):
    """Start a CatalogServer on an ephemeral loopback port with a temp database.

    Teardown always runs, including when later fixture setup or the test body
    fails after the server has started.
    """
    ensure_api_lab_on_path()
    from repository import StoryRepository
    from server import HOST, CatalogServer

    db_path = tmp_path / "service-catalog.sqlite"
    repository = StoryRepository(db_path)
    server = CatalogServer((HOST, 0), repository)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    base_url = f"http://{HOST}:{port}"
    config = load_config(
        {
            "base_url": base_url,
            "request_timeout_seconds": automation_config.request_timeout_seconds,
            "artifact_dir": automation_config.artifact_dir,
            "execution_id": automation_config.execution_id,
            "editor_token": automation_config.editor_token,
            "reader_token": automation_config.reader_token,
        }
    )
    try:
        yield {
            "server": server,
            "repository": repository,
            "db_path": db_path,
            "config": config,
            "base_url": base_url,
            "api": CatalogApi(config),
        }
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


@pytest.fixture
def catalog_api(owned_catalog_service) -> CatalogApi:
    return owned_catalog_service["api"]


@pytest.fixture
def catalog_db_path(owned_catalog_service):
    return owned_catalog_service["db_path"]
