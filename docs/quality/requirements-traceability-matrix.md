# Requirements traceability matrix

Date: 7 December 2026

Current verification status comes from the JVM suite recorded in `docs/verification/day-008-quality-governance.md`. "Executed and passed" means that test's assertions completed in that passing run. A failed run is not listed here as passed. An assertion that JUnit did not reach is not listed as passed.

This matrix links ids. It is not proof of complete behavioral coverage.

| Requirement | Risks | Tests | Level | Expected behavior | Status | Evidence | Coverage limit | Investigation |
|---|---|---|---|---|---|---|---|---|
| REQ-001 | RISK-001 | TC-001, TC-002, TC-003 | JVM unit | False before expiry, true at expiry, true after | Executed and passed | Day 008 suite | One boundary value, `1000` | None |
| REQ-002.1 | RISK-001 | TC-006, TC-007, TC-051 | JVM unit, and HTTP for TC-051 | Expired stories, including the equal instant, are removed | Executed and passed | Day 008 suite | TC-006 has no HTTP. TC-051 is one catalog | None |
| REQ-002.2 | RISK-001 | TC-005, TC-007 | JVM unit | A future expiration is kept | Executed and passed | Day 008 suite | Does not detect an alphabetical reorder | None |
| REQ-002.3 | RISK-001 | TC-008, TC-009 | JVM unit | Null expiry is kept | Executed and passed | Day 008 suite | Null is not a missing JSON field | INV-002 is the simulated missing-field case, which is REQ-005.7 |
| REQ-002.4 | RISK-004 | TC-009, TC-024 | JVM unit, and HTTP source for TC-024 | Included stories keep source order | Executed and passed | Day 008 suite | TC-005 and TC-007 do not detect a sort by id | None |
| REQ-002.5 | RISK-004 | TC-010 | JVM unit | The caller's list is unchanged | Executed and passed | Day 008 suite | One mutable list | None |
| REQ-002.6 | RISK-003 | TC-004 | JVM unit | Empty input returns an empty list | Executed and passed | Day 008 suite | Not an HTTP case | None |
| REQ-003.1 | RISK-003 | TC-011 | JVM unit with a hand-written source | The SDK calls the injected source | Executed and passed | Day 008 suite | Not an HTTP source | None |
| REQ-003.2 | RISK-001 | TC-012 | JVM unit | The result is the available subset | Executed and passed | Day 008 suite | Does not detect a skipped filter when the source already returned that subset | None |
| REQ-003.3 | RISK-003 | TC-013 | JVM unit | An empty source returns an empty list | Executed and passed | Day 008 suite | Empty is not `Failure` | None |
| REQ-003.4 | RISK-001 | TC-014 | JVM unit | The time argument of that call is the filter time | Executed and passed | Day 008 suite | Later assertions in this test are not evidence if an earlier one fails | None |
| REQ-003.5 | RISK-005 | TC-011, TC-014, TC-015 | JVM unit | One `loadStories` entry per request | Executed and passed | Day 008 suite | One method entry is not one physical HTTP request | None. ADR-006 is open |
| REQ-003.6 | None | TC-015 | JVM unit | Two SDK instances use their own sources | Executed and passed | Day 008 suite | Two instances only | None |
| REQ-004.1 | RISK-001, RISK-003 | TC-016 | JVM unit | `Success` contains the filtered stories | Executed and passed | Day 008 suite | One fixture | None |
| REQ-004.2 | RISK-003 | TC-017, TC-025, TC-051 | JVM unit and HTTP | Empty available content is `Success` with an empty list | Executed and passed | Day 008 suite | TC-017 does not detect a failure mapped to empty `Success` | INV-001, simulated |
| REQ-004.3 | RISK-003, RISK-006 | TC-018, TC-020 | JVM unit | `StorySourceException` becomes `Failure` | Executed and passed | Day 008 suite | `Failure` has no diagnostics | INV-001, simulated |
| REQ-004.4 | RISK-003 | TC-019 | JVM unit | Any other exception propagates | Executed and passed | Day 008 suite | One unexpected type, `IllegalStateException` | None |
| REQ-004.5 | RISK-003 | TC-016, TC-017, TC-020, TC-021 | JVM unit | One attempt per request, including a throw | Executed and passed | Day 008 suite | The attempt assertion is not reached if an earlier result assertion fails | INV-001, simulated |
| REQ-004.6 | RISK-003 | TC-021, TC-035, TC-053 | JVM unit and HTTP | A later request can succeed | Executed and passed | Day 008 suite | TC-035 is HTTP 500. TC-053 is invalid JSON. They are different failures | None |
| REQ-004.7 | RISK-006 | TC-022, TC-038 | JVM unit and HTTP | `getAvailableStories` propagates `StorySourceException` | Executed and passed | Day 008 suite | The result method still hides the cause | None |
| REQ-005.1 | RISK-005 | TC-023, TC-054 | HTTP, MockWebServer | `GET`, and for TC-023 `Accept: application/json`. TC-054 keeps path and query | Executed and passed | Day 008 suite | Only TC-023 checks `Accept`. TC-023's single request is that HTTP 200 fixture only | None |
| REQ-005.2 | RISK-002, RISK-005 | TC-026, TC-027, TC-028 | HTTP | 204, 401, and 500 are `Failure` | Executed and passed | Day 008 suite | Not every status code. Not the 503 follow-up | None |
| REQ-005.3 | RISK-005 | TC-037 | HTTP | A redirect is not followed | Executed and passed | Day 008 suite | The path assertion is not reached when the result assertion fails first | None |
| REQ-005.4 | RISK-005 | TC-028, TC-035 | HTTP | The application does not retry after 500 | Executed and passed for that rule | Day 008 suite | Does not prove one physical request. The 503 probe is not this status | ADR-006, open |
| REQ-005.5 | RISK-009 | TC-034 | HTTP with a short test client | Timeout becomes `Failure` caused by `SocketTimeoutException` | Executed and passed | Day 008 suite | Does not assert the production 5/10 second values or the message text | None |
| REQ-005.6 | RISK-008 | TC-049, TC-050 | HTTP constructor | A bad or credentialed endpoint throws before a request | Executed and passed | Day 008 suite | The fixture password is a test literal, not a real secret | None |
| REQ-005.7 | RISK-002 | TC-030 through TC-033, TC-039 through TC-048, TC-052 | HTTP | The schema rules, including RFC 8259 integers and all-or-nothing catalogs | Executed and passed | Day 008 suite, after the 5 December parser correction | Duplicate keys, blank ids, and payload size are out of scope | INV-003, actual training-project defect. INV-002 is a different, simulated missing-field defect |
| REQ-005.8 | RISK-001, RISK-004 | TC-024, TC-048 | HTTP source, not the SDK filter | Order and raw `Long` values are preserved | Executed and passed | Day 008 suite | Two Long boundaries, not every integer | None |
| REQ-005.9 | RISK-003 | TC-025 | HTTP | An empty array is `Success` with an empty list | Executed and passed | Day 008 suite | Not the same as TC-051 | None |
| REQ-005.10 | RISK-002 | TC-029, TC-053 | HTTP | Malformed JSON is `Failure` | Executed and passed | Day 008 suite | `{` is the malformed fixture | None |
| REQ-005.11 | RISK-002 | TC-036 | HTTP | Unknown fields are ignored | Executed and passed | Day 008 suite | One extra root field and one extra story field | None |
| REQ-005.12 | RISK-003 | TC-035, TC-053 | HTTP | The same SDK instance loads again | Executed and passed | Day 008 suite | Two scripted responses, not a cache test | None |
| REQ-005.13 | RISK-006 | TC-038, TC-045 | HTTP | A cause is kept when one exists | Executed and passed | Day 008 suite | In the partial-catalog mutation, TC-045 stopped at its first assertion. The cause assertion was not reached in that failed run. The passing suite did reach it | INV-003 for the integer cause path only in the sense that out-of-range `toLong` still keeps `NumberFormatException` |

