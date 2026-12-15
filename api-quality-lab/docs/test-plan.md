# Story catalog test plan

The collection exercises the training API in `server.py`. One collection run uses one fresh server process, so the seed catalog is present at the first request. Requests stay in the file order. A failure does not skip the next request. A later failure can be a cascade from an earlier one.

Schema assertions check shape: required names and JSON types. They do not prove the business value. A schema can accept `expiresAtMillis: 1` when the contract for that request requires `9000`. The exact `pm.expect` values are written in the test. They are not copied out of the response that is being checked.

## Dependencies

| Request | Depends on | Why |
|---|---|---|
| API-002, API-003, API-018 | Fresh process | The expected catalog is the seed. |
| API-018 | API-017 | The reader POST must not add a story. |
| API-022 GET | API-022 POST | The unknown-field body must not be stored. |
| API-023 GET | API-023 PATCH | The bad PATCH must leave `5000` in place. |
| API-019 GET | API-019 POST | Reads the null expiration that POST stored. |
| API-006 | API-005 | Reads `story-created`. |
| API-007 and its GET | API-005 | The id must already exist. The GET still expects `9000`, not `1`. |
| API-008 | API-005 | Patches `story-created`. |
| API-009 | API-008 | Expects the expiration `12000` sent by the PATCH. |
| API-010 | API-005 | Deletes `story-created`. |
| API-011 | API-010 | The id must be gone. |

API-001, API-004, API-012, API-013, API-014, API-015, API-016, API-020, and API-021 do not need an earlier write. They still share the process, so a bug that writes during a rejected request can make a later exact-catalog assertion fail.

## Scenarios

| Id | Request | Expected result |
|---|---|---|
| API-001 | `GET /health` with no token | 200 `{"status":"ok"}` |
| API-002 | `GET /v1/stories` as editor | 200 and the two seed stories in order |
| API-003 | `GET /v1/stories/story-001` | 200, id `story-001`, expiration `5000` |
| API-004 | `GET /v1/stories/missing-story` | 404 `not_found` |
| API-005 | POST `story-created` with expiration `9000` | 201 and those exact fields |
| API-006 | GET `story-created` | 200 and expiration `9000` |
| API-007 | POST the same id with expiration `1` | 409 `conflict`, then GET still has `9000` |
| API-008 | PATCH expiration `12000` | 200 and expiration `12000` |
| API-009 | GET `story-created` | 200 and expiration `12000` |
| API-010 | DELETE `story-created` | 204, empty body, no JSON content type |
| API-011 | GET `story-created` | 404 `not_found` |
| API-012 | POST without `expiresAtMillis` | 400 `validation_error` |
| API-013 | POST with JSON `true` | 400 `validation_error` |
| API-014 | POST body `{` | 400 `malformed_json` |
| API-015 | GET stories with no header | 401 `unauthorized` |
| API-016 | GET with `Bearer training-not-a-token` | 401 `unauthorized` |
| API-017 | Reader POST | 403 `forbidden` |
| API-018 | Reader GET stories | 200 seed catalog |
| API-019 | POST and GET `story-null` with JSON `null` | 201 then 200, expiration `null` |
| API-020 | POST `9007199254740992` | 400 `validation_error`, story not required to be absent beyond the error |
| API-021 | POST `"5000"` | 400 `validation_error` |
| API-022 | POST an extra `title` field, then GET that id | 400, then 404 |
| API-023 | PATCH `story-001` with a string, then GET it | 400, then expiration still `5000` |

Invalid UTF-8 and an oversized body are checked by the run script with the Python client, because the collection runner sends text. Those probes are not Postman assertions. Their pass or fail is recorded separately.

## Controlled data

The ids `story-created`, `story-null`, and the rejected ids are chosen by the tests. The server does not invent ids. The editor and reader tokens come from the local environment file. The run passes the real loopback `base_url` for the port it opened. No global Postman variable is used.
