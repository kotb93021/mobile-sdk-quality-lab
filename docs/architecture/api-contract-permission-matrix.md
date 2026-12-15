# Training Catalog API contract and permission matrix

Date: 15 December 2026  
Source of truth: `api-quality-lab/server.py`, `repository.py` (observed behavior)

## Endpoints

| Method | Path | Auth | Success | Notes |
| --- | --- | --- | --- | --- |
| GET | `/health` | none | 200 `{"status":"ok"}` | No bearer required |
| GET | `/v1/stories` | reader or editor | 200 `{stories:[…]}` | Ordered by `position` |
| POST | `/v1/stories` | editor | 201 story | Body: `id`, `expiresAtMillis` |
| GET | `/v1/stories/{id}` | reader or editor | 200 story | 404 if missing |
| PATCH | `/v1/stories/{id}` | editor | 200 story | Body: `expiresAtMillis` only |
| DELETE | `/v1/stories/{id}` | editor | 204 empty | 404 if missing |

## Authentication and authorization

| Role | Token | GET | POST/PATCH/DELETE |
| --- | --- | --- | --- |
| Missing | (none) | 401 unauthorized | 401 |
| Invalid | other bearer | 401 | 401 |
| Reader | `training-reader-token` | allowed | 403 forbidden |
| Editor | `training-editor-token` | allowed | allowed |

## Payload rules (writes)

- Content-Type must be `application/json`
- Required fields must be present; unknown fields rejected
- `id`: non-empty string, max 128, no `/`, no control chars
- `expiresAtMillis`: integer in ±9007199254740991, or JSON null (bool/float/string rejected)
- Duplicate `id` on create → 409 conflict; original row unchanged

## Database

- SQLite table `stories(id PRIMARY KEY, expires_at_millis, position UNIQUE)`
- Fresh DB seeds `story-001` (5000) then `story-002` (null)
- No idempotency-key feature exists

## Non-goals observed

- No redirects issued by the training server for these routes
- Client still refuses redirects defensively
