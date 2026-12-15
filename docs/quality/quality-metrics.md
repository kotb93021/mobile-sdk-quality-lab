# Quality metrics

Date: 12 December 2026.

Each metric has a source, a formula, and a limit. A missing source is reported as unknown. It is not stored as zero.

## Test execution count

For JUnit XML, executed is the `tests` attribute on `testsuite`. The reporter also counts `testcase` children. If those counts disagree, validity is `inconsistent` and the passed count is left unknown.

For Python `unittest`, executed is `testsRun` on the result object from that process.

These numbers are not added to HTTP requests or HTTP assertions.

## Passed, failed, errored, skipped

JUnit reads `failures`, `errors`, and `skipped`. Passed is calculated only when the attributes match the child elements:

```text
passed = executed - failed - errored - skipped
```

If that value would be negative, passed is unknown and validity is `inconsistent`.

`unittest` uses `len(failures)`, `len(errors)`, and `len(skipped)` from the same result. Passed uses the same subtraction when the run executed at least one test.

Postman CLI summary version 1 provides `executedRequests.executed`, `executedRequests.errors`, `tests.executed`, and `tests.failed`. The reporter stores request errors as failed because the summary has no separate failure field there. Assertion errors and skips are unknown, not zero. Request skips are unknown, not zero.

## Pass rate

When executed is greater than zero and passed is known:

```text
pass rate = passed / executed
```

The rate is not calculated for an inconsistent report, a missing report, or a metric whose passed count is unknown. A pass rate is not a coverage percentage.

## Execution rate

Execution rate would be executed divided by the number of tests selected to run. This lab does not have a separate selected-but-not-started count, except where a loader reports zero executions. Zero executions are `zero_executed`, not a 100 percent pass rate.

## Requirements traceability

A requirement is traced when the matrix names a test and an evidence note. The count of traced rows is not a pass rate. A traced test can still leave a coverage limit in the last column of the matrix.

## Code coverage

No coverage tool has been run. The metric is unavailable. The reporter does not write 0 percent.

## Selected mutation detection

Detection for one experiment is the number of unchanged tests that failed because of that inserted change, divided by the tests that were executed against it. The Day 014 gate mutation executed 16 reporter tests and 2 failed. That is 2 of 16 for that experiment. It is not a mutation score for the SDK, and the four experiments in the defect register are not an exhaustive set.

A compile error or a missing import is not counted as detection.

## Flaky tests

No test has been rerun enough times to classify it as flaky. The metric is not calculated. Repeated green runs are evidence for those runs only.

## Execution duration

- JUnit: the sum of `testsuite` `time` attributes when every included file has a numeric `time`. This is not the Gradle wall clock. On 12 December 2026 the sum was 14.911 seconds and the Gradle invocation took 22 seconds.
- Postman: `durationMs / 1000` from the summary. The same value is attached to the request metric and the assertion metric because the file has one duration. On 12 December 2026 it was 2.723 seconds.
- Database `unittest`: `time.perf_counter` around the runner in the collector process. On 12 December 2026 it was 7.094 seconds.
- Reporter tests: the `unittest` text runner printed 0.024 seconds for 16 tests. That print is the runner's own duration, not a field in the quality report.

## Defect counts

Original findings in `defect-register.md`: 3. Follow-up observations on DEF-003 are not extra originals. Deliberate mutations are not defects.

There is no production defect list, so an escape rate is not calculated.

## What must not be summed

78 JUnit executions, 27 requests, 105 assertions, and 13 database tests describe different events. Their sum is not a test total. The quality report keeps them on separate rows.
