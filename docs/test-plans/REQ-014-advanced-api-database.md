# Test plan — REQ-014

Date: 15 December 2026

## Suites

| Suite | Location | Count basis |
| --- | --- | --- |
| Pytest API/SQL (new) | `automation/tests/test_api_*.py`, `test_crud_sql.py`, `test_data_integrity.py` | Pytest test nodes |
| Existing Pytest framework | `automation/tests` overall | Includes Day 022 + Day 023 |
| Database unittest | `api-quality-lab/test_database.py` | Separate |
| Media unittest | `api-quality-lab/test_media_fixture.py` | Separate |
| Reporter unittest | `test_reporter.py` | Separate |
| Postman collection | `run-collection.ps1` | Requests and assertions counted separately |

## Coverage map

| Area | Tests |
| --- | --- |
| Contract/auth | `test_api_contract.py` |
| CRUD + independent SQL | `test_crud_sql.py` |
| Integrity / non-idempotent repeat | `test_data_integrity.py` |
| Factories | used by the above |

## Pass criteria

- Owned server fixtures clean up
- Rejected writes: SQL snapshot unchanged
- Accepted writes: independent SQL matches expected fields
- Mandatory Pytest execution > 0 with exit 0
