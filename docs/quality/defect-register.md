# Defect register

Date: 12 December 2026.

This register lists original product findings from the lab investigations. A later check that showed a correction was incomplete is recorded on the same finding. Mutations that were inserted on purpose are listed after the findings and are not given defect ids.

No customer impact, production incident, severity approval, or historical timestamp beyond the evidence documents is claimed. Status means the lab checks named here, not a production closure.

## DEF-001 — Invalid JSON integer literals

- Component: `HttpStorySource` JSON parsing.
- Requirement: REQ-005. A numeric expiry is a JSON number. A leading plus or a leading zero is not accepted.
- Observed: `+2000` and `02000` were accepted by the first parser.
- Evidence: INV-003 and the Day 008 verification notes.
- Cause: the parser accepted integer spellings that the requirement rejects.
- Correction: the parser rejects those spellings and fails the catalog.
- Confirmation: the restored suite after that correction passed, including the literal cases. Later full suites, including the 78 executions on 12 December 2026, still pass.
- Remaining limit: the tests name those two spellings and the other cases in the suite. They do not list every illegal JSON number.
- Status: corrected in the current SDK tests.

## DEF-002 — Unread HTTP request body

- Component: training API request handling.
- Requirement: the training server reads a request body before it writes the next response, so a later request is not answered with the leftover body.
- Observed: after a POST whose body was not read, the next request could be answered with HTTP 501.
- Evidence: INV-005.
- Cause: the unread body remained on the connection.
- Correction: the handler drains the body before finishing the response.
- Confirmation: later collection runs, including 27 requests and 105 assertions on 12 December 2026, completed without that 501.
- Remaining limit: the collection is one scripted sequence on loopback.
- Status: corrected for the executed collection.

## DEF-003 — Missing request-body read deadline

- Component: training API body read.
- Requirement: a declared body that never arrives must stop inside the server's deadline instead of holding the client.
- Observed: a stalled `Content-Length` body produced no response bytes. The client waited about 3.11 seconds and received 0 bytes.
- Evidence: Day 010 connection-check notes.
- Cause: the body read had no deadline.
- Correction, final: one monotonic 2 second deadline for that read, using `read1` so a short read can be checked against the deadline.
- Confirmation: the Day 013 acceptance connection check observed a stall at about 2.00 seconds with HTTP 400, and a drip at about 2.02 seconds with HTTP 400 after 5 of 80 declared bytes. The 12 December collection also returned 400 for the invalid UTF-8 and oversized probes. Those probes are not the stall and drip cases. `connection_checks.py` was not rerun on 12 December.
- Remaining limit: chunked bodies and extra bytes after `Content-Length` are not covered. The deadline is the training server's read limit, not an Android client timeout.
- Status: corrected for the stall and drip cases that were executed. The remaining body shapes stay uncovered.

### Follow-up on DEF-003, not a new defect

The first correction used a socket inactivity timeout. A later drip sent one byte about every 0.4 seconds. The client received HTTP 400 at about 5.08 seconds. The inactivity timer reset on each byte, so the overall wait was not 2 seconds.

A following attempt used a monotonic deadline but still called a read that waits for the full count. The drip postponed that wait. The check elapsed about 3.67 seconds, 9 bytes had been sent, and there was no response.

Those two results are evidence that the first corrections were incomplete. They are not counted as DEF-004 or DEF-005.

## DEF-004 — Postman summary accepted as current without its commit

- Component: quality evidence reporter, Postman summary adapter.
- Requirement: a summary that records a git commit is current evidence only when that commit string matches the requested baseline. A mismatch is stale.
- Observed: during Day 014 acceptance, a real Postman summary was parsed with a new execution id and `current=True`. The adapter marked the rows `valid` and current even though the file recorded its own git commit. A new test expected `stale` and received `valid`.
- Evidence: `docs/verification/day-014-quality-strategy.md`, section "Independent acceptance, 12 December 2026".
- Cause: the adapter applied the caller's `current` flag and did not compare `git.commit` with the baseline.
- Correction: when the summary contains a commit, the rows stay current only if that string equals the requested baseline. Otherwise `current` is false and a valid row becomes `stale`. A missing baseline with a recorded commit is also stale.
- Confirmation: `test_postman_commit_mismatch_is_not_accepted_as_current` and `test_postman_commit_without_baseline_is_not_current` expect `stale` and `current` false. The restored reporter suite after that correction was 25 tests, exit 0.
- Remaining limit: an exact commit-string match is not freshness and not a signature. A historical summary from the same commit, or a summary whose `git.dirty` is true, can still match the baseline string. JUnit XML has no commit, so its current flag stays the caller's assertion. The reporter does not claim tamper-proof evidence.
- Status: corrected for a mismatched or missing baseline. Freshness of a matching commit is not proven.

