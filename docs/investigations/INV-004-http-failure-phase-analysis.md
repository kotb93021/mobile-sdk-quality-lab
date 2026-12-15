# INV-004: HTTP failure phase analysis

Date: 9 December 2026

This note separates characterization, a simulated defect, and hypotheses. It does not describe a production incident. The parser defect in INV-003 is a different, already corrected defect.

## Prediction recorded before the simulated mutation

The simulated change, not yet applied when this paragraph was written, is to rethrow an `IOException` from `HttpStorySource.loadStories` instead of wrapping it in `StorySourceException`. No other line is intended to change. Tests are not to be edited.

Predicted result:

- A body-read timeout and a header delay both throw `java.net.SocketTimeoutException` from `loadAvailableStories`. JUnit records an error, not an `AssertionError`, because the call throws before the `Failure` assertion. That violates REQ-004.3 and the REQ-005 rule that an `IOException` becomes `StorySourceException`. TC-074, TC-077, TC-078, and TC-034 are the cases expected to show that. Their later assertions are not expected to run.
- TC-075 expects `StorySourceException`. `assertThrows` is expected to fail with `AssertionError` because the thrown type is `SocketTimeoutException`. The cause-preservation assertion is not expected to run. That violates REQ-005.13 for this path, because there is no `StorySourceException` to carry the cause.
- HTTP 504 throws `StorySourceException` inside the `try`, not an `IOException`. TC-076 is expected to stay green. Malformed JSON is the same shape and is expected to stay green. TC-073 is expected to stay green.

This prediction is not a result. The executed section below is the result.

## Where the code branches

`loadStories` builds one GET and calls `Call.execute` once. Inside `response.use`:

1. `response.code != 200` throws `StorySourceException` with no cause. The body is not parsed. HTTP 504 takes this branch.
2. `response.body.string()` reads the body. A timeout or other `IOException` leaves the `use` block and is caught.
3. The catch wraps that `IOException` in `StorySourceException` and keeps the cause.
4. `parseStoryCatalog` then runs. Malformed JSON throws `StorySourceException` caused by `SerializationException`. That is not an `IOException`.

`loadAvailableStories` catches only `StorySourceException` and returns `Failure`. `getAvailableStories` does not catch it.

## Confirmed observations

The first focused run of the new tests exited 0. `HttpStorySourceFailurePhaseTest` at `2026-12-09T11:52:26.008Z` had 5 tests, 0 failures, and 0 errors. Standard output, with no host name copied from the XML, was:

- TC-074 `headersCode=200`
- TC-075 `StorySourceException`, cause `java.net.SocketTimeoutException`, `headersCode=200`
- TC-076 `StorySourceException`, cause `null`, `headersCode=504`
- TC-077 `headersAfterFailure=200`
- TC-078 `headersCode=null`

`HttpStorySourceLiteralTest` at `2026-12-09T11:52:27.778Z` had 1 test and 0 failures. TC-073 passed, so `2000`, `-2000`, `0`, and `-0` were returned as `2000`, `-2000`, `0`, and `0`.

TC-076 was then given a snapshot of the listener after the result call and before the legacy call, so a later 504 cannot be mistaken for the first response. The final suite output is the evidence for that snapshot.

The standard error on that run was the known unmocked `android.util.Log.isLoggable` warning. It is not an assertion failure.

## What is characterization

- A delayed body after HTTP 200 reaches `responseHeadersEnd` with code 200 and still becomes `Failure`, with `SocketTimeoutException` on the legacy method.
- A delayed header line becomes `Failure` without `responseHeadersEnd`.
- The exception class is the same shape for those two timeouts in the wrapped path. The listener, not the class and not the elapsed time, separates them.
- HTTP 504 is a completed status. The legacy exception has no cause.
- A full body of `{` is already `Failure` with `SerializationException` in TC-029 and TC-038. That case was not duplicated.

## Simulated defect

The prediction above was executed after the first green run. The catch rethrew `IOException`. Tests were not edited. The task compiled. Exit 1. XML: 78 executed, 73 passed, 5 failed, 0 errors, 0 skipped.

The prediction was right about which tests would break and which requirement they violate. It was wrong about the XML bucket: the report used `failures`, and `errors` stayed 0. TC-074, TC-077, TC-078, and TC-034 failed because `SocketTimeoutException` left the test before the `Failure` assertion. The observed message text was `timeout`. That text is not the oracle. TC-075 failed with `AssertionError` because `assertThrows` saw `SocketTimeoutException` instead of `StorySourceException`. Its cause assertion did not run. TC-076 stayed green. The original bytes were restored. SHA-256 `84c3e41352647ca45c3e9a2cad6ba083188d3153f78985913f29300b38a648fb` matched, 4558 bytes.

This simulated defect is not the INV-003 parser defect.

## Hypotheses

| Hypothesis | Result |
|---|---|
| Header delay and body delay can be told apart by the exception class alone | Not supported. Both wrapped paths use `SocketTimeoutException` |
| They can be told apart by `responseHeadersEnd` | Supported by TC-074 and TC-078 |
| HTTP 504 is the same as a client timeout | Not supported. TC-076 has a null cause and headers 504 |
| The body-delay fixture never receives headers | Not supported. TC-074 recorded 200 |

## Unresolved

The three timeout repeats do not prove a future run cannot flake. ADR-006 is still open, so a 503 follow-up is not part of this phase split. No device, TLS, or production host was used.

Independent review, 9 December 2026: `PhaseListener` now appends each `responseHeadersEnd` code. A single mutable field could let a later call replace an earlier code. An empty list on the header-delay fixture means that callback did not run for those calls. It is not a classification of every transport failure. TC-077 records two GET requests for the failure and the recovery. That request count is for this sequence. It is not a new rule that every `execute` writes one packet.
