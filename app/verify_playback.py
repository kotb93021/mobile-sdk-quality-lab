"""Exercise foreground story playback on the already running emulator.

Restores rotation settings it changes. Does not wipe the emulator and does
not stop processes it did not start. This is not an AndroidJUnitRunner test.
"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_catalog", ROOT / "app" / "verify_catalog.py")
assert spec is not None and spec.loader is not None
catalog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(catalog)

PKG = catalog.PKG
ACTIVITY = f"{PKG}/.PlaybackActivity"
FIELDS = (
    "playback_state",
    "playback_playing",
    "playback_engine",
    "playback_position",
    "playback_duration",
    "playback_first_frame",
    "playback_error",
    "playback_generation",
    "playback_instance",
    "playback_session",
    "playback_ttff",
    "playback_rebuffer_count",
    "playback_rebuffer_ms",
    "playback_milestone",
    "playback_events",
)


def log_text() -> str:
    result = catalog.adb("logcat", "-d", "-s", "SDKQualityLab:I")
    return result.stdout or ""


def setting(name: str) -> str:
    result = catalog.adb("shell", "settings", "get", "system", name)
    return (result.stdout or "").strip()


def put_setting(name: str, value: str) -> None:
    catalog.adb("shell", "settings", "put", "system", name, value)


def pid() -> str:
    result = catalog.adb("shell", "pidof", PKG)
    return (result.stdout or "").strip()


def reveal(rotation: str) -> None:
    if rotation in {"1", "3"}:
        catalog.adb("shell", "input", "swipe", "1200", "400", "1200", "900", "300")
    else:
        catalog.adb("shell", "input", "swipe", "540", "700", "540", "1600", "300")
    time.sleep(0.4)


def read_screen() -> dict[str, str]:
    root = catalog.dump_ui()
    return {field: catalog.node_text(root, field) for field in FIELDS}


def wait_field(field: str, expected: str, timeout: float) -> dict[str, str]:
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        try:
            screen = read_screen()
        except RuntimeError:
            reveal(setting("user_rotation"))
            time.sleep(0.3)
            continue
        last = screen[field]
        if last == expected:
            return screen
        time.sleep(0.25)
    raise RuntimeError(f"{field} did not become {expected!r}; last={last!r}")


def wait_custom(description: str, probe, timeout: float):
    deadline = time.time() + timeout
    last = ""
    while time.time() < deadline:
        try:
            screen = read_screen()
        except RuntimeError as exc:
            last = str(exc)
            reveal(setting("user_rotation"))
            time.sleep(0.3)
            continue
        print("SAMPLE", description, screen["playback_state"], screen["playback_playing"], screen["playback_engine"], screen["playback_position"], screen["playback_first_frame"])
        if probe(screen):
            return screen
        last = str(screen.get("playback_state")) + " " + str(screen.get("playback_position"))
        time.sleep(0.25)
    raise RuntimeError(f"{description} not seen; last={last}")


def millis(text: str) -> int:
    match = re.search(r"(-?\d+)", text)
    if not match:
        raise RuntimeError(f"no number in {text!r}")
    return int(match.group(1))


def shot(name: str) -> None:
    destination = ROOT / "docs" / "verification" / name
    with destination.open("wb") as handle:
        subprocess.run(
            catalog.ADB + ["exec-out", "screencap", "-p"],
            stdout=handle,
            check=True,
            timeout=20,
        )
    print("SCREENSHOT", destination.name, destination.stat().st_size)


def open_from_catalog() -> None:
    catalog.launch(None)
    deadline = time.time() + 40
    while time.time() < deadline:
        try:
            catalog.tap("open_playback")
            break
        except RuntimeError:
            catalog.adb("shell", "input", "swipe", "540", "1600", "540", "500", "300")
            time.sleep(0.5)
    else:
        raise RuntimeError("missing bounds open_playback")
    wait_custom("playback screen", lambda screen: "State:" in screen["playback_state"], 12)


def bring_back() -> None:
    # PlaybackActivity is not exported. Starting the exported main activity
    # brings the existing task forward, including the playback screen on top.
    started = catalog.adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
    print("BRING_BACK", ((started.stdout or "") + (started.stderr or "")).strip())
    time.sleep(1.2)


def main() -> int:
    devices = catalog.adb("devices")
    if "emulator-5554\tdevice" not in (devices.stdout or ""):
        print("NOT_VERIFIED emulator-5554 is not online")
        return 2
    original_accel = setting("accelerometer_rotation")
    original_rotation = setting("user_rotation")
    print("ROTATION_BEFORE", original_accel, original_rotation)
    failures: list[str] = []

    def check(condition: bool, label: str) -> None:
        print("PASS" if condition else "FAIL", label)
        if not condition:
            failures.append(label)

    try:
        put_setting("accelerometer_rotation", "0")
        put_setting("user_rotation", "0")
        install = catalog.adb("install", "-r", str(ROOT / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"), timeout=180)
        print("INSTALL", (install.stdout or "").strip(), (install.stderr or "").strip())
        if install.returncode != 0:
            return install.returncode
        catalog.adb("logcat", "-c")
        open_from_catalog()
        ready = wait_field("playback_state", "State: READY", 15)
        print("VID-001", ready["playback_state"], ready["playback_duration"], ready["playback_playing"], ready["playback_position"])
        check(ready["playback_playing"] == "Playing: false", "VID-001 paused after prepare")
        check(millis(ready["playback_duration"]) >= 4_000, "VID-001 duration")
        check(millis(ready["playback_position"]) <= 750, "VID-001 starts near zero")
        check(ready["playback_error"] == "Error: none", "VID-001 no error")

        idle_screen = catalog.dump_ui()
        play_at = catalog.center(idle_screen, "play_story")
        pause_at = catalog.center(idle_screen, "pause_story")
        seek_at = catalog.center(idle_screen, "seek_story")

        def tap_at(point: tuple[int, int]) -> None:
            catalog.adb("shell", "input", "tap", str(point[0]), str(point[1]))

        def count_log(fragment: str) -> int:
            return sum(1 for line in log_text().splitlines() if fragment in line)

        def wait_log_new(fragment: str, previous: int, timeout: float) -> str:
            deadline = time.time() + timeout
            while time.time() < deadline:
                matched = [line for line in log_text().splitlines() if fragment in line]
                if len(matched) > previous:
                    return matched[-1]
                time.sleep(0.2)
            raise RuntimeError(f"log {fragment!r} did not grow past {previous}")

        samples_before = count_log("playback sample")
        tap_at(play_at)
        sample = wait_log_new("playback sample", samples_before, 8)
        print("VID-002-LOG", sample)
        tap_at(pause_at)
        paused = wait_field("playback_playing", "Playing: false", 8)
        shot("day-018-vid-002-playing.png")
        print("VID-002", paused["playback_first_frame"], paused["playback_engine"], paused["playback_playing"], paused["playback_position"])
        check("playing=true" in sample and "engine=true" in sample and "firstFrame=true" in sample, "VID-002 live sample")
        check(paused["playback_first_frame"] == "First frame: yes", "VID-002 first frame")
        check(millis(paused["playback_position"]) >= 500, "VID-002 position advanced")

        first_position = millis(paused["playback_position"])
        time.sleep(1.2)
        held = read_screen()
        second_position = millis(held["playback_position"])
        print("VID-003", first_position, second_position, held["playback_engine"])
        check(abs(second_position - first_position) <= 400, "VID-003 position stable")
        check(held["playback_engine"] == "Engine playing: false", "VID-003 engine paused")

        samples_before = count_log("playback sample")
        tap_at(play_at)
        resumed = wait_log_new("playback sample", samples_before, 8)
        print("VID-004-LOG", resumed)
        tap_at(pause_at)
        after_resume = wait_field("playback_playing", "Playing: false", 8)
        print("VID-004", second_position, after_resume["playback_position"])
        check(millis(after_resume["playback_position"]) >= second_position + 400, "VID-004 resumed")

        tap_at(seek_at)
        sought = wait_custom(
            "seek",
            lambda screen: abs(millis(screen["playback_position"]) - 2_000) <= 750,
            8,
        )
        print("VID-005", sought["playback_position"], sought["playback_playing"])
        check(abs(millis(sought["playback_position"]) - 2_000) <= 750, "VID-005 seek near 2000")

        before_rotate = read_screen()
        saved_position = millis(before_rotate["playback_position"])
        activities_before = re.findall(r"playback activity created id=(\d+)", log_text())
        player_before = millis(before_rotate["playback_instance"])
        print("VID-009-BEFORE", saved_position, player_before, activities_before)
        put_setting("user_rotation", "1")
        time.sleep(1.2)
        reveal("1")
        rotated = wait_custom(
            "rotated playback",
            lambda screen: "State:" in screen["playback_state"],
            15,
        )
        activities_after = re.findall(r"playback activity created id=(\d+)", log_text())
        print("VID-009", rotated["playback_state"], rotated["playback_position"], rotated["playback_playing"], rotated["playback_instance"])
        print("VID-009-ACTIVITIES", ",".join(activities_after))
        check(len(activities_after) > len(activities_before), "VID-009 new activity")
        check(millis(rotated["playback_instance"]) != player_before, "VID-009 new player")
        check(abs(millis(rotated["playback_position"]) - saved_position) <= 750, "VID-009 position restored")
        check(rotated["playback_playing"] == "Playing: false", "VID-009 stays paused")
        put_setting("user_rotation", "0")
        time.sleep(1.0)
        reveal("0")
        wait_custom("portrait playback", lambda screen: "State:" in screen["playback_state"], 12)

        before_background = read_screen()
        background_position = millis(before_background["playback_position"])
        background_player = millis(before_background["playback_instance"])
        released_before = log_text().count("player released")
        catalog.adb("shell", "input", "keyevent", "3")
        time.sleep(1.0)
        bring_back()
        reveal("0")
        returned = wait_custom("returned playback", lambda screen: "State:" in screen["playback_state"], 12)
        print("VID-010", returned["playback_position"], returned["playback_playing"], returned["playback_instance"])
        print("VID-010-RELEASED", log_text().count("player released"), "was", released_before)
        check(log_text().count("player released") > released_before, "VID-010 player released")
        check(millis(returned["playback_instance"]) != background_player, "VID-010 new player")
        check(abs(millis(returned["playback_position"]) - background_position) <= 750, "VID-010 position restored")
        check(returned["playback_playing"] == "Playing: false", "VID-010 stays paused")

        before_end = read_screen()
        local_duration = millis(before_end["playback_duration"])
        print("VID-006-BEFORE", before_end["playback_session"], before_end["playback_duration"], before_end["playback_position"])
        check(11_000 <= local_duration <= 13_000, "VID-006 local file duration")
        ended_before = count_log("playback ended")
        catalog.tap("play_story")
        ended_log = wait_log_new("playback ended", ended_before, 20)
        print("VID-006-LOG", ended_log)
        ended = wait_field("playback_state", "State: ENDED", 8)
        print("VID-006", ended["playback_state"], ended["playback_position"], ended["playback_playing"], ended["playback_engine"])
        check(ended["playback_playing"] == "Playing: false", "VID-006 not playing at end")
        check(ended["playback_engine"] == "Engine playing: false", "VID-006 engine stopped")
        check(abs(millis(ended["playback_position"]) - local_duration) <= 750, "VID-006 position stays within the file")

        catalog.tap("play_broken")
        broken = wait_custom(
            "broken file error",
            lambda screen: screen["playback_error"] != "Error: none",
            12,
        )
        print("VID-007", broken["playback_error"], broken["playback_state"], broken["playback_playing"])
        check(broken["playback_error"] != "Error: none", "VID-007 error shown")
        check(broken["playback_state"] != "State: READY" or broken["playback_error"] != "Error: none", "VID-007 not a clean ready state")
        shot("day-018-vid-007-error.png")

        catalog.tap("play_valid")
        recovered = wait_custom(
            "valid recovery",
            lambda screen: screen["playback_error"] == "Error: none" and screen["playback_state"] == "State: READY",
            12,
        )
        print("VID-008", recovered["playback_state"], recovered["playback_error"], recovered["playback_duration"])
        check(recovered["playback_error"] == "Error: none", "VID-008 error cleared")
        check(millis(recovered["playback_duration"]) >= 4_000, "VID-008 valid duration")

        alive = pid()
        released_before_finish = count_log("player released")
        catalog.adb("shell", "input", "keyevent", "4")
        try:
            release_line = wait_log_new("player released", released_before_finish, 5)
        except RuntimeError:
            release_line = ""
        print("VID-011-PID", alive, pid())
        print("VID-011-RELEASED", release_line)
        check(release_line != "", "VID-011 player released")
        check(pid() == alive and alive != "", "VID-011 process remained")

        added_before = log_text().count("player listener added")
        removed_before = log_text().count("player listener removed")
        open_from_catalog()
        wait_field("playback_state", "State: READY", 15)
        catalog.adb("shell", "input", "keyevent", "4")
        try:
            wait_log_new("player listener removed", removed_before, 5)
        except RuntimeError:
            pass
        added_after = count_log("player listener added")
        removed_after = count_log("player listener removed")
        print("VID-012", added_before, removed_before, added_after, removed_after)
        check(added_after == added_before + 1, "VID-012 one listener added")
        check(removed_after == removed_before + 1, "VID-012 one listener removed")
        check(added_after == removed_after, "VID-012 listeners balanced")

        if failures:
            print("PLAYBACK_FAILURES", len(failures))
            for label in failures:
                print("FAILED", label)
            return 1
        return 0
    finally:
        put_setting("accelerometer_rotation", original_accel if original_accel in {"0", "1"} else "0")
        put_setting("user_rotation", original_rotation if original_rotation.isdigit() else "0")
        print("ROTATION_RESTORED", setting("accelerometer_rotation"), setting("user_rotation"))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"PLAYBACK_FAILED {type(exc).__name__}: {exc}")
        sys.exit(1)