## Status values not used as a pass

| Status | Where it applies |
|---|---|
| Failed | The 5 December parser run: TC-046 and TC-047 failed before the correction. The 7 December mutation run: 11 tests failed, then the source was restored. Those runs are not the current status |
| Not reached | Later assertions in a test whose first assertion already failed. Examples: TC-037's path check during the redirect mutation, and TC-045's second and third assertions during the partial-catalog mutation |
| Not tested | Device networking, TLS, production APIs, duplicate JSON keys, blank ids, payload size, and a Linux CI checkout |
| Out of scope | Authentication, caching, an application retry policy, and diagnostics on `Failure` |

## Tests and the decision table

D1 is TC-034. D2 is TC-026 through TC-028. D3 is the schema failures, including TC-052. D4 is the filtered successes. D5 is TC-025 and TC-051. D6 is not mapped to a passing test.

## Amendment, 9 December 2026

These rows do not replace the Day 008 or Day 009 rows.

| Requirement | Risks | Tests | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-005.7 | RISK-002 | TC-073, plus TC-046, TC-047, TC-048, TC-045 | HTTP source | `2000`, `-2000`, `0`, and `-0` are kept, and `-0` becomes `0`. Leading `+` and leading `0` stay `Failure`. The `Long` ends stay valid. Out-of-range integers stay `Failure` | Executed and passed on the Day 010 suite for the current parser | Day 010 verification | The incorrect `Success(2000)` values for `+2000` and `02000` are historical, from 5 December 2026, not a new execution of the old parser |
| REQ-004.3, REQ-005.5 | RISK-009 | TC-074, TC-078 | HTTP with a short test client and an OkHttp listener | A delayed body after HTTP 200 is `Failure` after `responseHeadersEnd(200)`. A delayed header line is `Failure` and that callback did not run | Executed and passed | Day 010 verification | The listener is the phase evidence for these two fixtures. An empty callback list is not every transport failure. Elapsed time is not. The exception message is not |
| REQ-005.13 | RISK-006 | TC-075 | HTTP, legacy method | `StorySourceException` keeps `SocketTimeoutException` after HTTP 200 headers | Executed and passed | Day 010 verification | One body-delay fixture |
| REQ-005.2 | RISK-005 | TC-076 | HTTP | HTTP 504 is `Failure`. The legacy exception has no cause. The result call recorded headers 504 | Executed and passed | Day 010 verification | One status. Not every 5xx code |
| REQ-005.12, REQ-004.6 | RISK-003 | TC-077 | HTTP | The same SDK instance returns the fresh story after a body-read `Failure`, and the server recorded two GETs | Executed and passed | Day 010 verification | One recovery pair. Two recorded requests here are not a universal one-packet rule |

