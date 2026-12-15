"""Run the UI Automator mobile journey suite on emulator-5554.

Starts one training API on a temporary database and stops only that process.
Filters connectedDebugAndroidTest to MobileJourneyTest.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "api-quality-lab"
ADB = [
    os.environ.get("LOCALAPPDATA", "") + r"\Android\Sdk\platform-tools\adb.exe",
    "-s",
    "emulator-5554",
]


def port_open(port: int) -> bool:
    probe = socket.socket()
    probe.settimeout(0.3)
    try:
        return probe.connect_ex(("127.0.0.1", port)) == 0
    finally:
        probe.close()


def adb(*args: str) -> None:
    subprocess.run(ADB + list(args), check=False)


def main() -> int:
    devices = subprocess.run(ADB[:1] + ["devices"], text=True, capture_output=True)
    print(devices.stdout or "")
    if "emulator-5554\tdevice" not in (devices.stdout or ""):
        print("SKIPPED emulator-5554 is not online")
        return 2
    if port_open(8765):
        print("SKIPPED port 8765 is already open")
        return 2
    database_dir = tempfile.TemporaryDirectory()
    database = Path(database_dir.name) / "catalog.sqlite"
    server = subprocess.Popen(
        [sys.executable, "server.py", "--port", "8765", "--database", str(database)],
        cwd=API,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        ready = False
        deadline = time.time() + 15
        assert server.stdout is not None
        while time.time() < deadline:
            line = server.stdout.readline()
            if not line:
                break
            print(line.rstrip())
            if line.startswith("LISTENING"):
                ready = True
                break
        if not ready:
            print("SKIPPED training API did not start")
            return 2
        threading.Thread(
            target=lambda: server.stdout.read() if server.stdout is not None else None,
            daemon=True,
        ).start()
        adb("shell", "settings", "put", "global", "window_animation_scale", "0")
        adb("shell", "settings", "put", "global", "transition_animation_scale", "0")
        adb("shell", "settings", "put", "global", "animator_duration_scale", "0")
        env = os.environ.copy()
        env["ANDROID_SERIAL"] = "emulator-5554"
        gradle = subprocess.run(
            [
                str(ROOT / "gradlew.bat"),
                ":app:connectedDebugAndroidTest",
                "-Pandroid.testInstrumentationRunnerArguments.class=com.mobilesdkqualitylab.demo.MobileJourneyTest",
                "--rerun-tasks",
                "--console=plain",
            ],
            cwd=ROOT,
            env=env,
        )
        print("MOBILE_EXIT", gradle.returncode)
        return gradle.returncode
    finally:
        adb("shell", "settings", "put", "global", "window_animation_scale", "1")
        adb("shell", "settings", "put", "global", "transition_animation_scale", "1")
        adb("shell", "settings", "put", "global", "animator_duration_scale", "1")
        if server.poll() is None:
            server.terminate()
        try:
            server.wait(timeout=8)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait(timeout=5)
        print("SERVER_STOPPED", server.pid)
        database_dir.cleanup()


if __name__ == "__main__":
    sys.exit(main())
