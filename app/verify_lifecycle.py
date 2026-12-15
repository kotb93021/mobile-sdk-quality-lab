"""Exercise catalog lifecycle on the already running emulator.

Restores the rotation settings it changes. Stops only processes it starts.
Does not wipe the emulator.
"""

from __future__ import annotations

import importlib.util
import re
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_catalog", ROOT / "app" / "verify_catalog.py")
assert spec is not None and spec.loader is not None
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

PKG = catalog.PKG


class LineLog:
    def __init__(self, process):
        self.lines: list[str] = []
        self.cv = threading.Condition()

        def reader() -> None:
            assert process.stdout is not None
            for line in process.stdout:
                text = line.rstrip()
                with self.cv:
                    self.lines.append(text)
                    self.cv.notify_all()

        threading.Thread(target=reader, daemon=True).start()

    def wait_contains(self, fragment: str, timeout: float, since: int = 0) -> str:
        deadline = time.time() + timeout
        with self.cv:
            while time.time() < deadline:
                for line in self.lines[since:]:
                    if fragment in line:
                        return line
                remaining = deadline - time.time()
                if remaining <= 0:
                    break
                self.cv.wait(min(0.2, remaining))
        raise RuntimeError(f"did not see {fragment}")

    def mark(self) -> int:
        with self.cv:
            return len(self.lines)

    def count(self, fragment: str) -> int:
        with self.cv:
            return sum(1 for line in self.lines if fragment in line)


def release_hold() -> str:
    with urllib.request.urlopen("http://127.0.0.1:8767/v1/release", timeout=5) as response:
        return f"{response.status} {response.read()!r}"


def log_text() -> str:
    result = catalog.adb("logcat", "-d", "-s", "SDKQualityLab:I")
    return result.stdout or ""


