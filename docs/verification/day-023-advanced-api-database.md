# Day 023 verification — Advanced API and database automation

Date: 15 December 2026  
Stage A commit (Day 022): `25f7a23c7f42eca29e4162e3db2fe18f7bef7603`  
Stage B: uncommitted on this working tree

## Day 022 commit baseline

- Commit: `25f7a23c7f42eca29e4162e3db2fe18f7bef7603`
- Message: `feat: establish Python pytest automation infrastructure`

## Day 023 Stage A independent acceptance (15 December 2026)

- Pytest framework: **90 passed**, exit 0
- Database unittest: **13** OK; reporter unittest: **27** OK
- HTTP client: redirects refused; system proxies disabled (`ProxyHandler({})`)
- SQL oracle uses independent `sqlite3.connect`, not `StoryRepository`
- Persistence mutation (`insert_story` commit→rollback): HTTP 201, SQL missing; **3** assertion failures; exact bytes restored; **3** passed
- Case study: `docs/case-studies/http-success-without-persistence.md`

## Stage B fresh Pytest

```powershell
Set-Location <repo-root>\automation
..\.venv\Scripts\python.exe -m pytest --junitxml="..\reports\pytest\day023-20261215-090637\pytest-report.xml" -q
```

| Metric | Value |
| --- | --- |
| Exit | 0 |
| Executed | 90 |
| Passed | 90 |
| Failed / errored / skipped | 0 / 0 / 0 |
| Duration (suite attr) | 29.827 s |
| Raw XML | `reports/pytest/day023-20261215-090637/pytest-report.xml` |
| Derived XML | `…/pytest-report-unwrapped.xml` |
| Reporter validity | valid (caller-asserted current; execution id `day023-20261215-090637`) |

New Day 023 nodes live mainly in `test_api_contract.py`, `test_crud_sql.py`, and
`test_data_integrity.py` (plus shared helpers). Do not subtract Day 022 tests from
90 when reporting the full framework run.

## Controlled mutation (persistence)

| Phase | Result |
| --- | --- |
| Mutation | `insert_story` rolls back instead of commit |
| Detected by | SQL assertions after HTTP 201 |
| Failures | 3 assertion failures |
| Restore | exact bytes; 3 passed |

## Existing regressions (fresh, separate)

| Suite | Result |
| --- | --- |
| `test_database.py` | 13 OK, exit 0 |
| `test_media_fixture.py` | 9 OK, exit 0 |
| `test_reporter.py` | 27 OK, exit 0 |
| Postman `run-collection.ps1` | COLLECTION_EXIT 0; **27 requests**, **105 assertions** (not Pytest counts) |

## Limitations

- No Playwright
- No GitHub Actions
- No remotes / no push; RISK-020 open
- ADR-006 open; Android release and publication gates unpassed
- Body-deadline / oversized-body probes remain historical Postman/probe evidence
