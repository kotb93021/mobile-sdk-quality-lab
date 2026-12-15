"""Tests for the quality evidence reporter. Fixtures are synthetic."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import reporter


ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "fixtures"


def write_junit(directory: Path, name: str, body: str) -> Path:
    path = directory / name
    path.write_text(body, encoding="utf-8")
    return path


PASSING = """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="synthetic.PassingSuite" tests="2" skipped="0" failures="0" errors="0" timestamp="2000-01-01T00:00:00Z" hostname="synthetic-host" time="0.01">
  <testcase name="alpha" classname="synthetic.PassingSuite"/>
  <testcase name="beta" classname="synthetic.PassingSuite"/>
</testsuite>
"""


class ReporterTests(unittest.TestCase):
    def test_valid_passing_junit_ignores_hostname(self) -> None:
        evidence = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id="exec-1",
            exit_code=0,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_VALID, evidence.validity)
        self.assertEqual(2, evidence.executed)
        self.assertEqual(2, evidence.passed)
        self.assertEqual(0, evidence.failed)
        self.assertEqual(0, evidence.errored)
        self.assertEqual(0, evidence.skipped)
        self.assertTrue(evidence.current)
        rendered = reporter.render_markdown(
            reporter.build_report(
                baseline_commit="abc",
                execution_id="exec-1",
                records=[evidence],
                gates=[],
                limitations=[],
            )
        )
        self.assertNotIn("synthetic-host", rendered)

    def test_failed_and_errored_cases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_junit(
                Path(directory),
                "failed.xml",
                """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="synthetic.FailedSuite" tests="2" skipped="0" failures="1" errors="1" timestamp="2000-01-01T00:00:00Z" time="0.1">
  <testcase name="bad"><failure message="no">expected</failure></testcase>
  <testcase name="boom"><error message="no">trace</error></testcase>
</testsuite>
""",
            )
            evidence = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=1, current=True)
        self.assertEqual(1, evidence.failed)
        self.assertEqual(1, evidence.errored)
        self.assertEqual(0, evidence.passed)
        self.assertEqual(reporter.VALIDITY_NONZERO_EXIT, evidence.validity)

    def test_skipped_cases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_junit(
                Path(directory),
                "skipped.xml",
                """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="synthetic.SkippedSuite" tests="2" skipped="1" failures="0" errors="0" timestamp="2000-01-01T00:00:00Z" time="0.1">
  <testcase name="kept"/>
  <testcase name="later"><skipped/></testcase>
</testsuite>
""",
            )
            evidence = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertEqual(1, evidence.skipped)
        self.assertEqual(1, evidence.passed)
        self.assertEqual(reporter.VALIDITY_VALID, evidence.validity)

    def test_missing_report(self) -> None:
        evidence = reporter.parse_junit_report(
            Path("fixtures/does-not-exist.xml"),
            execution_id="exec-1",
            exit_code=0,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_MISSING, evidence.validity)
        self.assertIsNone(evidence.executed)

    def test_malformed_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_junit(Path(directory), "bad.xml", "<testsuite>")
            evidence = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertEqual(reporter.VALIDITY_MALFORMED, evidence.validity)
        self.assertIsNone(evidence.executed)

    def test_inconsistent_counts(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_junit(
                Path(directory),
                "odd.xml",
                """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="synthetic.OddSuite" tests="2" skipped="0" failures="0" errors="0" timestamp="2000-01-01T00:00:00Z" time="0.1">
  <testcase name="only"/>
</testsuite>
""",
            )
            evidence = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertEqual(reporter.VALIDITY_INCONSISTENT, evidence.validity)
        self.assertIsNone(evidence.passed)

    def test_zero_executions(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_junit(
                Path(directory),
                "empty.xml",
                """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="synthetic.EmptySuite" tests="0" skipped="0" failures="0" errors="0" timestamp="2000-01-01T00:00:00Z" time="0.0">
