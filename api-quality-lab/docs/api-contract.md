# Story catalog training API

This contract belongs to the local process in `server.py`. It is a classroom API. It is not the Android SDK contract, and it is not a Storyteller or customer API.

The server binds to `127.0.0.1`.

Historical storage, Day 011: the process kept stories in a list. Restarting the process deleted every change and loaded the seed again. There was no database.

Persistence amendment, 9 December 2026: stories are rows in the SQLite file named by `--database`. A new file receives the seed. Restarting the process with that same file keeps created, updated, and deleted rows. It does not put a deleted seed row back. The HTTP status codes and JSON bodies in this contract are unchanged. HTTP validation still rejects booleans, numeric strings, and fractions before a row is written. SQLite type affinity is not that validator. Details are in `database-schema.md`.

## Representation

```json
{"id":"story-001","expiresAtMillis":5000}
```

`id` is a string. It must be non-empty, at most 128 characters, and must not contain `/` or a character below U+0020. A number is not an id.

`expiresAtMillis` is required when a story is created and when it is patched. The value is either a JSON integer inside the JavaScript safe integer range, or JSON `null`. The range is `-9007199254740991` through `9007199254740991`. This range is only for this training API. The Android SDK still accepts the wider `Long` domain.

These values are rejected:

- JSON `true` or `false`. A Boolean is not the integer `1` or `0`.
- A numeric string such as `"5000"`.
- A fraction such as `1.5`, including a whole number written as `1.0`.
- An integer outside the safe range, such as `9007199254740992`.
- Non-standard JSON numbers such as `+2000`, `02000`, `NaN`, and `Infinity`. The parser rejects those as malformed JSON.

`null` means the story has no expiration. A stored number is returned as stored. This API does not hide a story because the number is in the past. That is different from the SDK filter `availableStories`.

Unknown fields are rejected. The server does not ignore them, and it does not store them. A rejected body does not change the catalog.

## Seed

A new process starts with this catalog, in this order:

```json
{"stories":[{"id":"story-001","expiresAtMillis":5000},{"id":"story-002","expiresAtMillis":null}]}
```

## Authentication

Health is public. Every `/v1/stories` route requires `Authorization: Bearer <token>`.

The only accepted tokens are fictional fixtures:

| Token | Role |
|---|---|
| `training-reader-token` | GET only |
| `training-editor-token` | GET, POST, PATCH, and DELETE |

These strings are printed in this training project on purpose. They are not secrets, they are not user passwords, and they do not identify a real person. This is not a secure identity system. There is no JWT, no password store, and no external login service.

The token is checked before the body is parsed. A missing header is `401`. A present but unrecognized token is `401`. A reader token on POST, PATCH, or DELETE is `403` even when the body is malformed. The server reads the declared body before it answers. That read has one 2 second limit, measured from the start of the read. A byte that arrives during the read does not start the 2 seconds again. A complete body on a rejected request is discarded and the connection may be reused. A short read, a timeout, or a body larger than 8192 bytes closes the connection so the leftover bytes cannot be parsed as the next request.

## Methods and status codes

| Method and path | Success | Notes |
|---|---|---|
| `GET /health` | 200 | Public. Body `{"status":"ok"}`. |
| `GET /v1/stories` | 200 | Body `{"stories":[...]}` in storage order. No expiry filter. |
| `GET /v1/stories/{id}` | 200 | One stored story. |
| `POST /v1/stories` | 201 | Body is the stored story. |
| `PATCH /v1/stories/{id}` | 200 | Changes `expiresAtMillis` only. |
| `DELETE /v1/stories/{id}` | 204 | No response body and no `Content-Type`. |

POST and PATCH require `Content-Type: application/json`. A charset parameter is allowed. Another media type is `400` with code `unsupported_media_type`.

An unsupported method on a known path is `405` with `Allow` and code `method_not_allowed`. An unknown path is `404` with code `not_found`.

Query strings are ignored. They are not part of this contract.

The largest accepted body is 8192 bytes. A larger `Content-Length` is `400` with code `payload_too_large`, and the connection is closed.

## Errors

JSON errors use this object and `Content-Type: application/json; charset=utf-8`:

```json
{"error":{"code":"not_found","message":"Story not found."}}
```

| Status | code | When | message |
|---|---|---|---|
| 400 | `malformed_json` | Empty or invalid JSON, including non-standard numbers | `The request body is not valid JSON.` |
| 400 | `invalid_utf8` | Body bytes are not UTF-8 | `The request body is not valid UTF-8.` |
| 400 | `payload_too_large` | Body larger than 8192 bytes | `The request body exceeds the limit.` |
| 400 | `unsupported_media_type` | POST or PATCH without `application/json` | `Content-Type must be application/json.` |
| 400 | `validation_error` | Missing field, wrong type, unknown field, or bad id | The message names the field. |
| 401 | `unauthorized` | Missing header | `Authentication is required.` |
| 401 | `unauthorized` | Unrecognized token | `The bearer token is not recognized.` |
| 403 | `forbidden` | Reader token attempts a write | `This token cannot change stories.` |
| 404 | `not_found` | Missing story | `Story not found.` |
| 404 | `not_found` | Unknown path | `The resource was not found.` |
| 405 | `method_not_allowed` | Method not supported for that path | `This method is not supported.` |
| 409 | `conflict` | POST uses an id that is already stored | `A story with this id already exists.` |

A duplicate POST does not replace the stored story. A failed PATCH does not change the stored expiration. The server does not put a stack trace or an internal path in an error body. An unexpected fault is `500` with code `internal_error` and the message `The request could not be completed.`
