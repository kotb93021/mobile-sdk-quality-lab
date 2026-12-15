# REQ-014 — Advanced API and database automation

Date: 15 December 2026  
Status: Implemented (Day 023 Stage B, uncommitted)

## Intent

Automate the existing training CatalogServer and StoryRepository contracts with
owned local HTTP requests, independent SQL verification, and clear separation of
transport, decoding, auth configuration, and assertions.

## In scope

- Endpoints and methods already implemented by `api-quality-lab/server.py`
- Synthetic tokens `training-reader-token` and `training-editor-token`
- Temporary SQLite catalogs owned by Pytest fixtures
- HTTP status plus independent SQL persistence checks

## Out of scope

- New product endpoints or idempotency-key support
- Production credentials or external hosts
- Playwright / browser automation
- Ciloria / Nadara

## Functional requirements

| ID | Requirement |
| --- | --- |
| REQ-014.1 | Reusable CatalogApi covers health, list, get, create, patch, delete only |
| REQ-014.2 | Client refuses redirects and system proxies; loopback only |
| REQ-014.3 | Each mutating scenario uses an isolated temporary database |
| REQ-014.4 | Factories supply valid, boundary, and invalid payloads without using production oracles |
| REQ-014.5 | Auth matrix covers missing, invalid, reader, and editor roles for documented operations |
| REQ-014.6 | Rejected writes leave SQL state unchanged |
| REQ-014.7 | Successful writes are verified with an independent SQLite connection |
| REQ-014.8 | Duplicate create returns 409 and preserves the original row |
| REQ-014.9 | Absence of idempotency keys is documented and tested as conflict-on-repeat |
| REQ-014.10 | Evidence remains distinct from Postman request/assertion counts |