</testsuite>
""",
            )
            evidence = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertEqual(reporter.VALIDITY_ZERO, evidence.validity)
        self.assertEqual(0, evidence.executed)

    def test_duplicate_report_path(self) -> None:
        records = reporter.parse_junit_paths(
            [FIXTURES / "synthetic-junit-pass.xml", FIXTURES / "synthetic-junit-pass.xml"],
            execution_id="exec-1",
            exit_code=0,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_DUPLICATE, records[1].validity)

    def test_imported_evidence_is_not_current(self) -> None:
        evidence = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id="older-run",
            exit_code=0,
            current=False,
        )
        self.assertFalse(evidence.current)
        decision = reporter.evaluate_scope(
            "local_implementation",
            [evidence],
            human_approval=True,
            open_risk_ids=[],
            accepted_risk_ids=[],
            suite_map={"kotlin_junit": "synthetic.PassingSuite", "database_unittest": "database-unittest"},
        )
        self.assertEqual("NO-GO", decision.recommendation)
        self.assertEqual(reporter.STATE_NOT_VERIFIED, decision.states["kotlin_junit"])

    def test_nonzero_exit_despite_passing_report(self) -> None:
        evidence = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id="exec-1",
            exit_code=1,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_NONZERO_EXIT, evidence.validity)
        self.assertEqual(2, evidence.passed)

    def test_unknown_exit_code(self) -> None:
        evidence = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id="exec-1",
            exit_code=None,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_UNKNOWN_EXIT, evidence.validity)
        self.assertIsNone(evidence.exit_code)

    def test_missing_execution_identity(self) -> None:
        evidence = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id=None,
            exit_code=0,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_NO_IDENTITY, evidence.validity)
        self.assertFalse(evidence.current)

    def test_requests_and_assertions_stay_separate(self) -> None:
        records = reporter.parse_postman_summary(
            FIXTURES / "synthetic-postman-summary.yaml",
            execution_id="exec-1",
            exit_code=0,
            current=True,
        )
        self.assertEqual(
            [reporter.METRIC_REQUEST, reporter.METRIC_ASSERTION],
            [record.metric_type for record in records],
        )
        self.assertEqual(3, records[0].executed)
        self.assertEqual(5, records[1].executed)
        self.assertEqual(1, records[1].failed)
        rendered = reporter.render_json(
            reporter.build_report(
                baseline_commit="abc",
                execution_id="exec-1",
                records=records,
                gates=[],
                limitations=[],
            )
        )
        self.assertNotIn("totalMemory", rendered)
        self.assertNotEqual(records[0].executed, records[1].executed)

    def test_mandatory_not_verified_prevents_go(self) -> None:
        decision = reporter.evaluate_scope(
            "public_publishing",
            [],
            human_approval=True,
            open_risk_ids=[],
            accepted_risk_ids=[],
        )
        self.assertEqual(reporter.STATE_NOT_VERIFIED, decision.states["publication_review"])
        self.assertEqual("NO-GO", decision.recommendation)
        self.assertTrue(any("NOT_VERIFIED" in item for item in decision.blocking))

    def test_mandatory_failed_gate_prevents_go(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = write_junit(
                Path(directory),
                "failed.xml",
                """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="kotlin_junit" tests="1" skipped="0" failures="1" errors="0" timestamp="2000-01-01T00:00:00Z" time="0.1">
  <testcase name="bad"><failure message="no">expected</failure></testcase>