## Amendment, 8 December 2026

The rows above remain the Day 008 matrix. These later tests do not replace that record, and they do not lower a residual risk score.

| Requirement | Risks | Tests | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-001 | RISK-001 | TC-055 through TC-062 | JVM unit, parameterized | Signed `Long` equality and the two orderings at the extreme values, plus the adjacent representable values | Executed and passed after restoration | Day 009 suite | Not every `Long`. TC-001 through TC-003 remain the `1000` examples |
| REQ-002 | RISK-001 | TC-063, TC-064 | JVM unit | Advancing time does not restore a missing story. Filtering twice at the same time keeps the same list | Executed and passed | Day 009 suite | Fixed catalogs, not a random generator. The extra id check does not detect a duplicate id. TC-009 already checks unsorted order, so no new order fixture was added |
| REQ-005.1, REQ-005.7, REQ-005.8, REQ-002 | RISK-001, RISK-002 | TC-065 through TC-070, TC-071 | HTTP integration for TC-065 through TC-070. TC-071 does not open a socket | Six pairwise catalog rows, and a check that those rows cover 16 value pairs | Executed and passed | Day 009 suite | Six rows, not the 12-row Cartesian product |
| REQ-004.6, REQ-005.2, REQ-005.12 | RISK-003 | TC-072 | HTTP integration | Success A, then HTTP 500 `Failure`, then Success B, three recorded requests | Executed and passed | Day 009 suite | One sequence. The SDK is not a video-player state machine |

## Training API persistence, 9 December 2026

These rows are the local story catalog. They are not Android SDK requirements, and they do not replace the rows above.

