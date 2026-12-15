import unittest

from verification_result import acceptance_exit, gated_recovery


class AcceptanceExitTest(unittest.TestCase):
    def test_all_pass_is_success(self) -> None:
        self.assertEqual(acceptance_exit({"VID-013": "PASS", "VID-018": "PASS"}), 0)

    def test_failure_is_not_success(self) -> None:
        self.assertEqual(acceptance_exit({"VID-013": "PASS", "VID-020": "FAIL"}), 1)

    def test_unverified_mandatory_is_not_success(self) -> None:
        self.assertEqual(acceptance_exit({"VID-013": "PASS", "VID-018": "NOT_VERIFIED"}), 1)

    def test_skip_is_distinct_from_failure(self) -> None:
        self.assertEqual(acceptance_exit({"VID-013": "SKIPPED"}), 2)

    def test_unknown_label_is_not_success(self) -> None:
        self.assertEqual(acceptance_exit({"VID-013": "GREEN"}), 1)


class GatedRecoveryTest(unittest.TestCase):
    def test_stall_then_later_position_passes(self) -> None:
        lines = [
            "playback sample position=1039 playing=true engine=true firstFrame=true state=READY session=s1",
            "playback sample position=7761 playing=true engine=true firstFrame=true state=READY session=s1",
            "playback event REBUFFER_STARTED session=s1 media=story-gated category=none",
            "playback event REBUFFER_ENDED session=s1 media=story-gated category=none",
            "playback sample position=8291 playing=true engine=true firstFrame=true state=READY session=s1",
        ]
        self.assertEqual(gated_recovery(lines, "s1"), "PASS")

    def test_missing_events_stay_unverified(self) -> None:
        self.assertEqual(gated_recovery([], "s1"), "NOT_VERIFIED")

    def test_no_progress_after_the_stall_fails(self) -> None:
        lines = [
            "playback sample position=4000 playing=true session=s1",
            "playback event REBUFFER_STARTED session=s1",
            "playback event REBUFFER_ENDED session=s1",
            "playback sample position=4100 playing=true session=s1",
        ]
        self.assertEqual(gated_recovery(lines, "s1"), "FAIL")

    def test_startup_only_does_not_count(self) -> None:
        lines = [
            "playback sample position=200 playing=true session=s1",
            "playback event REBUFFER_STARTED session=s1",
            "playback event REBUFFER_ENDED session=s1",
            "playback sample position=900 playing=true session=s1",
        ]
        self.assertEqual(gated_recovery(lines, "s1"), "FAIL")


if __name__ == "__main__":
    unittest.main()
