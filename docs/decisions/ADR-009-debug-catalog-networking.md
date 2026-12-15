# ADR-009: Debug catalog networking and background load

- Status: Accepted for the debug host
- Date: 12 December 2026

## Context

`HttpStorySource` performs a synchronous `Call.execute`. The training API requires a bearer token and binds to `127.0.0.1`. The emulator reaches the host loopback through `10.0.2.2`. The client-injection constructor existed and was module-internal, so the application could not supply an OkHttp interceptor without a visibility change or a second HTTP stack.

## Decision

The endpoint-and-client constructor and `HttpStorySource.newClient` are public. Both are needed: the constructor is how a host supplies an interceptor without a second HTTP stack, and `newClient` is the single definition of the accepted timeouts and flags. The endpoint-only constructor is unchanged. Making `newClient` public means a later change to those defaults changes every host that calls it. Timeouts stay 5 seconds for connect, read, and write, and 10 seconds for the call. The application depends on OkHttp 5.4.0, the same version the SDK already uses, and adds an interceptor that sets `Authorization` only for GET to the configured scheme, host, port, and path. The catalog read uses the fictional reader token. No response cache is installed. ADR-006 stays open. This is not a one-request contract.

The catalog selector, URLs, and tokens are in the debug source set. The release variant does not compile that code. The release manifest also removes the merged `INTERNET` permission. Those are two different restrictions.

The load runs on a single-thread executor. UI updates are posted to the main thread. `CatalogLoadGate` allows one active load per activity instance. `onDestroy` drops a late result and shuts the executor down. It does not cancel the OkHttp call that is already running, and a new activity after rotation starts at Idle.

Debug cleartext is limited to `10.0.2.2`, `127.0.0.1`, and `localhost`. The release manifest removes the `INTERNET` permission that OkHttp merges and does not set a network-security config.

ADR-006 stays open. This decision does not choose a retry policy.

## Consequences

The debug APK can load the training catalog on the emulator. A failure becomes the Error state because `StoryLoadResult.Failure` carries no detail. Release is not a networked build. Rotation and process death remain for a later day.

## Not chosen

A second HTTP client inside the application, a weaker training-API authentication mode, unrestricted cleartext, and an arbitrary URL field were rejected.
