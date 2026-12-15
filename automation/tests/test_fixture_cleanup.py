"""Prove owned resources are released after a failing test body.

This file keeps a passing meta-check in the normal suite. The intentional
failure runs in an isolated subprocess and is not counted as a suite failure.
"""

from __future__ import annotations

import socket
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

AUTOMATION_ROOT = Path(__file__).resolve().parents[1]
TESTS_DIR = Path(__file__).resolve().parent


@pytest.mark.unit
def test_owned_server_shuts_down_after_failing_test_body(tmp_path: Path) -> None:
    marker = tmp_path / "port.txt"
    probe = TESTS_DIR / "_ephemeral_cleanup_probe.py"
    probe.write_text(
        textwrap.dedent(
            f"""
            from pathlib import Path

            MARKER = Path(r"{marker}")

            def test_intentional_failure(owned_catalog_service):
                port = owned_catalog_service["server"].server_address[1]
                MARKER.write_text(str(port), encoding="utf-8")
                assert False, "intentional failure for teardown proof"
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                str(probe),
                "-p",
                "no:cacheprovider",
                "--tb=line",
                "-q",
            ],
            cwd=str(AUTOMATION_ROOT),
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode != 0, result.stdout + result.stderr
        assert marker.exists(), result.stdout + result.stderr
        port = int(marker.read_text(encoding="utf-8").strip())
        sock = socket.socket()
        sock.settimeout(1)
        try:
            connect_result = sock.connect_ex(("127.0.0.1", port))
        finally:
            sock.close()
        assert connect_result != 0
    finally:
        if probe.exists():
            probe.unlink()