</testsuite>
""",
            )
            kotlin = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=1, current=True)
        database = reporter.SuiteEvidence(
            suite_id="database-unittest",
            metric_type=reporter.METRIC_TEST,
            execution_id="exec-1",
            source_report="unittest:synthetic",
            started_at=None,
            finished_at=None,
            exit_code=0,
            executed=1,
            passed=1,
            failed=0,
            errored=0,
            skipped=0,
            validity=reporter.VALIDITY_VALID,
            current=True,
        )
        decision = reporter.evaluate_scope(
            "local_implementation",
            [kotlin, database],
            human_approval=True,
            open_risk_ids=[],
            accepted_risk_ids=[],
            suite_map={"kotlin_junit": "kotlin_junit", "database_unittest": "database-unittest"},
        )
        self.assertEqual(reporter.STATE_FAIL, decision.states["kotlin_junit"])
        self.assertEqual("NO-GO", decision.recommendation)

    def test_scoped_go_requires_approval_and_does_not_authorize_release(self) -> None:
        kotlin = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id="exec-1",
            exit_code=0,
            current=True,
        )
        database = reporter.SuiteEvidence(
            suite_id="database-unittest",
            metric_type=reporter.METRIC_TEST,
            execution_id="exec-1",
            source_report="unittest:synthetic",
            started_at=None,
            finished_at=None,
            exit_code=0,
            executed=1,
            passed=1,
            failed=0,
            errored=0,
            skipped=0,
            validity=reporter.VALIDITY_VALID,
            current=True,
        )
        blocked = reporter.evaluate_scope(
            "local_implementation",
            [kotlin, database],
            human_approval=False,
            open_risk_ids=["RISK-012"],
            accepted_risk_ids=[],
            suite_map={"kotlin_junit": "synthetic.PassingSuite", "database_unittest": "database-unittest"},
        )
        self.assertEqual("NO-GO", blocked.recommendation)
        approved = reporter.evaluate_scope(
            "local_implementation",
            [kotlin, database],
            human_approval=True,
            open_risk_ids=["RISK-012"],
            accepted_risk_ids=["RISK-012"],
            suite_map={"kotlin_junit": "synthetic.PassingSuite", "database_unittest": "database-unittest"},
        )
        self.assertEqual("GO", approved.recommendation)
        self.assertIn("does not authorize a release", approved.statement)
        self.assertEqual(reporter.STATE_NOT_APPLICABLE, approved.states["device_run"])

    def test_postman_commit_mismatch_is_not_accepted_as_current(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.yaml"
            path.write_text(
                (FIXTURES / "synthetic-postman-summary.yaml").read_text(encoding="utf-8")
                + "\ngit:\n  commit: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n  dirty: false\n",
                encoding="utf-8",
            )
            records = reporter.parse_postman_summary(
                path,
                execution_id="relabel-run",
                exit_code=0,
                current=True,
                baseline_commit="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            )
        self.assertEqual(3, records[0].executed)
        self.assertEqual(5, records[1].executed)
        self.assertEqual(reporter.VALIDITY_STALE, records[0].validity)
        self.assertFalse(records[0].current)
        self.assertFalse(records[1].current)
        decision = reporter.evaluate_scope(
            "integration_baseline",
            records,
            human_approval=True,
            open_risk_ids=[],
            accepted_risk_ids=[],
        )
        self.assertEqual(reporter.STATE_NOT_VERIFIED, decision.states["postman_requests"])
        self.assertEqual("NO-GO", decision.recommendation)

    def test_postman_commit_without_baseline_is_not_current(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.yaml"
            path.write_text(
                (FIXTURES / "synthetic-postman-summary.yaml").read_text(encoding="utf-8")
                + "\ngit:\n  commit: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\n  dirty: true\n",
                encoding="utf-8",
            )
            records = reporter.parse_postman_summary(path, execution_id="relabel-run", exit_code=0, current=True)
        self.assertEqual(reporter.VALIDITY_STALE, records[0].validity)
        self.assertFalse(records[0].current)
        self.assertTrue(any("dirty" in note for note in records[0].limitations))

    def test_matching_postman_commit_stays_current(self) -> None:
        commit = "cccccccccccccccccccccccccccccccccccccccc"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.yaml"
            path.write_text(
                (FIXTURES / "synthetic-postman-summary.yaml").read_text(encoding="utf-8")
                + f"\ngit:\n  commit: {commit}\n  dirty: true\n",
                encoding="utf-8",
            )
            records = reporter.parse_postman_summary(
                path,
                execution_id="exec-1",
                exit_code=0,
                current=True,
                baseline_commit=commit,
            )
        self.assertEqual(reporter.VALIDITY_VALID, records[0].validity)
        self.assertTrue(records[0].current)
        self.assertIsNone(records[0].errored)
        self.assertIsNone(records[0].skipped)
        self.assertTrue(any("dirty" in note for note in records[0].limitations))
        self.assertTrue(any("not a signature" in note for note in records[0].limitations))

    def test_missing_postman_counts_stay_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.yaml"
            path.write_text(
                "kind: postman-cli-collection-run-summary\nstats:\n  executedRequests:\n    executed: 1\n    errors: 0\n",
                encoding="utf-8",
            )
            records = reporter.parse_postman_summary(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertIsNone(records[1].executed)
        self.assertIsNone(records[1].passed)
        self.assertEqual(reporter.VALIDITY_MALFORMED, records[1].validity)

    def test_kind_phrase_inside_prose_is_not_a_summary(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "notes.txt"
            path.write_text(
                "The kind: postman-cli-collection-run-summary string is only mentioned here.\n",
                encoding="utf-8",
            )
            records = reporter.parse_postman_summary(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertEqual(1, len(records))
        self.assertEqual(reporter.VALIDITY_MALFORMED, records[0].validity)
        self.assertIsNone(records[0].executed)

    def test_non_numeric_duration_stays_unknown(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.yaml"
            text = (FIXTURES / "synthetic-postman-summary.yaml").read_text(encoding="utf-8")
            path.write_text(text.replace("durationMs: 1000", "durationMs: no"), encoding="utf-8")
            records = reporter.parse_postman_summary(path, execution_id="exec-1", exit_code=0, current=True)
        self.assertIsNone(records[0].duration_seconds)
        self.assertIsNone(records[1].duration_seconds)

    def test_aggregate_duration_stays_unknown_when_one_suite_time_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            timed = write_junit(root, "timed.xml", PASSING)
            untimed = write_junit(
                root,
                "untimed.xml",
                """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="synthetic.UntimedSuite" tests="1" skipped="0" failures="0" errors="0" timestamp="2000-01-02T00:00:00Z">
  <testcase name="only"/>
