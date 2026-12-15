# Quality Evidence Reporter v0.1

A small Python 3 standard-library tool that turns runner output into one JSON report and one Markdown report. It recommends. It does not approve a release.

## Run the tests

From this directory:

```text
python -m unittest test_reporter.py
```

The tests use synthetic fixtures. On the restored source they ran 16 tests in 0.024 seconds with exit 0. Do not treat that count as the SDK suite.

## Collect a baseline

`collect_execution` reads a directory of `TEST-*.xml` files, one Postman CLI summary YAML, and `test_database.py`. It writes `out/<execution-id>/quality-report.json` and `quality-report.md`. The `out/` directory is gitignored.

The Day 014 collection id is `day014-20261211T234305Z`. Its counts are 78 JUnit executions, 27 requests, 105 assertions, and 13 database tests. Those numbers are read from the sources. They are not constants in the reporter.

## Limits

- The Postman adapter understands the CLI summary kind that this environment wrote. It is not a general Postman JSON importer. A summary that records a git commit is current only when that commit string matches the requested baseline. A dirty tree is reported as a limitation. This compare is not a signature.
- Request and assertion rows share `durationMs`.
- JUnit `time` values are summed. That sum is not the Gradle wall clock.
- Unknown counts stay null.
- Publication review and device readiness stay `NOT_VERIFIED`.
- No third-party package is required.