| Contract behavior | Risks | Tests | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| Fresh catalog seed and explicit order | RISK-014 | DB-001 | SQLite, second connection | `story-001` then `story-002`, expiration `5000` then NULL | Executed and passed | Day 012 database verification | One seed. Order uses the `position` column |
| Create is committed | RISK-014 | DB-002, API-005, API-006 | HTTP then a new SQLite connection | The new row is `story-created` / `9000` | Executed and passed | Day 012 | The HTTP body and the SQL row are checked separately |
| Update is committed | RISK-014 | DB-003, API-008, API-009 | HTTP then a new SQLite connection | The stored expiration becomes `12000` | Executed and passed | Day 012 | API-008 checks the response. DB-003 and API-009 check what was stored |
| Delete is committed | RISK-014 | DB-004, API-010, API-011 | HTTP then SQL | The row is gone and the body is empty | Executed and passed | Day 012 | One id |
| Rejected writes do not change rows | RISK-014 | DB-005, DB-006, DB-007 | HTTP then SQL | Duplicate, boolean, and reader POST leave the previous rows | Executed and passed | Day 012 | Not every 400 variant |
| NULL expiration | RISK-014 | DB-008 | HTTP then SQL | The column is SQL NULL | Executed and passed | Day 012 | One story |
| Restart keeps the file | RISK-014 | DB-009 | Same process. The server thread is stopped and a new `StoryRepository` opens the same file | Created, updated, and deleted rows survive. The deleted seed is not inserted again | Executed and passed | Day 012 | One file. Not a new operating-system process and not a crash during `COMMIT` |
| Unique id and bound parameters | RISK-014 | DB-010, DB-011 | Repository and HTTP | A duplicate id is rejected. `story-it's-100%` is stored with a `?` parameter | Executed and passed | Day 012 | The punctuation id is one example |
| Rollback | RISK-014 | DB-012 | Direct SQL transaction | An inserted row that is rolled back is invisible to the next connection | Executed and passed | Day 012 | One educational transaction, not a multi-story product feature |
| Unrelated file | RISK-014 | DB-013 | SQLite open | A database without the catalog marker is refused. Its bytes and its `notes` row stay unchanged | Executed and passed | Day 012 | Does not scan the disk for other files |

## Day 014 evidence note

The Day 014 report reran the existing suites. It did not add product tests and it does not replace the rows above.

| Area | Evidence | Result on 12 December 2026 | Limit |
|---|---|---|---|
| SDK rows in this matrix | Full `testDebugUnitTest` XML, execution `day014-20261211T234305Z` | 78 executed, 0 failures, 0 errors, 0 skipped, exit 0 | JVM only. No coverage percentage |

## Day 015 host screen

These rows are the debug host activity. They do not replace the JVM rows and they are not instrumented tests.

| Requirement | Risks | Check | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-006.3, REQ-006.4 | RISK-007, RISK-008 | AND-001 | Emulator diagnostic | `isExpired(999, 1000)` is false and the screen shows PASS | Displayed PASS on API 37 | Day 015 hierarchy and Logcat | One emulator. Not API 24. Not a physical device |
| REQ-006.4 | RISK-007 | AND-002 | Emulator diagnostic | `isExpired(1000, 1000)` is true and the screen shows PASS | Displayed PASS on API 37 | Day 015 hierarchy and Logcat | Same limit |
| REQ-006.4 | RISK-007 | AND-003 | Emulator diagnostic | `isExpired(1001, 1000)` is true and the screen shows PASS | Displayed PASS on API 37 | Day 015 hierarchy and Logcat | Same limit |
| Training API rows | Postman CLI summary for CLI run `75790618-b21a-444e-ad1e-4dd8caefaeed` | 27 requests and 105 assertions, 0 failed, exit 0 | Loopback collection. Not a device |
| Database rows | `unittest` result inside the reporter collection | 13 executed, 13 passed, exit 0 | Same limits as the DB rows above |

## Day 016 catalog host

These rows are the debug host. They do not replace the JVM SDK rows. The device column is a hierarchy check, not an instrumented test.