def wait_log(fragment: str, timeout: float = 8.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if fragment in log_text():
            return True
        time.sleep(0.3)
    return False


def ids(pattern: str) -> list[str]:
    return re.findall(pattern, log_text())


def pid() -> str:
    result = catalog.adb("shell", "pidof", PKG)
    return (result.stdout or "").strip()


def setting(name: str) -> str:
    result = catalog.adb("shell", "settings", "get", "system", name)
    return (result.stdout or "").strip()


def put_setting(name: str, value: str) -> None:
    catalog.adb("shell", "settings", "put", "system", name, value)


def reveal_catalog(rotation: str) -> None:
    # Landscape clips the catalog state below the window. UI Automator omits
    # that view until the scroll moves. A swipe that starts on the bottom
    # button does not move this ScrollView, so the gesture is taken from
    # the scroll view's own bounds.
    root = catalog.dump_ui()
    bounds = None
    for item in root.iter("node"):
        if item.attrib.get("resource-id") == f"{PKG}:id/content_scroll":
            match = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", item.attrib.get("bounds", ""))
            if match:
                bounds = tuple(int(value) for value in match.groups())
            break
    if bounds is None:
        if rotation in {"1", "3"}:
            catalog.adb("shell", "input", "swipe", "400", "500", "400", "80", "400")
        else:
            catalog.adb("shell", "input", "swipe", "540", "1800", "540", "700", "300")
    else:
        left, top, right, bottom = bounds
        x = (left + right) // 2
        start = top + int((bottom - top) * 0.45)
        end = top + int((bottom - top) * 0.12)
        catalog.adb("shell", "input", "swipe", str(x), str(start), str(x), str(end), "400")
        catalog.adb("shell", "input", "swipe", str(x), str(start), str(x), str(end), "400")
    time.sleep(0.5)


def rotate(rotation: str) -> None:
    put_setting("user_rotation", rotation)
    time.sleep(1.0)
    deadline = time.time() + 50
    while time.time() < deadline:
        root = catalog.dump_ui()
        has_state = _has_node(root, "catalog_state")
        has_rows = _has_node(root, "catalog_rows")
        if has_state and has_rows:
            return
        if has_state:
            _nudge_scroll()
        else:
            reveal_catalog(rotation)
        time.sleep(0.4)
    focus = catalog.adb("shell", "dumpsys", "window", timeout=40)
    for line in (focus.stdout or "").splitlines():
        if "mCurrentFocus" in line or "mFocusedApp" in line:
            print("FOCUS", line.strip())
    raise RuntimeError("catalog_state missing after rotation")


def _has_node(root, resource_id: str) -> bool:
    try:
        catalog.node_text(root, resource_id)
        return True
    except RuntimeError:
        return False


def _nudge_scroll() -> None:
    catalog.adb("shell", "input", "swipe", "400", "700", "400", "420", "300")


def tap_text(label: str) -> None:
    root = catalog.dump_ui()
    for item in root.iter("node"):
        if item.attrib.get("text") == label:
            match = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", item.attrib.get("bounds", ""))
            if not match:
                break
            left, top, right, bottom = (int(value) for value in match.groups())
            catalog.adb("shell", "input", "tap", str((left + right) // 2), str((top + bottom) // 2))
            return
    raise RuntimeError(f"missing text {label}")


def main() -> int:
    devices = catalog.adb("devices")
    if "emulator-5554\tdevice" not in (devices.stdout or ""):
        print("NOT_VERIFIED emulator-5554 is not online")
        return 2
    for port in (8765, 8766, 8767, 8768):
        if catalog.port_open(port):
            print(f"NOT_VERIFIED port {port} is already open. This script will not stop that process.")
            return 2
    original_accel = setting("accelerometer_rotation")
    original_rotation = setting("user_rotation")
    print("ROTATION_BEFORE", original_accel, original_rotation)
    fixture_log = None
    database_dir = tempfile.TemporaryDirectory()
    database = Path(database_dir.name) / "catalog.sqlite"
    processes = []
    failures = []

    def check(condition: bool, label: str) -> None:
        if condition:
            print("PASS", label)
        else:
            print("FAIL", label)
            failures.append(label)

    try:
        put_setting("accelerometer_rotation", "0")
        put_setting("user_rotation", "0")
        training = catalog.start_process(
            [sys.executable, "server.py", "--port", "8765", "--database", str(database)],
            ROOT / "api-quality-lab",
        )
        processes.append(training)
        print(catalog.wait_line(training, "LISTENING"))
        delayed = catalog.start_process(
            [
                sys.executable,
                "fixtures/loopback_catalog_fixture.py",
                "--port",
                "8767",
                "--mode",
                "hold",
            ],
            ROOT / "api-quality-lab",
        )
        processes.append(delayed)
        fixture = LineLog(delayed)
        fixture_log = fixture
        print(fixture.wait_contains("FIXTURE_LISTENING", 15))
        apk = ROOT / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"
        install = catalog.adb("install", "-r", str(apk), timeout=180)
        print("INSTALL", (install.stdout or "").strip(), (install.stderr or "").strip())
        if install.returncode != 0:
            return install.returncode

        catalog.adb("logcat", "-c")
        print("MIXED", catalog.prepare("mixed"))
        catalog.launch("training")
        catalog.tap("load_stories")
        print("AND-015-BEFORE", catalog.wait_state("Catalog state: Content", timeout=20))
        shown = catalog.dump_ui()
        print("AND-015-ROWS", catalog.node_text(shown, "catalog_rows").replace("\n", " | "))
        print("AND-015-OP", catalog.node_text(shown, "catalog_operation"))
        print("AND-015-PID", pid())
        print("AND-015-ACTIVITIES", ",".join(ids(r"activity created id=(\d+)")))
        print("AND-015-OWNERS", ",".join(ids(r"catalog owner created id=(\d+)")))
        started_before = len(ids(r"catalog load started"))
        rotate("1")
        print("AND-015-AFTER", catalog.node_text(catalog.dump_ui(), "catalog_state"))
        after = catalog.dump_ui()
        print("AND-015-ROWS-AFTER", catalog.node_text(after, "catalog_rows").replace("\n", " | "))
        print("AND-015-OP-AFTER", catalog.node_text(after, "catalog_operation"))
        print("AND-015-PID-AFTER", pid())
        print("AND-015-ACTIVITIES-AFTER", ",".join(ids(r"activity created id=(\d+)")))
        print("AND-015-OWNERS-AFTER", ",".join(ids(r"catalog owner created id=(\d+)")))
        print("AND-015-STARTED", len(ids(r"catalog load started")), "was", started_before)
        rotate("0")

        catalog.adb("logcat", "-c")
        catalog.launch("delayed")
        catalog.tap("load_stories")
        print("AND-016-LOADING", catalog.wait_state("Catalog state: Loading", timeout=12))
        print("AND-016-HELD", fixture.wait_contains("FIXTURE_HELD", 15))
        during = catalog.dump_ui()
        operation = catalog.node_text(during, "catalog_operation")
        activities_before = ids(r"activity created id=(\d+)")
        owners_before = ids(r"catalog owner created id=(\d+)")
        started_before = len(ids(r"catalog load started"))
        print("AND-016-OP", operation)
        print("AND-016-ACTIVITIES", ",".join(activities_before))
        rotate("1")
        later = catalog.dump_ui()
        state_during = catalog.node_text(later, "catalog_state")
        operation_after = catalog.node_text(later, "catalog_operation")
        activities_after = ids(r"activity created id=(\d+)")
        print("AND-016-STATE", state_during)
        print("AND-016-OP-AFTER", operation_after)
        print("AND-016-ACTIVITIES-AFTER", ",".join(activities_after))
        print("AND-016-OWNERS", ",".join(ids(r"catalog owner created id=(\d+)")))
        print("AND-016-STARTED", len(ids(r"catalog load started")))
        check(state_during == "Catalog state: Loading", "AND-016 loading survives recreation")
        check(operation_after == operation and operation != "Operation: none", "AND-016 same operation")
        check(len(activities_after) > len(activities_before), "AND-016 new activity id")
        check(ids(r"catalog owner created id=(\d+)") == owners_before, "AND-016 same owner")
        check(len(ids(r"catalog load started")) == started_before, "AND-016 no duplicate load")
        print("AND-016-RELEASE", release_hold())
        print("AND-016-RELEASED", fixture.wait_contains("FIXTURE_RELEASED", 10))
        print("AND-016-CONTENT", catalog.wait_state("Catalog state: Content", timeout=15))
        rows = catalog.node_text(catalog.dump_ui(), "catalog_rows")
        print("AND-016-ROWS", rows.replace("\n", " | "))
        check("story-delayed" in rows, "AND-016 shows the held story")
        check(len(ids(r"catalog load started")) == started_before, "AND-016 still one load after release")
        rotate("0")

        catalog.adb("logcat", "-c")
        catalog.launch("delayed")
        before_pid = pid()
        held_at = fixture.mark()
        catalog.tap("load_stories")
        print("AND-017-LOADING", catalog.wait_state("Catalog state: Loading", timeout=12))
        print("AND-017-HELD", fixture.wait_contains("FIXTURE_HELD", 15, held_at))
        op = catalog.node_text(catalog.dump_ui(), "catalog_operation")
        catalog.adb("shell", "input", "keyevent", "3")
        time.sleep(0.8)
        catalog.adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
        time.sleep(1.2)
        reveal_catalog("0")
        back = catalog.dump_ui()
        print("AND-017-PID", before_pid, pid())
        print("AND-017-STATE", catalog.node_text(back, "catalog_state"))
        print("AND-017-OP", op, catalog.node_text(back, "catalog_operation"))
        print("AND-017-OWNERS", ",".join(ids(r"catalog owner created id=(\d+)")))
        print("AND-017-STARTED", len(ids(r"catalog load started")))
        check(pid() == before_pid and before_pid != "", "AND-017 same process")
        check(catalog.node_text(back, "catalog_state") == "Catalog state: Loading", "AND-017 still loading")
        check(catalog.node_text(back, "catalog_operation") == op, "AND-017 same operation")
        check(len(ids(r"catalog owner created id=(\d+)")) == 1, "AND-017 one owner")
        check(len(ids(r"catalog load started")) == 1, "AND-017 one load")
        print("AND-017-RELEASE", release_hold())
        fixture.wait_contains("FIXTURE_RELEASED", 10)

        catalog.adb("logcat", "-c")
        catalog.launch("delayed")
        held_at = fixture.mark()
        catalog.tap("load_stories")
        print("AND-018-LOADING", catalog.wait_state("Catalog state: Loading", timeout=12))
        print("AND-018-HELD", fixture.wait_contains("FIXTURE_HELD", 15, held_at))
        op18 = catalog.node_text(catalog.dump_ui(), "catalog_operation")
        rotate("1")
        rotate("0")
        rotate("1")
        done = catalog.dump_ui()
        print("AND-018-STATE", catalog.node_text(done, "catalog_state"))
        print("AND-018-OP", op18, catalog.node_text(done, "catalog_operation"))
        print("AND-018-ACTIVITIES", ",".join(ids(r"activity created id=(\d+)")))
        print("AND-018-STARTED", len(ids(r"catalog load started")))
        check(catalog.node_text(done, "catalog_state") == "Catalog state: Loading", "AND-018 still loading")
        check(catalog.node_text(done, "catalog_operation") == op18, "AND-018 same operation")
        check(len(ids(r"activity created id=(\d+)")) >= 4, "AND-018 repeated recreation")
        check(len(ids(r"catalog load started")) == 1, "AND-018 one load")
        print("AND-018-RELEASE", release_hold())
        fixture.wait_contains("FIXTURE_RELEASED", 10)
        rotate("0")

        catalog.adb("logcat", "-c")
        catalog.launch("delayed")
        held_at = fixture.mark()
        catalog.tap("load_stories")
        print("AND-019-LOADING", catalog.wait_state("Catalog state: Loading", timeout=12))
        print("AND-019-HELD", fixture.wait_contains("FIXTURE_HELD", 15, held_at))
        loading = catalog.dump_ui()
        spinner = catalog.center(loading, "catalog_target")
        catalog.adb("shell", "input", "tap", str(spinner[0]), str(spinner[1]))
        time.sleep(0.8)
        tap_text("Unauthorized token")
        print("AND-019-STATE", catalog.wait_state("Catalog state: Idle", timeout=8))
        changed = catalog.dump_ui()
        print("AND-019-OP", catalog.node_text(changed, "catalog_operation"))
        print("AND-019-LOG")
        print("\n".join(line for line in log_text().splitlines() if "catalog " in line))
        check(wait_log("catalog target changed") and "target=unauthorized" in log_text(), "AND-019 target changed")
        check(wait_log("reason=target") and "callCanceled=true" in log_text(), "AND-019 call cancel")
        check(wait_log("catalog result dropped"), "AND-019 stale result dropped")
        print("AND-019-RELEASE", release_hold())
        time.sleep(1.5)
        settled = catalog.dump_ui()
        print("AND-019-LATER", catalog.node_text(settled, "catalog_state"))
        print("AND-019-ROWS", repr(catalog.node_text(settled, "catalog_rows")))
        check(catalog.node_text(settled, "catalog_state") == "Catalog state: Idle", "AND-019 stays idle")
        check(catalog.node_text(settled, "catalog_rows") == "", "AND-019 no stale rows")

        catalog.adb("logcat", "-c")
        closed_before = fixture.count("FIXTURE_CLIENT_CLOSED")
        catalog.launch("delayed")
        held_at = fixture.mark()
        catalog.tap("load_stories")
        print("AND-020-LOADING", catalog.wait_state("Catalog state: Loading", timeout=12))
        print("AND-020-HELD", fixture.wait_contains("FIXTURE_HELD", 15, held_at))
        loading = catalog.dump_ui()
        cancel = catalog.center(loading, "cancel_load")
        catalog.adb("shell", "input", "tap", str(cancel[0]), str(cancel[1]))
        print("AND-020-STATE", catalog.wait_state("Catalog state: Idle", timeout=8))
        print("AND-020-OP", catalog.node_text(catalog.dump_ui(), "catalog_operation"))
        print("AND-020-LOG")
        print("\n".join(line for line in log_text().splitlines() if "catalog " in line))
        check(
            wait_log("reason=cancel") and "bound=true" in log_text() and "callCanceled=true" in log_text(),
            "AND-020 Call.cancel",
        )
        check(wait_log("catalog result dropped"), "AND-020 stale result dropped")
        print("AND-020-RELEASE", release_hold())
        time.sleep(1.0)
        print("AND-020-FIXTURE-CLOSED", fixture.count("FIXTURE_CLIENT_CLOSED") - closed_before)
        print("AND-020-LATER", catalog.node_text(catalog.dump_ui(), "catalog_state"))
        print("AND-020-ROWS", repr(catalog.node_text(catalog.dump_ui(), "catalog_rows")))
        check(catalog.node_text(catalog.dump_ui(), "catalog_state") == "Catalog state: Idle", "AND-020 stays idle")
        check(catalog.node_text(catalog.dump_ui(), "catalog_rows") == "", "AND-020 no stale rows")

        catalog.adb("logcat", "-c")
        catalog.launch("delayed")
        alive = pid()
        held_at = fixture.mark()
        catalog.tap("load_stories")
        print("AND-021-LOADING", catalog.wait_state("Catalog state: Loading", timeout=12))
        print("AND-021-HELD", fixture.wait_contains("FIXTURE_HELD", 15, held_at))
        catalog.adb("shell", "input", "keyevent", "4")
        # The launcher is resumed quickly, but onCleared was logged at about
        # 5 seconds on this emulator. A 1 second sleep missed it.
        print("AND-021-WAIT", wait_log("catalog owner closed", timeout=12))
        after_pid = pid()
        print("AND-021-PID-BEFORE", alive)
        print("AND-021-PID-AFTER", after_pid)
        print("AND-021-CLOSED", len(ids(r"catalog owner closed")))
        print("AND-021-LOG")
        print("\n".join(line for line in log_text().splitlines() if "catalog " in line))
        if after_pid == alive and alive != "":
            print("AND-021-PROCESS-REMAINED", alive)
        else:
            print("AND-021-PROCESS-EXITED", alive, after_pid)
        check(len(ids(r"catalog owner closed")) >= 1, "AND-021 owner closed")
        check("reason=closed" in log_text(), "AND-021 call retired on close")
        catalog.launch(None)
        idle = catalog.dump_ui()
        print("AND-021-RELAUNCH", catalog.node_text(idle, "catalog_state"))
        print("AND-021-OP", catalog.node_text(idle, "catalog_operation"))
        check(catalog.node_text(idle, "catalog_state") == "Catalog state: Idle", "AND-021 relaunch idle")

        catalog.adb("logcat", "-c")
        print("AND-022-PREPARE", catalog.prepare("mixed"))
        catalog.launch("training")
        catalog.tap("load_stories")
        print("AND-022-CONTENT", catalog.wait_state("Catalog state: Content", timeout=20))
        content = catalog.dump_ui()
        print("AND-022-ROWS", catalog.node_text(content, "catalog_rows").replace("\n", " | "))
        old_pid = pid()
        print("AND-022-PID", old_pid)
        check(old_pid.isdigit(), "AND-022 old pid")
        print("AND-022-OWNER", ",".join(ids(r"catalog owner created id=(\d+)")))
        catalog.adb("shell", "input", "keyevent", "3")
        # am kill does not touch a process whose oom score is still foreground.
        # On this emulator the launcher is resumed within 1 second, but the
        # score stayed 0 until about 5 seconds. Killing at 1 second left the pid.
        background_deadline = time.time() + 8
        last_adj = ""
        while time.time() < background_deadline:
            current = pid()
            if current.isdigit():
                last_adj = (
                    catalog.adb("shell", "cat", f"/proc/{current}/oom_score_adj").stdout or ""
                ).strip()
                if last_adj.lstrip("-").isdigit() and int(last_adj) >= 500:
                    break
            time.sleep(0.4)
        print("AND-022-ADJ-BEFORE-KILL", last_adj)
        killed = catalog.adb("shell", "am", "kill", PKG)
        print("AND-022-KILL", (killed.stdout or "").strip(), (killed.stderr or "").strip())
        time.sleep(1.0)
        gone = pid()
        print("AND-022-PID-AFTER-KILL", repr(gone))
        check(old_pid not in gone.split(), "AND-022 old pid gone")
        print("AND-022-UPDATE", catalog.prepare("update"))
        catalog.adb("logcat", "-c")
        restored = catalog.adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
        start_text = ((restored.stdout or "") + (restored.stderr or "")).strip()
        print("AND-022-START", start_text)
        check("brought to the front" in start_text, "AND-022 task restored")
        time.sleep(1.5)
        new_pid = pid()
        print("AND-022-NEW-PID", new_pid)
        check(new_pid.isdigit() and new_pid != old_pid, "AND-022 new pid")
        print("AND-022-OWNER-LOG")
        print("\n".join(line for line in log_text().splitlines() if "catalog owner created" in line or "catalog load started" in line))
        try:
            print("AND-022-UI", catalog.wait_state("Catalog state: Content", timeout=20))
            restored_rows = catalog.node_text(catalog.dump_ui(), "catalog_rows").replace("\n", " | ")
            print("AND-022-ROWS-AFTER", restored_rows)
            check("8000" in restored_rows and "5000" not in restored_rows, "AND-022 fresh backend rows")
            check("requested=true" in log_text(), "AND-022 requested restored")
        except Exception as exc:
            print("AND-022-UI-RESULT", exc)
            failures.append("AND-022 content")
            try:
                current = catalog.dump_ui()
                print("AND-022-STATE", catalog.node_text(current, "catalog_state"))
                print("AND-022-OP", catalog.node_text(current, "catalog_operation"))
            except Exception as inner:
                print("AND-022-DUMP", inner)

        catalog.adb("shell", "am", "force-stop", PKG)
        time.sleep(0.5)
        catalog.adb("logcat", "-c")
        catalog.launch(None)
        cold = catalog.dump_ui()
        print("AND-023-STATE", catalog.node_text(cold, "catalog_state"))
        print("AND-023-OP", catalog.node_text(cold, "catalog_operation"))
        print("AND-023-OWNER-LOG")
        print("\n".join(line for line in log_text().splitlines() if "catalog owner created" in line))

        catalog.launch("unauthorized")
        catalog.tap("load_stories")
        print("AND-024-ERROR", catalog.wait_state("Catalog state: Error", timeout=20))
        print("RECOVERY", catalog.prepare("mixed"))
        catalog.launch("training")
        catalog.tap("load_stories")
        print("AND-024-CONTENT", catalog.wait_state("Catalog state: Content", timeout=20))
        print("AND-024-ROWS", catalog.node_text(catalog.dump_ui(), "catalog_rows").replace("\n", " | "))
        if failures:
            print("LIFECYCLE_FAILURES", len(failures))
            for label in failures:
                print("FAILED", label)
            return 1
        return 0
    finally:
        put_setting("accelerometer_rotation", original_accel if original_accel in {"0", "1"} else "0")
        put_setting("user_rotation", original_rotation if original_rotation.isdigit() else "0")
        print("ROTATION_RESTORED", setting("accelerometer_rotation"), setting("user_rotation"))
        for process in processes:
            if process.poll() is None:
                process.terminate()
        if fixture_log is not None:
            print("FIXTURE_LINES_BEGIN")
            print("\n".join(fixture_log.lines))
            print("FIXTURE_LINES_END")
        print("PROCESS_LOGS_BEGIN")
        for process in processes:
            try:
                output, _ = process.communicate(timeout=5)
            except Exception:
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
        print(f"LIFECYCLE_FAILED {type(exc).__name__}: {exc}")
        sys.exit(1)