## DEF-005 — Playback stayed READY after the file duration

- Component: debug `StoryPlayer` completion reporting.
- Requirement: REQ-009. When the local file reaches the end, the state is ENDED.
- Observed: `story-motion` reported `Duration: 12000 ms` and stayed `state=3` (READY) while `currentPosition` kept moving. One run reached position 17952 ms with no `playback ended` line after 18 seconds. An earlier script run later logged `playback ended position=22475`. The file is 12.000 seconds and 360 frames. The overrun log was `duration=12000 buffered=12000 live=false loading=false`.
- Evidence: Day 020 acceptance notes in `docs/verification/day-019-playback-quality.md`.
- Cause: Media3 kept READY and extrapolated the position clock after the file was fully buffered. The verification wait of 20 seconds, starting from about 2000 ms, expired before that late ENDED callback.
- Correction: once playback is requested, the position has reached the known duration, and the buffer has also reached that duration, the snapshot reports ENDED, clamps the reported position to the duration, and clears playWhenReady. A pause or a short buffer does not.
- Confirmation: three plays from position 0 logged `playback ended position=12000` at about 12.3 to 12.5 seconds. Exits 0, 0, and 0.
- Engine check, 14 December 2026, emulator-5554, session `1fc8aaec-77a7-4bec-9e93-56cba2112ed7`. At the latch the raw Media3 state was 3 (READY), `isPlaying` true, `playWhenReady` true, position 12758, duration 12000, buffered 12000. The next line, about 10 ms later, was still state 3, with `isPlaying` false and `playWhenReady` false, position 12758. Later samples stayed state 3 and not playing, with the engine position held near 12766. The screen said ENDED, Playing false, Engine playing false, Position 12000 ms, because the snapshot clamps and forces those two flags. One `playback ended` line and one `PLAYBACK_COMPLETED` line. Pressing Play again set `playWhenReady` true at position 12766 and the latch cleared it in the same turn. It did not seek to 0, and it did not emit a second completion. About two seconds later Media3 itself reported state 4 (ENDED) while still not playing, with the engine position held at 12887. Clearing `playWhenReady` does stop further playback. A snapshot that says ENDED does not by itself prove that Media3 has entered STATE_ENDED.
- Remaining limit: the reported position is clamped. Media3's own position is not rewound. Replay from the Play button does not restart from 0. One API 37 emulator. The temporary engine log lines were removed; `StoryPlayer.kt` matches the committed source again.
- Status: corrected for the reporting contract and for stopping further playback. Not a claim that the snapshot writes Media3's playback state.

## Deliberate mutations

These were inserted to see whether existing tests notice, then removed. They are not product defects.

| Experiment | What was changed | What the tests did |
|---|---|---|
| Day 008 partial catalog | Invalid stories were skipped instead of failing the catalog | 11 tests failed. The change was restored. |
| Day 009 `Long` subtraction | `currentTime >= expiryTime` was replaced with `currentTime - expiryTime >= 0L` | TC-057 and TC-058 failed. Ordinary 999, 1000, and 1001 stayed green. The change was restored. |
| Day 012 missed update | An update path did not persist the new expiry | The database and API checks that read the stored row failed. The change was restored. |
| Day 014 reporter gate | A mandatory `NOT_VERIFIED` was treated as `PASS` | `test_mandatory_not_verified_prevents_go` and `test_imported_evidence_is_not_current` failed with `NO-GO != GO`. Exit 1. The source bytes were restored. |
| Day 018 playing rule | READY alone was treated as playing | `readyWhilePausedIsNotPlaying` and `readyWhileSuppressedIsNotPlaying` failed. 13 tests, 2 failed. The source bytes were restored. |
| Day 019 first frame | The once-per-session guard was removed | `firstFrameIsRecordedOnceAndSetsTtff` and `repeatedFirstFrameCallbacksDoNotAddMilestones` failed. 31 tests, 2 failed. The source bytes were restored. |
| Day 019 rebuffer | Startup buffering was counted as a rebuffer | `startupBufferingWhilePlayIsRequestedIsNotRebuffering` failed. 31 tests, 1 failed. The source bytes were restored. |
| Day 020 empty failure | SDK Failure was mapped to the Empty screen. Simulated | On the emulator, `ins006FailureIsErrorNotEmpty` failed with `condition not met` after 49.129 s. `catalogStateViewIsPresentEvenWhenTheMessageIsWrong` passed. The original 1546 bytes were restored and both tests passed. |

Python's `int` does not wrap the way Kotlin `Long` does. The Git practice fixture's subtraction is not DEF-001 and it is not the Day 009 defect. The practice conflict was resolved by keeping `current >= expiry` because that is the requirement expression.