| Requirement | Risks | Check | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-007.2 | RISK-015 | App mapping test | JVM | Success keeps `story-active` 5000 then `story-open` null | Passed, 12 December 2026 | `:app:testDebugUnitTest` | Not a device |
| REQ-007.1 | RISK-003, RISK-015 | App mapping test | JVM | Empty success is Empty. Failure is Error | Passed after the simulated mapper was restored | Same suite | Failure has no public code |
| REQ-007.3 | RISK-015 | Gate test | JVM | A second acquire fails until release | Passed | Same suite | Not a thread test |
| REQ-007.4 | RISK-007 | Authorization test | JVM | Header only for GET to the same scheme, host, port, and path. Training target token is the reader token | Passed on the corrected test | `:app:testDebugUnitTest` | Not a packet capture |
| REQ-007.1 | RISK-007 | AND-004 | Emulator hierarchy | Idle and evaluation timestamp 1000 | Displayed | `verify_catalog.py` | One API 37 emulator |
| REQ-007.2 | RISK-007, RISK-004 | AND-006 | Emulator plus training API | Content rows `story-active` 5000 and `story-open` null | Displayed. Raw GET listed four stories | Server log and hierarchy | One catalog |
| REQ-007.1 | RISK-003 | AND-007, AND-008 | Emulator plus training API | Empty for no rows and for only expired rows | Displayed | Hierarchy | Two catalogs |
| REQ-007.1 | RISK-015 | AND-009, AND-010, AND-011 | Emulator | Error for 401, closed port, and malformed body | Displayed on the full script run | Hierarchy. 401 is in the server log | UI does not name the cause |
| REQ-007.3 | RISK-007 | AND-012, AND-014 | Emulator plus training API | Reload shows the fresh filtered rows | Displayed, including 8000 after PATCH | Hierarchy | One update |
| REQ-007.3 | RISK-005 | AND-005, AND-013 | Emulator plus delay fixture | Loading, then one delayed row. One start log for two taps | Repeated on the reader-token APK. Loading was seen in the hierarchy. The second tap hit a disabled button, so skipped-log count was 0. The gate itself is the JVM test | `verify_catalog.py` at 2026-12-12T20:24:56Z | Disabled button is not `tryAcquire`. Not a proof of one physical packet |

The device rows above were repeated on the reader-token debug APK during acceptance. The server log showed `GET /v1/stories 200` for authorized reads and `GET /v1/stories 401` for the unrecognized token. The log does not contain the token. AND-013 does not call `CatalogLoadGate` directly.

## Day 017 lifecycle

JVM rows do not prove an activity was recreated. Device rows are one API 37 emulator.

| Requirement | Risks | Check | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-008 generation | RISK-016 | Coordinator tests | JVM | Older success, older failure, and a result after cancel are rejected | Passed after the generation check was restored. The mutated check accepted the old result | `:app:testDebugUnitTest` | Not a device |
| REQ-008 cancel scope | RISK-016 | OwnedCall test | JVM | One cancelled call does not stop another client's 200 | Passed | Same suite | Not the training server |
| REQ-008 rotation | RISK-007 | AND-015 | Emulator | Same rows and operation, new activity, same owner, one load start | Displayed. Activities `133886928` then `188552705`, owner `185143538`, operation 1, pid `8533` | `verify_lifecycle.py` | One rotation |
| REQ-008 in-flight rotation | RISK-016 | AND-016 | Emulator | Same operation after a new activity | Loading was seen. After rotation the state was already Content and operation stayed 1. One start log | Hierarchy and Logcat | The delay elapsed during the rotation dumps |
| REQ-008 background | RISK-007 | AND-017 | Emulator | Same pid and operation | Pid stayed `8938`. Operation stayed 1. One start | Logcat and hierarchy | The delayed body had arrived by the return dump |
| REQ-008 no duplicate | RISK-016 | AND-018 | Emulator | Several activity ids, one load | Four activity ids and one start. Operation stayed 1 | Logcat | Not a leak proof |
| REQ-008 target change | RISK-016 | AND-019 | Emulator | Idle, old row absent, result dropped | A first script pass missed the dropdown. A follow-up opened it during Loading. State became Idle and stayed Idle. Log: target changed to unauthorized, result dropped generation 1 | Logcat `22:51:53` | The server still logged the GET |
| REQ-008 cancel | RISK-016 | AND-020 | Emulator | Idle and no delayed row | Idle, operation none, rows empty after the wait | Hierarchy | No `FIXTURE_CLIENT_CLOSED` line |
| REQ-008 finish | RISK-016 | AND-021 | Emulator | Owner closed, next launch Idle | `catalog owner closed` count 1. Relaunch Idle. Pid was still `9611` immediately after Back | Logcat | Process can outlive the finished activity |
| REQ-008 process death | RISK-007, RISK-016 | AND-022 | Emulator | New pid, requested true, fresh rows | Old pid `9792` gone. Start said the current task was brought to the front. New pid `9908`. `requested=true`. Rows showed 8000 | `am kill`, not force-stop | One task restore |
| REQ-008 cold start | RISK-007 | AND-023 | Emulator | Idle and requested false | Idle, operation none, `requested=false` after force-stop | Logcat | Not a process-death proof |
| REQ-008 recovery | RISK-015 | AND-024 | Emulator | Error, then filtered Content | Error, then `story-active` 5000 and `story-open` null | Hierarchy | One recovery |

