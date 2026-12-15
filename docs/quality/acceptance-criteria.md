# Acceptance criteria

Date: 7 December 2026

These are the oracles for the behaviors the current requirements already name, plus the 7 December all-or-nothing clarification. Each scenario states the expected result independently of the production function. A test that builds the expected list by calling `availableStories` would not be using these oracles.

The scenarios below are the ones that change a user-visible or integrator-visible outcome. The full case list remains in the test plans.

## Story expiry

**Given** a current time of `1000` and an expiry time of `1000`
**When** `isExpired` is called
**Then** the result is `true`

**Given** a current time of `999` and an expiry time of `1000`
**When** `isExpired` is called
**Then** the result is `false`

## Available stories

**Given** `zebra` expiring at `5000`, `middle` expiring at `1000`, `apple` with no expiry, and `mango` expiring at `1001`, at time `1000`
**When** `availableStories` is called
**Then** the result is `zebra`, then `apple`, then `mango`, and `middle` is absent

**Given** a caller-owned mutable list
**When** `availableStories` returns
**Then** that same list still contains the original stories in the original order

## One load, then a result

**Given** a source that returns one active story and one expired story
**When** `loadAvailableStories` is called once at a time that expires only the second story
**Then** the result is `Success` containing only the active story, and the source was entered once

**Given** a source that returns no stories, or only stories that are already expired
**When** `loadAvailableStories` is called
**Then** the result is `Success` with an empty list

**Given** a source that throws `StorySourceException`
**When** `loadAvailableStories` is called
**Then** the result is `Failure`, and the result object has no message and no cause

**Given** a source that throws `IllegalStateException`
**When** `loadAvailableStories` is called
**Then** that same exception propagates, and the result is not `Failure` or an empty `Success`

**Given** the same SDK instance, a first load that throws `StorySourceException`, and a second load that returns a fresh story
**When** `loadAvailableStories` is called twice
**Then** the first result is `Failure` and the second result is `Success` containing that fresh story

## HTTP catalog

**Given** a local endpoint and an HTTP 200 body whose stories are expired at `999`, expired at the current time `1000`, active at `1001`, and open with JSON null
**When** `loadAvailableStories(1000)` runs
**Then** the result is `Success` containing the active story and the open story, in that order, and the recorded request is `GET` with `Accept: application/json`

**Given** the same HTTP 200 body
**When** `HttpStorySource.loadStories` is called directly
**Then** all four stories are returned, including the expired ones, in source order

**Given** an HTTP 200 body whose stories are expired at `999` and expired at the current time `1000`
**When** `loadAvailableStories(1000)` runs
**Then** the result is `Success` with an empty list, not `Failure`

**Given** an HTTP 200 body with one valid active story and a following story whose `id` is a JSON number
**When** `loadAvailableStories` runs
**Then** the result is `Failure`, not `Success` containing the valid story

**Given** the same SDK instance, a first body of `{`, and a second body of one valid story expiring at `5000`
**When** `loadAvailableStories(1000)` runs twice
**Then** the first result is `Failure` and the second result is `Success` containing exactly `Story(id = "fresh", expiresAtMillis = 5000)`

**Given** a configured endpoint whose path is `/v1/stories` and whose query is `locale=en&page=1`
**When** a valid catalog is loaded
**Then** the recorded request keeps that path and that query, and the result is the `Success` payload for that catalog

**Given** a response whose status is 204 with no body, 401, or 500
**When** `loadAvailableStories` runs
**Then** the result is `Failure`

**Given** an endpoint that is relative, uses a scheme other than http or https, is blank, or contains a username and password
**When** `HttpStorySource` is constructed
**Then** construction throws `IllegalArgumentException` and no request is recorded

## Not an acceptance criterion

The observed OkHttp follow-up for HTTP 503 with `Retry-After: 0` is not an acceptance criterion. One passing test that records a single request for HTTP 200 does not make "always one packet" a requirement. ADR-006 is open.