</testsuite>
""",
            )
            records = reporter.parse_junit_paths([timed, untimed], execution_id="exec-1", exit_code=0, current=True)
        total = reporter.aggregate_current_junit(records, "kotlin-junit")
        self.assertEqual(3, total.executed)
        self.assertIsNone(total.duration_seconds)
        self.assertTrue(any("not a wall-clock" in note for note in total.limitations))

    def test_device_evidence_cannot_flip_the_fixed_android_gate(self) -> None:
        device = reporter.SuiteEvidence(
            suite_id="device_run",
            metric_type="manual",
            execution_id="exec-1",
            source_report="synthetic-device",
            started_at=None,
            finished_at=None,
            exit_code=0,
            executed=1,
            passed=1,
            failed=0,
            errored=0,
            skipped=0,
            validity=reporter.VALIDITY_VALID,
            current=True,
        )
        decision = reporter.evaluate_scope(
            "android_release",
            [device],
            human_approval=True,
            open_risk_ids=[],
            accepted_risk_ids=[],
        )
        self.assertEqual(reporter.STATE_NOT_VERIFIED, decision.states["device_run"])
        self.assertEqual("NO-GO", decision.recommendation)

    def test_junit_current_flag_is_described_as_caller_asserted(self) -> None:
        evidence = reporter.parse_junit_report(
            FIXTURES / "synthetic-junit-pass.xml",
            execution_id="relabel-run",
            exit_code=0,
            current=True,
        )
        self.assertTrue(evidence.current)
        self.assertEqual("relabel-run", evidence.execution_id)
        self.assertTrue(any("caller's assertion" in note for note in evidence.limitations))


    def test_instrumentation_report_stays_out_of_the_jvm_aggregate(self) -> None:
        body = """<?xml version="1.0" encoding="UTF-8"?>