A later acceptance run held the fixture response. AND-016 stayed Loading across a new activity id. AND-019 and AND-020 recorded `callCanceled=true` and a dropped result. The fixture did not print `FIXTURE_CLIENT_CLOSED`. AND-021 closed the owner while pid `13417` remained. AND-022 used `am kill`, a new pid, and rows at 8000. Those rows are in `docs/verification/day-017-lifecycle.md`. The table above is the first run.

## Day 018 playback

JVM rows do not prove a frame was decoded. Device rows are one API 37 emulator. `verify_playback.py` is not an instrumented test.

| Requirement | Risks | Check | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-009 playing rule | RISK-017 | Diagnostic tests | JVM | Paused READY and suppressed READY are not playing | Passed after the rule was restored. The mutation failed those two tests | `:sdk-media:testDebugUnitTest`, 13 executions | Not a decoder |
| REQ-009 generation | RISK-017 | Session tests | JVM | Release rejects the old generation and a second release is the same | Passed | Same suite | Not a device player |
| REQ-009 prepare | RISK-007 | VID-001 | Emulator | READY, 12000 ms, playing false, position 0, error none | Displayed | Hierarchy | One file |
| REQ-009 play | RISK-007 | VID-002 | Emulator | Live sample `playing=true`, `engine=true`, `firstFrame=true`. After pause, first frame yes and position 985 ms | Displayed. Screenshot shows the color pattern and clock `00:00:00.267` while the text still said 0 ms | Log and hierarchy. Screenshot `day-018-vid-002-playing.png` | The first log sample was position 0. The paused hierarchy is the advancement |
| REQ-009 pause | RISK-017 | VID-003 | Emulator | Position stayed 985 ms. Engine playing false | Displayed | Two hierarchy reads | 400 ms window |
| REQ-009 resume | RISK-007 | VID-004 | Emulator | Position moved from 985 ms to 1531 ms | Displayed | Log sample at 1242 ms, then hierarchy | One resume |
| REQ-009 seek | RISK-007 | VID-005 | Emulator | Position 2000 ms | Displayed | Hierarchy | Exact, inside the 750 ms window |
| REQ-009 end | RISK-017 | VID-006 | Emulator | ENDED, both playing flags false, log position 12060 | Displayed | Log and hierarchy | One file |
| REQ-009 error | RISK-017 | VID-007 | Emulator | `ERROR_CODE_PARSING_CONTAINER_UNSUPPORTED`, state IDLE, not ordinary idle | Displayed | Hierarchy and `day-018-vid-007-error.png` | One broken file |
| REQ-009 recovery | RISK-017 | VID-008 | Emulator | Error none, READY, duration 12000 ms | Displayed | Hierarchy | One recovery |
| REQ-009 rotation | RISK-007, RISK-017 | VID-009 | Emulator | New activity, new player, position 2000, playing false | Activities `220683640` then `135073647`. Players `220961974` then `247345413` | Logcat and hierarchy | One rotation |
| REQ-009 background | RISK-017 | VID-010 | Emulator | Released player, new player, position 2000, paused | Release count 2 then 3. New player `115454060`. Task brought to the front | Logcat | Not process death |
| REQ-009 close | RISK-017 | VID-011 | Emulator | Player released, pid still `16487` | Release count 4. Pid unchanged | Logcat | Process can outlive the screen |
| REQ-009 listeners | RISK-017 | VID-012 | Emulator | One added and one removed, counts equal at 5 | Log counts | Logcat | Not a leak proof |

## Day 019 playback quality

JVM rows do not prove decoding. Device rows are one API 37 emulator. `verify_network_playback.py` is not an instrumented test.

