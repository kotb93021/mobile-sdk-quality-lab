# HTTP data flow

Date: 5 December 2026

This note describes the HTTP path that exists. It does not describe a sample app, a cache, or a device run.

## Responsibilities

| Component | Responsibility |
|---|---|
| `HttpStorySource` | Builds one GET, applies the client policy, and maps HTTP and I/O failures |
| `parseStoryCatalog` | Checks the JSON tree and builds `Story` values |
| `StoriesSDK` | Calls the source once and filters with `availableStories` |
| `availableStories` and `isExpired` | Unchanged business rules |

The network source does not drop expired stories. TC-024 calls it directly and expects the expired story to remain.

## Call path

```mermaid
flowchart LR
    caller[Caller]
    sdk[StoriesSDK]
    http[HttpStorySource]
    json[parseStoryCatalog]
    filter[availableStories]
    caller -->|endpoint and time| sdk
    sdk -->|loadStories once| http
    http -->|GET Accept application/json| origin[Caller endpoint]
    http -->|HTTP 200 body| json
    json -->|stories in source order| sdk
    sdk -->|current time| filter
```

`getAvailableStories` returns the filtered list or throws. `loadAvailableStories` returns `Success` or, when the source throws `StorySourceException`, `Failure`.

## Client policy

The shared client is created once. Public instances reuse it. It does not follow redirects, does not retry a failed connection, and uses finite connect, read, write, and call timeouts. `response.use` closes the response if the status is rejected, if parsing throws, or if the body is read.

An endpoint that is not an absolute `http` or `https` URL, or that contains userinfo, throws `IllegalArgumentException` before a request is sent.

Amendment, 7 December 2026: "one GET" and "calls the source once" describe one application request and one `execute`. OkHttp may still write a second request for HTTP 503 with `Retry-After: 0`. That path is documented as an observation, not as a retry feature and not as a required acceptance outcome.

## What the JVM tests do

Each HTTP test binds MockWebServer to `127.0.0.1` on a free port and closes it in `@After`. The recorded request in the passing TC-023 output was `GET /v1/stories` with `Accept=application/json`. That is a local loopback exchange. It does not show DNS, TLS, or Android network-security behavior.
