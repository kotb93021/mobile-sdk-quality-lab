"""Resolved paths into sibling training labs without copying their code."""

from __future__ import annotations

import sys
from pathlib import Path

AUTOMATION_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = AUTOMATION_ROOT.parent
API_LAB = REPO_ROOT / "api-quality-lab"
REPORTER_LAB = REPO_ROOT / "engineering-labs" / "quality-evidence-reporter"


def ensure_api_lab_on_path() -> Path:
    """Make StoryRepository and CatalogServer importable for owned fixtures."""
    path = str(API_LAB)
    if path not in sys.path:
        sys.path.insert(0, path)
    return API_LAB


def ensure_reporter_on_path() -> Path:
    """Make the Quality Evidence Reporter importable for evidence helpers."""
    path = str(REPORTER_LAB)
    if path not in sys.path:
        sys.path.insert(0, path)
    return REPORTER_LAB
