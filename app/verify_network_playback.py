"""Exercise debug network playback against the loopback media fixture.

Uses emulator-5554 only. Starts one fixture process and stops only that
process. Does not wipe the emulator. This is not an AndroidJUnitRunner test.
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

from verification_result import acceptance_exit, gated_recovery

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_playback", ROOT / "app" / "verify_playback.py")
assert spec is not None and spec.loader is not None
playback = importlib.util.module_from_spec(spec)
spec.loader.exec_module(playback)
catalog = playback.catalog

PORT = 8770


class ServerLog:
    def __init__(self, process: subprocess.Popen[str]) -> None:
        self.lines: list[str] = []
        self.lock = threading.Lock()

        def drain() -> None:
            assert process.stdout is not None
            for line in process.stdout:
                text = line.rstrip()
                with self.lock:
                    self.lines.append(text)
                print("SERVER", text)

        threading.Thread(target=drain, daemon=True).start()

    def text(self) -> str:
        with self.lock:
            return "\n".join(self.lines)

    def count(self, fragment: str) -> int:
        return self.text().count(fragment)

    def wait(self, fragment: str, timeout: float) -> bool:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if fragment in self.text():
                return True
            time.sleep(0.1)
        return False


def swipe(direction: str) -> None:
    if direction == "up":
        catalog.adb("shell", "input", "swipe", "540", "1500", "540", "500", "300")
    else:
        catalog.adb("shell", "input", "swipe", "540", "500", "540", "1600", "300")
    time.sleep(0.35)


def press(resource_id: str) -> None:
    for _ in range(8):
        try:
            catalog.tap(resource_id)
            return
        except RuntimeError:
            swipe("up")
    raise RuntimeError(f"missing {resource_id}")


def screen() -> dict[str, str]:
    return playback.read_screen()


def session_of(values: dict[str, str]) -> str:
    text = values.get("playback_session", "")
    return text.replace("Session:", "").strip()


def main() -> int:
    devices = catalog.adb("devices")
    if "emulator-5554\tdevice" not in (devices.stdout or ""):
        print("SKIPPED emulator-5554 is not online")
        return 2
    if catalog.port_open(PORT):
        print(f"SKIPPED port {PORT} is already open. This script will not stop that process.")
        return 2
    original_accel = playback.setting("accelerometer_rotation")
    original_rotation = playback.setting("user_rotation")
    print("ROTATION_BEFORE", original_accel, original_rotation)
    server = subprocess.Popen(
        [sys.executable, "-u", "fixtures/media_fixture_server.py", "--port", str(PORT), "--delay", "2", "--gate-bytes", "60000", "--flaky-failures", "2"],
        cwd=ROOT / "api-quality-lab",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    log = ServerLog(server)
    failures: list[str] = []
    unverified: list[str] = []

    def check(condition: bool, label: str) -> None:
        print("PASS" if condition else "FAIL", label)
        if not condition:
            failures.append(label)

    def note_unverified(label: str, detail: str) -> None:
        print("NOT_VERIFIED", label, detail)
        unverified.append(label)

    try:
        if not log.wait("MEDIA_READY", 10):
            print("SKIPPED media fixture did not start")
            return 2
        playback.put_setting("accelerometer_rotation", "0")
        playback.put_setting("user_rotation", "0")
        install = catalog.adb("install", "-r", str(ROOT / "app" / "build" / "outputs" / "apk" / "debug" / "app-debug.apk"), timeout=180)
        print("INSTALL", (install.stdout or "").strip(), (install.stderr or "").strip())
        if install.returncode != 0:
            return install.returncode
        catalog.adb("logcat", "-c")
        playback.open_from_catalog()
        play_at = None
        for _ in range(6):
            try:
                play_at = catalog.center(catalog.dump_ui(), "play_story")
                break
            except RuntimeError:
                swipe("down")
        if play_at is None:
            raise RuntimeError("play button was not on screen")

        press("play_network")
        ready = playback.wait_custom(
            "network ready",
            lambda values: values["playback_state"] == "State: READY" and values["playback_error"] == "Error: none",
            20,
        )
        print("VID-013-READY", ready["playback_state"], ready["playback_duration"], ready["playback_playing"], ready["playback_ttff"], ready["playback_milestone"])
        network_session = session_of(ready)
        samples_before = playback.log_text().count("playback sample")
        press("play_story")
        # play_story was already pressed above. Wait for the sample from that press.
        deadline = time.time() + 8
        sample_line = ""
        while time.time() < deadline:
            matched = [line for line in playback.log_text().splitlines() if "playback sample" in line]
            if len(matched) > samples_before:
                sample_line = matched[-1]
                break
            time.sleep(0.2)
        print("VID-013-LOG", sample_line)
        playback.shot("day-019-vid-013-playing.png")
        press("pause_story")
        paused = playback.wait_field("playback_playing", "Playing: false", 8)
        print("VID-013", paused["playback_first_frame"], paused["playback_position"], paused["playback_milestone"], paused["playback_session"])
        check("playing=true" in sample_line and "firstFrame=true" in sample_line, "VID-013 live sample")
        check(paused["playback_first_frame"] == "First frame: yes", "VID-013 first frame")
        check(playback.millis(paused["playback_position"]) >= 400, "VID-013 position advanced")
        first_frames = playback.log_text().count(f"playback event FIRST_FRAME session={network_session}")
        print("VID-024", network_session, first_frames, paused["playback_ttff"])
        check(first_frames == 1, "VID-024 one first frame for the session")
        check(paused["playback_ttff"] != "TTFF: unknown", "VID-024 ttff known")

        press("seek_story")
        sought = playback.wait_custom(
            "network seek",
            lambda values: abs(playback.millis(values["playback_position"]) - 2_000) <= 750,
            8,
        )
        print("VID-016", sought["playback_position"], sought["playback_playing"])
        check(abs(playback.millis(sought["playback_position"]) - 2_000) <= 750, "VID-016 seek near 2000")
        range_lines = [line for line in log.text().splitlines() if "MEDIA_RANGE /media/story-motion.mp4" in line and "range=bytes=" in line and "status=206" in line]
        print("VID-015-RANGES", range_lines)
        if range_lines:
            check(True, "VID-015 device range returned 206")
        else:
            note_unverified("VID-015", "no 206 range response was observed; server unit tests cover the header contract")

        before = screen()
        saved_position = playback.millis(before["playback_position"])
        saved_session = session_of(before)
        player_before = playback.millis(before["playback_instance"])
        frames_before = playback.log_text().count(f"playback event FIRST_FRAME session={saved_session}")
        playback.put_setting("user_rotation", "1")
        time.sleep(1.2)
        playback.reveal("1")
        rotated = playback.wait_custom("rotated network", lambda values: "State:" in values["playback_state"], 15)
        print("VID-025", rotated["playback_session"], rotated["playback_position"], rotated["playback_playing"], rotated["playback_instance"])
        frames_after = playback.log_text().count(f"playback event FIRST_FRAME session={saved_session}")
        check(session_of(rotated) == saved_session, "VID-025 same session")
        check(frames_after == frames_before, "VID-025 no extra first frame")
        check(playback.millis(rotated["playback_instance"]) != player_before, "VID-025 new player")
        check(abs(playback.millis(rotated["playback_position"]) - saved_position) <= 750, "VID-025 position restored")
        check(rotated["playback_playing"] == "Playing: false", "VID-025 stays paused")
        playback.put_setting("user_rotation", "0")
        time.sleep(1.0)
        playback.reveal("0")

        background_position = playback.millis(screen()["playback_position"])
        old_pid = playback.pid()
        catalog.adb("shell", "input", "keyevent", "3")
        time.sleep(1.0)
        killed = old_pid
        for _ in range(4):
            catalog.adb("shell", "am", "kill", catalog.PKG)
            time.sleep(1.0)
            killed = playback.pid()
            if killed == "":
                break
        print("VID-026-KILL", old_pid, killed)
        started = catalog.adb("shell", "am", "start", "-n", f"{catalog.PKG}/.MainActivity")
        print("VID-026-START", ((started.stdout or "") + (started.stderr or "")).strip())
        time.sleep(1.5)
        playback.reveal("0")
        try:
            restored = playback.wait_custom("process restore", lambda values: "State:" in values["playback_state"], 12)
            new_pid = playback.pid()
            print("VID-026", new_pid, restored["playback_session"], restored["playback_position"], restored["playback_playing"])
            recreated = "mode=recreated" in playback.log_text()
            print("VID-026-RECREATED", recreated)
            if killed != "":
                note_unverified("VID-026", f"am kill left pid {killed}")
            else:
                check(new_pid != "" and new_pid != old_pid, "VID-026 new pid")
                check(recreated, "VID-026 recreated log")
                check(session_of(restored) != saved_session, "VID-026 new session")
            check(restored["playback_playing"] == "Playing: false", "VID-026 stays paused")
            check(abs(playback.millis(restored["playback_position"]) - background_position) <= 750, "VID-026 position restored")
        except RuntimeError as exc:
            note_unverified("VID-026", str(exc))

        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/control/reset", data=b"", timeout=3).read()
        press("play_delayed")
        delayed = playback.wait_custom(
            "delayed ready",
            lambda values: values["playback_state"] == "State: READY" and values["playback_error"] == "Error: none",
            20,
        )
        print("VID-014", delayed["playback_state"], delayed["playback_ttff"], delayed["playback_duration"], delayed["playback_first_frame"])
        check(delayed["playback_state"] == "State: READY", "VID-014 ready")
        check("MEDIA_DELAY_DONE" in log.text(), "VID-014 server delayed")
        ttff = playback.millis(delayed["playback_ttff"]) if "unknown" not in delayed["playback_ttff"] else -1
        print("VID-014-TTFF", ttff)
        check(ttff >= 1_500, "VID-014 ttff after the delay")

        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/control/reset", data=b"", timeout=3).read()
        status_before = log.count("MEDIA_STATUS 503")
        press("play_flaky")
        flaky = playback.wait_custom(
            "flaky ready",
            lambda values: values["playback_error"] == "Error: none" and "12000" in values["playback_duration"],
            20,
        )
        statuses = [line for line in log.text().splitlines() if "MEDIA_STATUS" in line and "/media/flaky.mp4" in line]
        print("VID-019", flaky["playback_state"], flaky["playback_error"], statuses)
        check(flaky["playback_state"] == "State: READY", "VID-019 recovered")
        check(log.count("MEDIA_STATUS 503") - status_before >= 1, "VID-019 saw a 503")
        check(any("attempt=3" in line for line in statuses), "VID-019 third attempt served the file")

        missing_before = log.count("MEDIA_STATUS 404 /media/missing.mp4")
        press("play_missing")
        missing = playback.wait_custom(
            "missing error",
            lambda values: values["playback_error"] != "Error: none",
            15,
        )
        time.sleep(1.5)
        missing_count = log.count("MEDIA_STATUS 404 /media/missing.mp4") - missing_before
        print("VID-020", missing["playback_error"], missing["playback_playing"], missing_count)
        check(missing["playback_playing"] == "Playing: false", "VID-020 not playing")
        check(missing["playback_error"] != "Error: none", "VID-020 error shown")
        check(1 <= missing_count <= 3, "VID-020 bounded 404 requests")

        press("play_invalid_net")
        invalid = playback.wait_custom(
            "invalid network",
            lambda values: values["playback_error"] != "Error: none",
            15,
        )
        print("VID-021", invalid["playback_error"], invalid["playback_state"], invalid["playback_playing"])
        check("PARSING" in invalid["playback_error"] or invalid["playback_error"] != "Error: none", "VID-021 error shown")
        check(invalid["playback_playing"] == "Playing: false", "VID-021 not playing")

        press("play_network")
        recovered = playback.wait_custom(
            "network recovery",
            lambda values: values["playback_error"] == "Error: none" and values["playback_state"] == "State: READY",
            15,
        )
        print("VID-022", recovered["playback_state"], recovered["playback_error"], recovered["playback_duration"])
        check(recovered["playback_error"] == "Error: none", "VID-022 error cleared")
        check("12000" in recovered["playback_duration"], "VID-022 duration")

        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/control/reset", data=b"", timeout=3).read()
        gated_at = None
        for _ in range(8):
            try:
                gated_at = catalog.center(catalog.dump_ui(), "play_gated")
                break
            except RuntimeError:
                swipe("up")
        played = False
        if gated_at is None:
            note_unverified("VID-017", "gated button was not found")
            note_unverified("VID-018", "gated button was not found")
        else:
            catalog.adb("shell", "input", "tap", str(gated_at[0]), str(gated_at[1]))
            for _ in range(6):
                try:
                    catalog.tap("play_story")
                    played = True
                    break
                except RuntimeError:
                    swipe("down")
            print("VID-017-PLAY-TAPPED", played)
        held = log.wait("MEDIA_GATED_HELD", 12) if gated_at is not None else False
        print("VID-017-HELD", held)
        gated_session = ""
        for line in playback.log_text().splitlines():
            if "PLAY_REQUESTED" in line and "media=story-gated" in line and "session=" in line:
                gated_session = line.split("session=", 1)[1].split()[0]
        print("VID-017-SESSION", gated_session)
        recovery = "NOT_VERIFIED"
        if gated_at is None or not held or not played or not gated_session:
            if gated_at is not None:
                note_unverified("VID-017", "gate, play, or session was not observed")
                note_unverified("VID-018", "gate, play, or session was not observed")
        else:
            deadline = time.time() + 20
            released_gate = False
            while time.time() < deadline:
                if not released_gate and f"REBUFFER_STARTED session={gated_session}" in playback.log_text():
                    urllib.request.urlopen(f"http://127.0.0.1:{PORT}/control/release", data=b"", timeout=3).read()
                    released_gate = True
                recovery = gated_recovery(playback.log_text().splitlines(), gated_session)
                if recovery == "PASS":
                    break
                time.sleep(0.25)
            print("VID-017-018", recovery, "held", held)
            if recovery == "PASS":
                check(True, "VID-017 playback started then rebuffered")
                check(True, "VID-018 playback advanced after the stall")
            elif recovery == "FAIL":
                check(False, "VID-017 playback started then rebuffered")
                check(False, "VID-018 playback advanced after the stall")
            else:
                note_unverified("VID-017", "rebuffer evidence incomplete")
                note_unverified("VID-018", "recovery evidence incomplete")

        released_before = playback.log_text().count("player released")
        closed_before = log.count("MEDIA_CLIENT_CLOSED")
        alive = playback.pid()
        urllib.request.urlopen(f"http://127.0.0.1:{PORT}/control/reset", data=b"", timeout=3).read()
        if gated_at is not None:
            catalog.adb("shell", "input", "tap", str(gated_at[0]), str(gated_at[1]))
        log.wait("MEDIA_GATED_HELD", 8)
        for _ in range(3):
            if playback.log_text().count("player released") > released_before:
                break
            catalog.adb("shell", "input", "keyevent", "4")
            time.sleep(1.0)
        print("VID-023", playback.log_text().count("player released"), released_before, playback.pid(), alive, log.count("MEDIA_CLIENT_CLOSED"), closed_before)
        check(playback.log_text().count("player released") > released_before, "VID-023 player released")
        check(playback.pid() == alive and alive != "", "VID-023 process remained")
        print("VID-023-CLIENT-CLOSED", log.count("MEDIA_CLIENT_CLOSED") - closed_before)

        privacy = [line for line in log.text().splitlines() if line.startswith("MEDIA_PRIVACY")]
        secret_logs = [line for line in playback.log_text().splitlines() if "training-reader-token" in line or "Authorization" in line]
        print("VID-027-PRIVACY", len(privacy), "bad-server", sum("authorization=present" in line or "token=present" in line for line in privacy))
        print("VID-027-LOGCAT", len(secret_logs))
        check(privacy and all("authorization=absent" in line and "token=absent" in line for line in privacy), "VID-027 no credential on media requests")
        check(not secret_logs, "VID-027 logcat has no token")

        if failures:
            print("NETWORK_FAILURES", len(failures))
            for label in failures:
                print("FAILED", label)
        if unverified:
            print("NETWORK_UNVERIFIED", ",".join(unverified))
        results = {label: "FAIL" for label in failures}
        results.update({label: "NOT_VERIFIED" for label in unverified})
        if not failures and not unverified:
            results["acceptance"] = "PASS"
        print("NETWORK_EXIT", acceptance_exit(results))
        return acceptance_exit(results)
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
        playback.put_setting("accelerometer_rotation", original_accel if original_accel in {"0", "1"} else "0")
        playback.put_setting("user_rotation", original_rotation if original_rotation.isdigit() else "0")
        print("ROTATION_RESTORED", playback.setting("accelerometer_rotation"), playback.setting("user_rotation"))
        print("SERVER_STOPPED", server.pid)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"NETWORK_FAILED {type(exc).__name__}: {exc}")
        sys.exit(1)
