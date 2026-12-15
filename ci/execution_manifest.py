"""Execution evidence contract for local and CI pipeline runs.

JUnit XML does not intrinsically prove git commit identity. Callers supply
commit SHA, execution id, and exit codes; this module records and validates
that metadata alongside report hashes.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class SuiteRunRecord:
    suite_id: str
    command: list[str]
    exit_code: int
    executed: int | None
    passed: int | None
    failed: int | None
    errored: int | None
    skipped: int | None
    report_path: str | None
    report_sha256: str | None
    started_at: str
    finished_at: str
    limitations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ExecutionManifest:
    schema: str
    provenance_kind: str  # local_working_tree | clean_commit | github_actions | historical
    baseline_commit: str
    working_tree_dirty: bool
    execution_id: str
    workflow: str | None
    job: str | None
    run_attempt: str | None
    suites: list[SuiteRunRecord]
    gate_recommendation: str
    gate_blocking: list[str]
    limitations: list[str]

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["suites"] = [suite.to_dict() for suite in self.suites]
        return payload


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(path: Path, manifest: ExecutionManifest) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def load_manifest(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