<testsuites tests="2" failures="1" errors="0" skipped="0" time="0.000" timestamp="2000-01-01T00:00:00Z" hostname="localhost">
  <testsuite name="example.Host" tests="1" failures="0" errors="0" skipped="0" time="1.5">
    <properties><property name="device" value="emulator-5554"/></properties>
    <testcase name="ins001" classname="example.Host" time="1.5"/>
  </testsuite>
  <testsuite name="example.Playback" tests="1" failures="1" errors="0" skipped="0" time="2.5">
    <testcase name="ins011" classname="example.Playback" time="2.5">
      <failure>expected READY</failure>
    </testcase>
  </testsuite>
</testsuites>
"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "connected.xml"
            path.write_text(body, encoding="utf-8")
            rejected = reporter.parse_junit_report(path, execution_id="exec-1", exit_code=1, current=True)
            evidence = reporter.parse_instrumentation_report(path, execution_id="exec-1", exit_code=1, current=True)
            jvm = reporter.parse_junit_report(
                FIXTURES / "synthetic-junit-pass.xml",
                execution_id="exec-1",
                exit_code=0,
                current=True,
            )
            total = reporter.aggregate_current_junit([jvm, evidence], "kotlin-junit")
        self.assertEqual(reporter.VALIDITY_MALFORMED, rejected.validity)
        self.assertEqual("android-instrumentation", evidence.suite_id)
        self.assertEqual(2, evidence.executed)
        self.assertEqual(1, evidence.passed)
        self.assertEqual(1, evidence.failed)
        self.assertEqual(4.0, evidence.duration_seconds)
        self.assertTrue(any("emulator-5554" in note for note in evidence.limitations))
        self.assertTrue(any("hostname" in note for note in evidence.limitations))
        self.assertEqual(2, total.executed)
        self.assertEqual(0, total.failed)

    def test_instrumentation_report_rejects_missing_empty_and_inconsistent_files(self) -> None:
        missing = reporter.parse_instrumentation_report(
            Path("missing-connected.xml"),
            execution_id="exec-1",
            exit_code=0,
            current=True,
        )
        self.assertEqual(reporter.VALIDITY_MISSING, missing.validity)
        self.assertIsNone(missing.passed)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            broken = root / "broken.xml"
            broken.write_text("<testsuites>", encoding="utf-8")
            malformed = reporter.parse_instrumentation_report(broken, execution_id="exec-1", exit_code=0, current=True)
            zero_path = root / "zero.xml"
            zero_path.write_text(
                '<testsuites tests="0" failures="0" errors="0" skipped="0"></testsuites>',
                encoding="utf-8",
            )
            zero = reporter.parse_instrumentation_report(zero_path, execution_id="exec-1", exit_code=0, current=True)
            mismatch = root / "mismatch.xml"
            mismatch.write_text(
                """<testsuites tests="1" failures="0" errors="0" skipped="0">
  <testsuite name="example.Host" tests="2" failures="0" errors="0" skipped="0" time="1">
    <testcase name="only"/>
  </testsuite>
</testsuites>""",
                encoding="utf-8",
            )
            inconsistent = reporter.parse_instrumentation_report(
                mismatch,
                execution_id="exec-1",
                exit_code=0,
                current=True,
            )
        self.assertEqual(reporter.VALIDITY_MALFORMED, malformed.validity)
        self.assertEqual(reporter.VALIDITY_ZERO, zero.validity)
        self.assertEqual(0, zero.executed)
        self.assertNotEqual(reporter.VALIDITY_VALID, zero.validity)
        self.assertEqual(reporter.VALIDITY_INCONSISTENT, inconsistent.validity)
        self.assertIsNone(inconsistent.passed)


if __name__ == "__main__":
    unittest.main()
