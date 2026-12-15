"""Exit rules for the device verification scripts.

PASS, FAIL, NOT_VERIFIED, and SKIPPED stay distinct. A failed or unverified
mandatory scenario is not a successful acceptance. SKIPPED means the scenario
was not attempted because the environment was unavailable.
"""

from __future__ import annotations

import re

OUTCOMES = {"PASS", "FAIL", "NOT_VERIFIED", "SKIPPED"}


def acceptance_exit(results: dict[str, str]) -> int:
    if not results or any(value not in OUTCOMES for value in results.values()):
        return 1
    if any(value == "FAIL" for value in results.values()):
        return 1
    if any(value == "NOT_VERIFIED" for value in results.values()):
        return 1
    if any(value == "SKIPPED" for value in results.values()):
        return 2
    return 0


def gated_recovery(lines: list[str], session: str) -> str:
    """Decide whether one gated session showed a stall and then moved on.

    PASS needs, for that session, a playing sample at 1000 ms or later, then
    REBUFFER_STARTED, then REBUFFER_ENDED, then another playing sample at least
    400 ms after the last sample from before the stall. Missing evidence is
    NOT_VERIFIED. Evidence that playback moved backward or never reached 1000 ms
    is FAIL.
    """
    if not session:
        return "NOT_VERIFIED"
    before: list[int] = []
    after: list[int] = []
    started = False
    ended = False
    for line in lines:
        if session not in line:
            continue
        if "playback sample" in line and "playing=true" in line:
            match = re.search(r"position=(\d+)", line)
            if match is None:
                continue
            position = int(match.group(1))
            if not started:
                before.append(position)
            elif ended:
                after.append(position)
        elif "REBUFFER_STARTED" in line and not started:
            started = True
        elif "REBUFFER_ENDED" in line and started and not ended:
            ended = True
    if not before or not started:
        return "NOT_VERIFIED"
    if before[-1] < 1_000:
        return "FAIL"
    if not ended:
        return "NOT_VERIFIED"
    if not after:
        return "NOT_VERIFIED"
    if after[-1] >= before[-1] + 400:
        return "PASS"
    return "FAIL"