| Requirement | Risks | Check | Level | Expected behavior | Status | Evidence | Coverage limit |
|---|---|---|---|---|---|---|---|
| REQ-010 first frame once | RISK-018 | Analytics tests | JVM | Repeated first-frame snapshots record one event | Passed after the guard was restored. The mutation failed two tests | 31 playback executions | Not a decoder |
| REQ-010 startup buffering | RISK-018 | Analytics tests | JVM | Buffering before play is not a rebuffer | Passed after `hasPlayed` was restored. The mutation failed one test | Same suite | Not a device stall |
| REQ-010 retry | RISK-018 | Policy tests | JVM | Two unavailable retries, then exhaustion. 404 is not retried | Passed | Same suite | Delays were not timed on the device |
| REQ-010 fixture | RISK-007 | Fixture tests | Python | Bytes and range headers match the generated file | 9 tests OK | `test_media_fixture.py` | One synthetic file |
| REQ-010 network play | RISK-007 | VID-013 | Emulator | Playing, first frame, advancing position | Log samples and a visible pattern at 9 ms. TTFF 1308 ms | Screenshot `day-019-vid-013-playing.png` | One emulator |
| REQ-010 delay | RISK-007 | VID-014 | Emulator | Ready after the server delay | TTFF 2162 ms | Hierarchy | One delay |
| REQ-010 range | RISK-007 | VID-015 | Emulator | A byte range returns 206 | `bytes=236085-` and `bytes=1289934-` | Server log | Not every range form on the device |
| REQ-010 seek | RISK-007 | VID-016 | Emulator | Position near 2000 ms | 2000 ms, playing false | Hierarchy | 750 ms window |
| REQ-010 rebuffer | RISK-018 | VID-017 | Emulator | A stall after playback started | `REBUFFER_STARTED` after 7761 ms | Log | One gated file |
| REQ-010 resume after stall | RISK-018 | VID-018 | Emulator | Position advances after the stall | Log shows 8291 ms after `REBUFFER_ENDED`. Script printed NOT_VERIFIED | Log, not the hierarchy assertion | The dump missed the view |
| REQ-010 503 | RISK-018 | VID-019 | Emulator | Two 503 responses, then the file | Attempts 1 and 2 were 503. Attempt 3 was 200. Screen READY | Server log | Later range reads are not retries |
| REQ-010 404 | RISK-018 | VID-020 | Emulator | One terminal error | One 404. `ERROR_CODE_IO_BAD_HTTP_STATUS` | Server log and hierarchy | One request |
| REQ-010 invalid | RISK-018 | VID-021 | Emulator | Parse error, not playing | `ERROR_CODE_PARSING_CONTAINER_UNSUPPORTED` | Hierarchy | One text body |
| REQ-010 recover | RISK-018 | VID-022 | Emulator | Valid file clears the error | READY, error none, 12000 ms | Hierarchy | One recovery |
| REQ-010 release while loading | RISK-018 | VID-023 | Emulator | Player released, process remains | Release count 3 then 4. Pid `4591`. No client-closed line | Log | Server stop was not observed |
| REQ-010 session | RISK-018 | VID-024, VID-025 | Emulator | One first frame. Rotation keeps the session | One `FIRST_FRAME`. Same session. New player `6190650` | Log and hierarchy | One rotation |
| REQ-010 process | RISK-007 | VID-026 | Emulator | New pid, new session, paused position | Pid `4069` then `4591`. `mode=recreated`. Position 2000 ms | `am kill`, not force-stop | First sample was BUFFERING |
| REQ-010 privacy | RISK-018 | VID-027 | Emulator | No credential on media requests | 29 privacy lines, authorization absent, token absent | Server log | Does not cover Media3's own logs |
| REQ-011 initial screen | RISK-007 | INS-001 | Instrumented | Idle, smoke not run, debug, exact application line | Passed on three suite runs | Connected XML | One API 37 emulator |
| REQ-011 smoke | RISK-007 | INS-002, INS-003 | Instrumented | Three PASS lines, AND-001 once on the second press | Passed on three suite runs | Connected XML | One API 37 emulator |
| REQ-011 training catalog | RISK-015 | INS-004 | Instrumented HTTP | story-001 then story-002, timestamp 1000 | Passed on three suite runs | Connected XML | Needs a new training database |
| REQ-011 empty | RISK-015 | INS-005 | Instrumented, injected | Empty message, not Error | Passed. Not HTTP | Connected XML | Injected state |
| REQ-011 failure | RISK-019 | INS-006 | Instrumented HTTP | Error sentence, no story row | Passed after restore. Failed during the simulated Empty mapping | Connected XML | Presence-only check stayed green during that simulation |
| REQ-011 recovery and cancel | RISK-016 | INS-007, INS-009, INS-010 | Instrumented, injected | Fresh rows, one operation, no late rows | Passed. Not HTTP | Connected XML | Not process death |
| REQ-011 retained rows | RISK-016 | INS-008 | Instrumented, injected | Same rows after ActivityScenario.recreate | Passed. Not HTTP | Connected XML | Not process death |
| REQ-011 prepare and play | RISK-017 | INS-011, INS-012 | Instrumented Media3 | READY paused at 12000 ms, then play and pause | Passed on three suite runs | Connected XML | Not an Espresso idle wait |
| REQ-011 seek and recreate | RISK-017 | INS-013, INS-014 | Instrumented Media3 | Seek within 750 ms. New player, paused position | Passed. Activity.recreate | Connected XML | Not process death |
| REQ-011 broken then valid | RISK-017 | INS-015 | Instrumented Media3 | PARSING, then error none and 12000 ms | Failed once on a 3 s click bound, then passed on three suite runs | Connected XML | The first failure is kept |
| REQ-012 native journeys | RISK-021 | MOB-001..006 | UI Automator | Smoke, catalog order, playback progress, Home restore, Back, failure recovery | Pass A 6/0. Pass B and C each 1 MOB-005 failure | Day 021 verification | Not flake-free. Not process death |
| REQ-012 Flutter bridge | RISK-008 | FLT-001..006, large Long | Flutter integration on emulator | Real `isExpired` via MethodChannel | 7 passed; mutation negated Boolean failed 5 tests then restored | Day 021 verification | Android only. Not iOS. Not video |
| REQ-013 discovery and markers | RISK-022 | Pytest collect + markers | Pytest | `automation/tests` only; strict markers | 43 collected and passed | Day 022 verification | Collect-only is not acceptance |
| REQ-013 config validation | RISK-022 | `test_config.py` | Pytest unit | Loopback only; timeout bounds; required fields | Passed; timeout mutation failed 5 cases then restored | Day 022 verification | Tokens not logged |
| REQ-013 fixtures and isolation | RISK-014 | repository + service fixtures | Pytest | Temp DB and owned CatalogServer | Passed including cleanup subprocess | Day 022 verification | Manual `data/catalog.sqlite` untouched |
| REQ-013 evidence | RISK-022 | `collect_pytest_junit` | Pytest + reporter | Valid current JUnit for `python-pytest` | 51 then 90 framework runs; zero/missing/inconsistent rejected | Day 022/023 verification | Not kotlin aggregate |
| REQ-014 API auth contract | RISK-014 | `test_api_contract.py` | Pytest integration | Reader/editor/missing/invalid matrix; invalid bodies leave SQL unchanged | Included in 90 passed | Day 023 verification | Synthetic tokens only |
| REQ-014 HTTP-to-SQL CRUD | RISK-014 | `test_crud_sql.py` | Pytest integration | Create/patch/delete verified with independent SQLite | Passed; persistence mutation failed 3 SQL assertions | Day 023 case study | Status-only would miss rollback mutation |
| REQ-014 integrity | RISK-014 | `test_data_integrity.py` | Pytest | Unique id, null expiry, non-idempotent repeat → 409 | Passed | Day 023 verification | No idempotency-key feature |
| REQ-015 dashboard e2e | RISK-023 | WEB-001..016 | Playwright Chromium | Same-origin UI; HTTP+SQL for writes; labeled fault-injection; WEB-016 stale-load guard | Stage A: 106 Pytest / 16 e2e; hosted Chromium 16/0 on `0f44f89…` then WEB-016 added | Day 024/025 Stage A; hosted 49662620543; closeout WEB-016 | Chromium only |
| REQ-016 CI gate | RISK-024 | `test_ci_gate.py`, local pipeline; hosted `quality.yml` | Local + hosted | Missing/zero/fail evidence → NO-GO; refuse non-empty exec dir reuse; hosted jobs scoped | Gate unit 9 passed; day026-a baseline GO / mutation NO-GO / restore GO; hosted success run 49662620543 | Day 025 + Day 026 Stage A; public hosted | Device/Flutter/claim-evaluator not hosted |
| REQ-017 AI-native QE | process | `test_evaluator.py`, AGENTS.md, P01–P12, WF-01..07 | Synthetic + docs + **local** CI suite | Deterministic claim checks; human review flags; no LLM API | Evaluator 11 in `final-accept-ci-1`; Day 026 accepted `8ff48565…` | Final engineering acceptance | Semantic NL not auto-proven; not a hosted Actions job |
| REQ-011/012 device pause/Home | RISK-021 residual | DeviceNavigator HOME shell; INS-012 progress wait | Emulator API 37 | HOME delivery + pause progress race harness fixes | First fail retained; after fix 22/0 instrumented + 6/0 mobile | Final acceptance device logs | Not flake-proof; one emulator |
