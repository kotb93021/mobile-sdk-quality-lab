"""Drive the debug host catalog against local loopback processes.

Stops only the server and fixture processes this script starts.
Does not wipe the emulator and does not uninstall other packages.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADB = [
    os.environ.get("LOCALAPPDATA", "") + r"\Android\Sdk\platform-tools\adb.exe",
    "-s",
    "emulator-5554",
]
PKG = "com.mobilesdkqualitylab.demo"
REMOTE = "/sdcard/window-dump.xml"
LOCAL = Path(tempfile.gettempdir()) / "day016-window.xml"
API = ROOT / "api-quality-lab"
APK = ROOT / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"


def adb(*args: str, timeout: int = 30) -> subprocess.CompletedProcess[str]:
    return subprocess.run(ADB + list(args), text=True, capture_output=True, timeout=timeout)


def port_open(port: int) -> bool:
    import socket

    probe = socket.socket()
    probe.settimeout(0.3)
    try:
        return probe.connect_ex(("127.0.0.1", port)) == 0
    finally:
        probe.close()


def dump_ui() -> ET.Element:
    last = ""
    for _ in range(8):
        result = adb("shell", "uiautomator", "dump", REMOTE, timeout=40)
        last = (result.stdout or "") + (result.stderr or "")
        adb("pull", REMOTE, str(LOCAL), timeout=30)
        if LOCAL.exists() and LOCAL.stat().st_size > 0 and "dumped" in last.lower():
            return ET.parse(LOCAL).getroot()
        time.sleep(0.4)
    raise RuntimeError(f"uiautomator dump failed: {last}")


def node_text(root: ET.Element, resource_id: str) -> str:
    want = f"{PKG}:id/{resource_id}"
    for item in root.iter("node"):
        if item.attrib.get("resource-id") == want:
            return item.attrib.get("text", "")
    raise RuntimeError(f"missing {resource_id}")


def center(root: ET.Element, resource_id: str) -> tuple[int, int]:
    want = f"{PKG}:id/{resource_id}"
    for item in root.iter("node"):
        if item.attrib.get("resource-id") == want:
            match = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", item.attrib.get("bounds", ""))
            if not match:
                break
            left, top, right, bottom = (int(value) for value in match.groups())
            return (left + right) // 2, (top + bottom) // 2
    raise RuntimeError(f"missing bounds {resource_id}")


def launch(target: str | None) -> None:
    adb("shell", "am", "force-stop", PKG)
    command = ["shell", "am", "start", "-n", f"{PKG}/.MainActivity"]
    if target is not None:
        command.extend(["--es", "catalog_target", target])
    adb(*command)
    time.sleep(1.2)
    # The first accessibility dump after a cold start can succeed while the
    # resumed activity has not published its nodes yet. Wait for one of ours.
    wait_for_app()


def wait_for_app(timeout: float = 60.0) -> ET.Element:
    deadline = time.time() + timeout
    last = "hierarchy has no application nodes"
    while time.time() < deadline:
        root = dump_ui()
        if any(PKG in (item.attrib.get("resource-id") or "") for item in root.iter("node")):
            return root
        time.sleep(0.3)
    raise RuntimeError(last)


def tap(resource_id: str) -> None:
    root = dump_ui()
    x, y = center(root, resource_id)
    adb("shell", "input", "tap", str(x), str(y))


def wait_state(expected: str, timeout: float = 8.0) -> str:
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        last = node_text(dump_ui(), "catalog_state")
        if last == expected:
            return last
        time.sleep(0.35)
    raise RuntimeError(f"state {expected!r} not seen; last={last!r}")


def snapshot(name: str) -> None:
    adb("shell", "input", "swipe", "540", "1600", "540", "500", "300")
    time.sleep(0.4)
    destination = ROOT / "docs" / "verification" / name
    with destination.open("wb") as handle:
        subprocess.run(ADB + ["exec-out", "screencap", "-p"], stdout=handle, check=True, timeout=20)


def prepare(mode: str) -> str:
    result = subprocess.run(
        [sys.executable, str(API / "fixtures" / "prepare_catalog.py"), "--base-url", "http://127.0.0.1:8765", "--mode", mode],
        text=True,
        capture_output=True,
        timeout=20,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)
    return (result.stdout or "").strip()


def start_process(args: list[str], cwd: Path) -> subprocess.Popen[str]:
    return subprocess.Popen(
        args,
        cwd=cwd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def wait_line(process: subprocess.Popen[str], prefix: str, timeout: float = 15.0) -> str:
    deadline = time.time() + timeout
    assert process.stdout is not None
    while time.time() < deadline:
        line = process.stdout.readline()
        if not line:
            time.sleep(0.05)
            continue
        if line.startswith(prefix):
            return line.strip()
    raise RuntimeError(f"did not see {prefix}")


def main() -> int:
    for port in (8765, 8766, 8767, 8768):
        if port_open(port):
            print(f"NOT_VERIFIED port {port} is already open. This script will not stop that process.")
            return 2
    database_dir = tempfile.TemporaryDirectory()
    database = Path(database_dir.name) / "catalog.sqlite"
    processes: list[subprocess.Popen[str]] = []
    try:
        training = start_process(
            [sys.executable, "server.py", "--port", "8765", "--database", str(database)],
            API,
        )
        processes.append(training)
        print(wait_line(training, "LISTENING"))
        delayed = start_process(
            [sys.executable, "fixtures/loopback_catalog_fixture.py", "--port", "8767", "--mode", "delay", "--delay-seconds", "3.2"],
            API,
        )
        processes.append(delayed)
        print(wait_line(delayed, "FIXTURE_LISTENING"))
        malformed = start_process(
            [sys.executable, "fixtures/loopback_catalog_fixture.py", "--port", "8768", "--mode", "malformed"],
            API,
        )
        processes.append(malformed)
        print(wait_line(malformed, "FIXTURE_LISTENING"))
        install = adb("install", "-r", str(APK), timeout=120)
        print("INSTALL", (install.stdout or "").strip(), (install.stderr or "").strip())
        if install.returncode != 0:
            return install.returncode
        adb("logcat", "-c")
        launch(None)
        idle = dump_ui()
        smoke_x, smoke_y = center(idle, "run_smoke_check")
        print("AND-004", node_text(idle, "catalog_state"), node_text(idle, "evaluation_timestamp"))
        snapshot("day-016-and-004-idle.png")

        print("RAW", prepare("mixed"))
        launch("training")
        tap("load_stories")
        print("AND-006-STATE", wait_state("Catalog state: Content"))
        shown = dump_ui()
        print("AND-006-COUNT", node_text(shown, "catalog_count"))
        print("AND-006-ROWS", node_text(shown, "catalog_rows").replace("\n", " | "))
        snapshot("day-016-and-006-content.png")

        print("UPDATED", prepare("update"))
        tap("load_stories")
        print("AND-014-STATE", wait_state("Catalog state: Content"))
        print("AND-014-ROWS", node_text(dump_ui(), "catalog_rows").replace("\n", " | "))

        print("EMPTY", prepare("empty"))
        tap("load_stories")
        print("AND-007-STATE", wait_state("Catalog state: Empty"))
        empty = dump_ui()
        print("AND-007-MESSAGE", node_text(empty, "catalog_message"))
        print("AND-007-COUNT", node_text(empty, "catalog_count"))

        print("EXPIRED", prepare("expired"))
        tap("load_stories")
        print("AND-008-STATE", wait_state("Catalog state: Empty"))
        print("AND-008-ROWS", repr(node_text(dump_ui(), "catalog_rows")))

        launch("unauthorized")
        tap("load_stories")
        print("AND-009-STATE", wait_state("Catalog state: Error"))
        error = dump_ui()
        print("AND-009-MESSAGE", node_text(error, "catalog_message"))
        print("AND-009-ROWS", repr(node_text(error, "catalog_rows")))
        snapshot("day-016-and-009-error.png")

        launch("unavailable")
        tap("load_stories")
        print("AND-010-STATE", wait_state("Catalog state: Error", timeout=12))

        launch("malformed")
        tap("load_stories")
        print("AND-011-STATE", wait_state("Catalog state: Error"))

        print("RECOVERY", prepare("mixed"))
        launch("training")
        tap("load_stories")
        print("AND-012-STATE", wait_state("Catalog state: Content"))
        print("AND-012-ROWS", node_text(dump_ui(), "catalog_rows").replace("\n", " | "))

        adb("logcat", "-c")
        launch("delayed")
        tap("load_stories")
        print("AND-005-STATE", wait_state("Catalog state: Loading", timeout=3))
        adb("shell", "input", "tap", str(smoke_x), str(smoke_y))
        time.sleep(0.5)
        during = dump_ui()
        print("AND-005-SMOKE", node_text(during, "smoke_status").splitlines()[0])
        print("AND-005-STILL", node_text(during, "catalog_state"))
        snapshot("day-016-and-005-loading.png")
        print("AND-005-DONE", wait_state("Catalog state: Content", timeout=12))
        print("AND-005-ROWS", node_text(dump_ui(), "catalog_rows"))

        adb("logcat", "-c")
        launch("delayed")
        root = dump_ui()
        x, y = center(root, "load_stories")
        adb("shell", "input", "tap", str(x), str(y))
        adb("shell", "input", "tap", str(x), str(y))
        print("AND-013-DONE", wait_state("Catalog state: Content", timeout=10))
        logs = adb("logcat", "-d", "-s", "SDKQualityLab:I")
        started = [line for line in (logs.stdout or "").splitlines() if "catalog load started" in line]
        skipped = [line for line in (logs.stdout or "").splitlines() if "catalog load skipped" in line]
        print("AND-013-STARTED", len(started))
        print("AND-013-SKIPPED", len(skipped))
        print("AND-013-LOG")
        print("\n".join(started + skipped))
        return 0
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        print("PROCESS_LOGS_BEGIN")
        for process in processes:
            try:
                output, _ = process.communicate(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                output, _ = process.communicate()
            print(output or "")
        print("PROCESS_LOGS_END")
        database_dir.cleanup()
        print("OWNED_PROCESSES_STOPPED")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"VERIFY_FAILED {type(exc).__name__}: {exc}")
        sys.exit(1)
